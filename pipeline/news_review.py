"""News alerts: when a report says a law was used (an arrest, a charge, a ruling, a regulator's action) or
relied on, Reader 1 reads the report beside the provision and the issues already found in it, and says
whether the law looks appropriately applied, questionable or problematic, which known flaws are in play,
and what someone affected (or their lawyer) should know. The report is read to make the assessment and
is not stored; only the assessment, in our own words, is kept with the headline and link."""
import os, re
from collections import defaultdict
from common import DATA, LAWS, http_get, load_json, save_json, registry
import review
from review import R1, submit, collect, fit_budget, parse_json

STORE = DATA / "news.json"
LIMIT = int(os.environ.get("NEWS_REVIEW_LIMIT", "300"))
USE_KINDS = {"enforcement", "judicial", "misuse", "constitutional"}

SYSTEM = """You assess how a Nigerian law is being used, based on a news report. You get the report (or only its
headline), the law, the provisions most likely involved and defects already found in them. Work out what happened
and whether the law looks appropriately applied. Judge fairly: a lawful arrest for genuine fraud under the
Cybercrimes Act is appropriate; using its section 24 against a journalist for criticism is problematic; say
"unclear" when the report does not tell you enough. Consider: whether the conduct reported fits the offence or
power; due process (arrest, detention beyond 24/48 hours, bail, access to a lawyer, charge in court, the right
court); constitutional rights (Chapter IV: liberty, fair hearing, expression, privacy, assembly); known flaws in
the provision; amendments (e.g. section 24 of the Cybercrimes Act was amended in 2024); and whether another law
fits better. Never invent facts, cases or quotes beyond the report. Write in your own words; quote at most a few
words from the report.
Reply with JSON only:
{"relevant":true|false,"use":"arrest|charge|detention|court_ruling|conviction|regulatory_action|reform|commentary|other",
"sections":["section numbers of the law involved, if known"],"what_happened":"1-2 sentences",
"assessment":"appropriate|questionable|problematic|unclear","why":"2-3 sentences",
"flaws_in_play":["short phrases naming known defects that bear on this case"],
"useful_to_know":["2-5 practical points for someone affected or their lawyer, citing sections where possible"],
"rights_at_stake":["e.g. s.35 personal liberty"],"confidence":0-10}"""


def article_text(url):
    if not url.startswith("http") or "news.google.com" in url:
        return ""
    try:
        html = http_get(url, tries=1, timeout=15).text
    except Exception:
        return ""
    html = re.sub(r"(?is)<(script|style|noscript|nav|footer|header|aside|form)[^>]*>.*?</\1>", " ", html)
    paras = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", html)]
    body = "\n".join(p for p in paras if len(p) > 60)
    return body[:7000]


def main():
    if not review.KEY:
        print("news review: no API key"); return
    reg = registry()
    store = load_json(STORE, {"articles": {}})
    arts = store["articles"]
    findings = [f for f in load_json(DATA / "findings.json", []) if f.get("kind", "issue") == "issue" and f["status"] != "rejected"]
    fby = defaultdict(list)
    for f in findings:
        fby[f["law_id"]].append(f)
    pend = store.setdefault("review_pending", {})
    got = 0
    for bid, ids in list(pend.items()):
        res = collect(bid)
        if res is None:
            continue
        for cid, text in res.items():
            aid = ids.get(cid)
            j = parse_json(text)
            if aid in arts and j:
                arts[aid]["review"] = j
                got += 1
        del pend[bid]
    reqs, meta = [], {}
    if not pend:
        todo = [a for a in arts.values() if "review" not in a and a.get("law_id") in reg]
        todo = sorted(todo, key=lambda a: a.get("date") or "", reverse=True)
        todo = [a for a in todo if set(a.get("kinds", [])) & USE_KINDS] + [a for a in todo if not set(a.get("kinds", [])) & USE_KINDS]
        for a in todo:
            body = article_text(a["url"])
            if not body and not (set(a.get("kinds", [])) & USE_KINDS):
                a["review"] = {"skipped": "report not readable"}
                continue
            law = load_json(LAWS / f"{a['law_id']}.json") or {}
            secs = {s["num"]: s for s in law.get("sections", [])}
            rel = []
            if a.get("section") and a["section"] in secs:
                rel.append(secs[a["section"]])
            for f in sorted(fby[a["law_id"]], key=lambda f: -f["scores"]["urgency"])[:4]:
                if f["section"] in secs and secs[f["section"]] not in rel:
                    rel.append(secs[f["section"]])
            ptxt = "\n\n".join(f"Section {s['num']}. {s.get('heading','')}\n{s['text'][:2500]}" for s in rel[:4]) or "(no provision identified)"
            ftxt = "\n".join(f"- s.{f['section']}: {(f.get('review') or {}).get('headline') or f['label']}" for f in fby[a["law_id"]][:10]) or "- none recorded"
            user = (f"Report: {a['headline']} ({a.get('publisher','')}, {a.get('date','')})\n"
                    + (f"Text of the report:\n{body}\n\n" if body else "Only the headline is available.\n\n")
                    + f"Law: {law.get('title', a['law_id'])}\nProvisions likely involved:\n{ptxt}\n\nDefects already found in this law:\n{ftxt}")
            cid = f"n-{a['id'][:30]}"
            reqs.append({"custom_id": cid, "params": {"model": R1, "max_tokens": 900, "system": SYSTEM,
                         "messages": [{"role": "user", "content": user}]}})
            meta[cid] = a["id"]
            a["_headline_only"] = not body
            if len(reqs) >= LIMIT:
                break
        reqs = fit_budget(reqs)
    if reqs:
        bid = submit(reqs)
        m = {r["custom_id"]: meta[r["custom_id"]] for r in reqs}
        print(f"news review: submitted {len(reqs)} reports")
        res = collect(bid)
        if res is None:
            pend[bid] = m
        else:
            for cid, text in res.items():
                j = parse_json(text)
                if j and m.get(cid) in arts:
                    arts[m[cid]]["review"] = j
                    got += 1
    for a in arts.values():
        if "_headline_only" in a and "review" in a and isinstance(a["review"], dict):
            a["review"]["headline_only"] = a.pop("_headline_only")
        a.pop("_headline_only", None)
    save_json(STORE, store)
    n = sum(1 for a in arts.values() if (a.get("review") or {}).get("assessment"))
    print(f"news review: +{got}; {n} reports assessed")


if __name__ == "__main__":
    main()
