"""Two-reader model review of candidate findings, via the Anthropic Message Batches API (half price).

Reader 1 judges each candidate against the full section text and writes the finding.
Reader 2, a different model with a sceptical brief, re-checks every finding Reader 1 confirmed.
Only findings both readers confirm are published as "verified".

State lives in data/review_state.json so an interrupted run (timeout, rate limit, low credit)
resumes on the next scheduled run without anyone re-prompting it.

Env: ANTHROPIC_API_KEY, REVIEW_LIMIT (default 400 per run), READER1_MODEL, READER2_MODEL,
     POLL_MINUTES (default 300)
"""
import json, os, re, sys, time
from common import DATA, LAWS, load_json, save_json

API = "https://api.anthropic.com/v1/messages/batches"
KEY = os.environ.get("ANTHROPIC_API_KEY", "")
R1 = os.environ.get("READER1_MODEL", "claude-sonnet-5-5")
R2 = os.environ.get("READER2_MODEL", "claude-opus-5-5")
LIMIT = int(os.environ.get("REVIEW_LIMIT", "400"))
POLL = int(os.environ.get("POLL_MINUTES", "300"))
STATE = DATA / "review_state.json"
HDR = {"x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"}

R1_SYSTEM = """You audit Nigerian federal legislation for defects. You get one provision and a candidate
issue raised by an automated pattern check. Decide if the issue is real and material in the law as
it reads today (Nigeria, 1999 Constitution as altered, current institutions and currency).
Reject pattern-matching noise. Be concrete and plain-spoken; no hedging boilerplate.
Reply with JSON only:
{"verdict":"confirmed"|"rejected","headline":"<=14 words, plain English","what_is_wrong":"2-4 sentences",
"why_it_matters":"2-3 sentences on real-world effect, incl. who could misuse it if relevant",
"suggested_fix":"concrete amendment wording or action","category":"<keep or better category key>",
"scores":{"consequence":0-10,"abuse_risk":0-10,"vagueness":0-10,"obsolescence":0-10},
"constitutional_tension":"section(s) of the 1999 Constitution in tension, or empty",
"confidence":0-10}"""

R2_SYSTEM = """You are a second, independent reader checking another analyst's finding about a Nigerian
federal statute. Read the provision yourself. Confirm only if the finding is accurate, fairly stated and
material. Reject if it misreads the text, overstates the problem, or the issue is cured elsewhere in the
provision quoted. Reply with JSON only:
{"verdict":"confirmed"|"rejected","reason":"1-3 sentences","corrections":"any factual corrections or empty","confidence":0-10}"""


def http(method, url, **kw):
    import requests
    for i in range(8):
        try:
            r = requests.request(method, url, headers=HDR, timeout=120, **kw)
        except Exception as e:  # network blip
            time.sleep(min(300, 15 * 2 ** i)); continue
        if r.status_code in (429, 500, 502, 503, 504, 529):
            time.sleep(min(300, 15 * 2 ** i)); continue
        if r.status_code == 400 and "credit balance" in r.text.lower():
            print("Low API credit balance: stopping cleanly; next scheduled run will resume.")
            sys.exit(0)
        r.raise_for_status()
        return r
    raise RuntimeError(f"{method} {url} kept failing")


def section_text(f):
    law = load_json(LAWS / f"{f['law_id']}.json")
    if f["section"] is None:
        return law, "\n".join(s["heading"] for s in law["sections"][:40])
    for s in law["sections"]:
        if s["num"] == f["section"]:
            return law, f"Section {s['num']}. {s['heading']}\n{s['text']}"[:9000]
    return law, ""


def r1_request(f):
    law, txt = section_text(f)
    user = (f"Law: {law['title']} ({law.get('collection')}, enacted c.{law.get('year') or 'unknown'})\n"
            f"Candidate issue [{f['category']}]: {f['label']}. {f.get('detail','')}\n\nProvision:\n{txt}")
    return {"custom_id": f"r1-{f['id']}", "params": {"model": R1, "max_tokens": 900, "system": R1_SYSTEM,
            "messages": [{"role": "user", "content": user}]}}


