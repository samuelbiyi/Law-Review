"""Suggested changes. For each issue that has passed the first reading, Reader 1 drafts a fix: new wording
(as tracked changes against the provision), deletion, repeal or insertion, consequential changes to other
laws, and the basis for it: the Constitution and other Nigerian laws, court decisions, how comparable
jurisdictions handle it, and international standards. Tracked changes must match the provision's actual
words or they are dropped. Stored on the finding as "fix". Paced by the monthly budget."""
import os, re
from common import DATA, LAWS, load_json, save_json, sha
import review
from common import workable
from review import R1, submit, collect, fit_budget, parse_json

LIMIT = int(os.environ.get("FIX_LIMIT", "500"))
STATE = DATA / "fix_state.json"
ELIGIBLE = ("r1_confirmed", "cross_checked", "verified", "disputed")

SYSTEM = """You are a Nigerian legislative drafter with comparative law expertise. You get a provision of a Nigerian
law and a defect found in it. Propose the change that best cures the defect while keeping the legitimate purpose of
the provision. Choose the lightest effective action: amend the wording, delete words, insert a safeguard, repeal the
provision, or rely on another law that already covers the ground. Draft in the style of Nigerian Acts (\"shall\",
numbered subsections, defined terms). Include consequential changes to other laws where needed.
Back the proposal with authority: the 1999 Constitution (as altered) and other Nigerian laws; Nigerian court
decisions and ECOWAS Court decisions; comparable provisions or reforms in the UK, Ghana, Kenya, South Africa, India
and other common-law jurisdictions; international standards (ICCPR, African Charter, CEDAW, UN guidance, FATF, OECD,
etc.). Cite cases ONLY if you are certain they exist, with the citation; otherwise leave case_law empty. Never invent
statutes, section numbers or cases.
Tracked changes: each "from" must be copied exactly from the provision text (a phrase of 3-40 words); "to" is the
replacement ("" to delete). Use "insert_after" with an exact "anchor" phrase to add new words.
Reply with JSON only:
{"action":"amend|delete|insert|repeal|rely_on_other_law|no_change","summary":"one sentence on the change",
"changes":[{"op":"replace|delete|insert_after","from":"exact words (replace/delete)","anchor":"exact words (insert_after)","to":"new words"}],
"new_text":"the full provision as it would read after the change, or empty if repealed",
"consequential":[{"law":"title of other law","section":"","change":"what must change there"}],
"basis":{"nigerian_law":["..."],"case_law":["..."],"comparative":["jurisdiction: how it is done there"],"standards":["..."]},
"tradeoffs":"1-2 sentences on what the change costs or risks","confidence":0-10}"""


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def valid_changes(text, changes):
    t = norm(text)
    out = []
    for c in changes or []:
        key = c.get("anchor") if c.get("op") == "insert_after" else c.get("from")
        if key and len(key) >= 8 and norm(key) in t and (c.get("op") in ("replace", "delete", "insert_after")):
            out.append({k: c.get(k, "") for k in ("op", "from", "anchor", "to")})
    return out


def main():
    if not review.KEY:
        print("fixes: no API key"); return
    findings = load_json(DATA / "findings.json", [])
    idx = {f["id"]: f for f in findings}
    st = load_json(STATE, {"pending": {}})
    got = 0

    def apply(res, meta):
        n = 0
        for cid, text in res.items():
            fid = meta.get(cid)
            f = idx.get(fid)
            j = parse_json(text)
            if not f or not j or not j.get("action"):
                continue
            law = load_json(LAWS / f"{f['law_id']}.json") or {}
            sec = next((s for s in law.get("sections", []) if s["num"] == f["section"]), None)
            j["changes"] = valid_changes(sec["text"] if sec else f["quote"], j.get("changes"))
            j["h"] = sha((sec or {}).get("text", f["quote"]))[:10]
            f["fix"] = j
            n += 1
        return n

    for bid, meta in list(st["pending"].items()):
        res = collect(bid)
        if res is None:
            continue
        got += apply(res, meta)
        del st["pending"][bid]
    reqs, meta = [], {}
    if not st["pending"]:
        todo = sorted((f for f in findings if f.get("kind", "issue") == "issue" and f["status"] in ELIGIBLE and not f.get("fix") and workable(f["law_id"])),
                      key=lambda f: -f["scores"]["urgency"])
        for f in todo[:LIMIT]:
            law, txt = review.section_text(f)
            rv = f.get("review") or {}
            user = (f"Law: {law.get('title')} (c.{law.get('year') or 'unknown'}), status: {law.get('status', '')}\n\nProvision:\n{txt or f['quote']}\n\n"
                    f"Defect [{f['category']}]: {rv.get('headline') or f['label']}\n{rv.get('what_is_wrong') or f.get('detail', '')}\n"
                    f"{rv.get('why_it_matters', '')}\n{('Which law prevails: ' + rv['which_prevails']) if rv.get('which_prevails') else ''}")
            cid = f"x-{f['id']}"
            reqs.append({"custom_id": cid, "params": {"model": R1, "max_tokens": 1800, "system": SYSTEM,
                         "messages": [{"role": "user", "content": user}]}})
            meta[cid] = f["id"]
        reqs = fit_budget(reqs)
    if reqs:
        bid = submit(reqs)
        m = {r["custom_id"]: meta[r["custom_id"]] for r in reqs}
        print(f"fixes: submitted {len(reqs)} issues")
        res = collect(bid)
        if res is None:
            st["pending"][bid] = m
        else:
            got += apply(res, m)
    save_json(DATA / "findings.json", findings)
    save_json(STATE, st)
    print(f"fixes: +{got}; {sum(1 for f in findings if f.get('fix'))} issues have a suggested change")


if __name__ == "__main__":
    main()
