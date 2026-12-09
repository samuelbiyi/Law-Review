"""Legal repercussions for the Impact Simulator. For provisions that matter (they create offences or
powers, carry findings, or other sections depend on them), Reader 1 sets out what would follow, for good
and ill, if the provision were repealed or amended to cure its defects: who gains and loses protection,
gaps and conflicts left behind, transitional problems, litigation and constitutional points.
Stored in data/impacts.json and shown in the simulator and on provision pages. Paced by the budget."""
import os, re
from collections import defaultdict
from common import DATA, LAWS, load_json, save_json, registry, sha
import review
from review import R1, submit, collect, fit_budget, parse_json
from deep import PRIORITY

STORE = DATA / "impacts.json"
LIMIT = int(os.environ.get("IMPACT_LIMIT", "400"))
COERCE = re.compile(r"offence|liable on conviction|arrest|detain|search|seize|forfeit|licen[cs]e|tax|levy|penalt|power|may by order|regulations", re.I)

SYSTEM = """You advise Nigerian legislators on the consequences of changing a statutory provision. You get the
provision, the law it sits in, provisions that depend on it and any defects already found in it. Set out the
realistic legal repercussions, good and bad, of (1) repealing it outright and (2) amending it to cure the defects
found (or, if none, to modernise it). Think about: who gains or loses protection or liability; gaps left in the
law and whether other provisions or laws fill them; effect on pending cases, licences, appointments and revenue;
risk of challenge under the 1999 Constitution; enforcement and institutional effects; international obligations.
Be specific to Nigeria and to this text. Never invent cases or statistics.
Reply with JSON only:
{"repeal":{"positive":["..."],"negative":["..."]},"amend":{"what":"one sentence on the amendment assumed",
"positive":["..."],"negative":["..."]},"affected":["groups or bodies affected"],"transition":"what transitional
provision would be needed","constitutional":"constitutional points, or empty","confidence":0-10}
Two to four short points per list, each one sentence."""


def main():
    if not review.KEY:
        print("impacts: no API key"); return
    reg = registry()
    store = load_json(STORE, {"items": {}, "pending": {}})
    findings = [f for f in load_json(DATA / "findings.json", []) if f.get("kind", "issue") == "issue" and f["status"] != "rejected"]
    G = load_json(DATA / "graph.json", {"edges": [], "defs": {}})
    dep = defaultdict(set)
    for fl, fp, tl, tp, typ, _ in G["edges"]:
        if typ in ("ref_internal", "ref_external") and tp:
            dep[(tl, tp)].add((fl, fp))
    for lid, d in G["defs"].items():
        for term, num in d.items():
            dep[(lid, num)].add((lid, f"uses '{term}'"))
    fby = defaultdict(list)
    for f in findings:
        fby[(f["law_id"], f["section"])].append(f)

    def apply(res, meta):
        n = 0
        for cid, text in res.items():
            k = meta.get(cid)
            j = parse_json(text)
            if k and j and j.get("repeal"):
                store["items"][k[0]] = {**j, "h": k[1]}
                n += 1
        return n

    got = 0
    for bid, meta in list(store["pending"].items()):
        res = collect(bid)
        if res is None:
            continue
        got += apply(res, meta)
        del store["pending"][bid]

    def pri(lid):
        t = f"{lid} {reg[lid].get('title','')}".lower()
        return next((i for i, p in enumerate(PRIORITY) if re.search(p, t)), len(PRIORITY))
    from common import workable
    ids = sorted((k for k, v in reg.items() if v.get("jurisdiction", "Federal") == "Federal" and workable(k)
                  and not re.search(r"repeal|supersed|amending", f"{k} {v.get('status','')}", re.I)), key=lambda k: (pri(k), k))
    reqs, meta = [], {}
    if not store["pending"]:
        for lid in ids:
            law = load_json(LAWS / f"{lid}.json") or {}
            for s in law.get("sections", []):
                t = s.get("text", "")
                key = (lid, s["num"])
                if len(t) < 120:
                    continue
                if not (fby.get(key) or len(dep.get(key, ())) >= 2 or COERCE.search(t)):
                    continue
                h = sha(t)[:10]
                k = f"{lid}|{s['num']}"
                if store["items"].get(k, {}).get("h") == h:
                    continue
                deps = sorted(dep.get(key, ()))[:15]
                dtxt = "\n".join(f"- {reg.get(a, {}).get('title', a)}, {b}" for a, b in deps) or "- none found"
                ftxt = "\n".join(f"- {f['label']}: {(f.get('review') or {}).get('what_is_wrong') or f.get('detail','')}"[:400] for f in fby.get(key, [])[:5]) or "- none found"
                user = (f"Law: {law['title']} (c.{law.get('year') or 'unknown'})\nSection {s['num']}. {s.get('heading','')}\n{t[:6000]}\n\n"
                        f"Provisions that depend on it:\n{dtxt}\n\nDefects already found:\n{ftxt}")
                cid = f"i-{sha(k)[:20]}"
                reqs.append({"custom_id": cid, "params": {"model": R1, "max_tokens": 1100, "system": SYSTEM,
                             "messages": [{"role": "user", "content": user}]}})
                meta[cid] = [k, h]
                if len(reqs) >= LIMIT:
                    break
            if len(reqs) >= LIMIT:
                break
        reqs = fit_budget(reqs)
    if reqs:
        bid = submit(reqs)
        m = {r["custom_id"]: meta[r["custom_id"]] for r in reqs}
        print(f"impacts: submitted {len(reqs)} provisions")
        res = collect(bid)
        if res is None:
            store["pending"][bid] = m
        else:
            got += apply(res, m)
    save_json(STORE, store)
    print(f"impacts: +{got}; {len(store['items'])} provisions analysed so far")


if __name__ == "__main__":
    main()