def r2_request(f):
    law, txt = section_text(f)
    rv = f["review"]
    user = (f"Law: {law['title']} (c.{law.get('year') or 'unknown'})\nProvision:\n{txt}\n\nFinding to check:\n"
            + json.dumps({k: rv[k] for k in ("headline", "what_is_wrong", "why_it_matters", "suggested_fix") if k in rv}))
    return {"custom_id": f"r2-{f['id']}", "params": {"model": R2, "max_tokens": 400, "system": R2_SYSTEM,
            "messages": [{"role": "user", "content": user}]}}


def parse_json(s):
    m = re.search(r"\{.*\}", s, re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:
        return None


def submit(reqs):
    r = http("POST", API, json={"requests": reqs})
    return r.json()["id"]


def collect(batch_id):
    """Poll until done (or POLL minutes pass). Returns {custom_id: text} or None if still running."""
    t0 = time.time()
    while True:
        b = http("GET", f"{API}/{batch_id}").json()
        if b["processing_status"] == "ended":
            break
        if time.time() - t0 > POLL * 60:
            return None
        time.sleep(60)
    out = {}
    for line in http("GET", b["results_url"]).text.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        res = row["result"]
        if res["type"] == "succeeded":
            out[row["custom_id"]] = "".join(c.get("text", "") for c in res["message"]["content"])
    return out


def apply(findings, results):
    idx = {f["id"]: f for f in findings}
    for cid, text in results.items():
        stage, fid = cid.split("-", 1)
        f = idx.get(fid)
        j = parse_json(text)
        if not f or not j:
            continue
        if stage == "r1":
            f["review"] = j
            f["checks"]["second_reader"] = False
            if j.get("verdict") == "confirmed":
                f["status"] = "r1_confirmed"
                sc = j.get("scores") or {}
                if sc:
                    c, a, v, o = (float(sc.get(k, 0)) for k in ("consequence", "abuse_risk", "vagueness", "obsolescence"))
                    f["scores"] = {"consequence": c, "abuse_risk": a, "vagueness": v, "obsolescence": o,
                                   "urgency": round(0.35 * c + 0.35 * a + 0.15 * v + 0.15 * o, 1)}
            else:
                f["status"] = "rejected"
        else:
            f["second_reader"] = j
            if j.get("verdict") == "confirmed":
                f["status"] = "verified"
                f["checks"]["second_reader"] = True
                f["checks"]["official_text"] = True
            else:
                f["status"] = "disputed"


def main():
    if not KEY:
        print("ANTHROPIC_API_KEY not set; skipping review."); return
    findings = load_json(DATA / "findings.json", [])
    state = load_json(STATE, {"pending": []})
    # 1. finish any batch left from an earlier run
    still = []
    for bid in state["pending"]:
        res = collect(bid)
        if res is None:
            still.append(bid)
        else:
            apply(findings, res)
    state["pending"] = still
    save_json(DATA / "findings.json", findings)
    save_json(STATE, state)
    if still:
        print("Batches still running; will collect next run."); return
    # 2. second reader for anything reader 1 confirmed
    r2 = [r2_request(f) for f in findings if f["status"] == "r1_confirmed"]
    # 3. reader 1 for the most urgent unreviewed candidates
    todo = sorted((f for f in findings if f["status"] == "candidate"), key=lambda f: -f["scores"]["urgency"])
    r1 = [r1_request(f) for f in todo[:LIMIT]]
    for reqs in (r2, r1):
        if not reqs:
            continue
        bid = submit(reqs)
        print(f"submitted batch {bid} ({len(reqs)} requests)")
        res = collect(bid)
        if res is None:
            state["pending"].append(bid)
        else:
            apply(findings, res)
        save_json(DATA / "findings.json", findings)
        save_json(STATE, state)
    from collections import Counter
    print(Counter(f["status"] for f in findings))


if __name__ == "__main__":
    main()
