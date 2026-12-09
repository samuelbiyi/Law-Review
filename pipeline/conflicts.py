"""Conflicts between laws. Sections of different laws in force that deal with the same subject (found by
shared, uncommon phrases such as "virtual assets" or "lawful interception") are paired and read together
by Reader 1, which reports contradictory duties, clashing authorities, inconsistent definitions, double
regulation or taxation and different penalties for the same conduct, and says which law likely prevails.
Both quotes must be found in the texts or the result is dropped. Findings then go to Reader 2."""
import math, os, re
from collections import defaultdict, Counter
from common import DATA, LAWS, load_json, save_json, registry, sha
import review
from review import R1, submit, collect, fit_budget, parse_json

STATE = DATA / "conflict_state.json"
LIMIT = int(os.environ.get("CONFLICT_LIMIT", "400"))
STOP = set("""a an the of to in on for by with and or not be is are was were shall may any such this that other than
under section sections act subsection paragraph person persons provided provision provisions accordance purpose purposes
time within made make law laws federal nigeria government minister commission board day days year years part
which who whom where when there their its his her him it as at from into upon after before being been has have had
all each every no nor if so same said thereof therein hereby herein""".split())
REGULATORY = re.compile(r"\b(shall|power|offence|licen[cs]e|tax|levy|regulat|approv|register|penalt|fine|prohibit|exclusive)\w*", re.I)
LIVE = re.compile(r"repeal|supersed|amending act", re.I)

SYSTEM = """You are a senior Nigerian lawyer checking whether two statutory provisions from DIFFERENT laws conflict.
Report a conflict only if a careful practitioner would: contradictory duties or prohibitions; two regulators or
agencies given the same power or exclusive mandate (clashing authorities); the same term defined inconsistently
in a way that changes outcomes; the same conduct taxed, licensed or punished twice or with very different
penalties; one law requiring what the other forbids; a later law silently overriding an earlier one without
repealing it. Mere overlap in subject, or one law expressly deferring to the other, is not a conflict.
Say which provision is likely to prevail (later law, specific over general, Constitution, express savings) and
the practical effect on people and businesses. Never invent cases.
Reply with JSON only:
{"conflict":true|false,"type":"clashing_authorities|inter_law_conflict","quote_a":"exact words from provision A, 6-30 words",
"quote_b":"exact words from provision B, 6-30 words","headline":"<=14 words","what_is_wrong":"2-4 sentences",
"why_it_matters":"2-3 sentences","which_prevails":"1-2 sentences","suggested_fix":"concrete action",
"scores":{"consequence":0-10,"abuse_risk":0-10,"vagueness":0-10,"obsolescence":0-10},"confidence":0-10}"""


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def phrases(text):
    w = [x for x in re.findall(r"[a-z]{3,}", text.lower())]
    out = set()
    for a, b in zip(w, w[1:]):
        if a not in STOP and b not in STOP:
            out.add(f"{a} {b}")
    return out


def candidates(reg):
    from common import workable
    ids = [k for k, v in reg.items() if v.get("jurisdiction", "Federal") == "Federal" and workable(k) and not LIVE.search(f"{k} {v.get('status','')}")
           and v.get("sections", 0) >= 3]
    secs, law_df = {}, Counter()
    for lid in ids:
        law = load_json(LAWS / f"{lid}.json") or {}
        seen = set()
        for s in law.get("sections", []):
            t = s.get("text", "")
            if not (200 <= len(t) <= 8000) or not REGULATORY.search(t):
                continue
            ph = phrases(t)
            secs[(lid, s["num"])] = ph
            seen |= ph
        law_df.update(seen)
    n = max(1, len(ids))
    good = {p for p, c in law_df.items() if 2 <= c <= 6}
    idx = defaultdict(list)
    for key, ph in secs.items():
        for p in ph & good:
            idx[p].append(key)
    score = Counter()
    for p, keys in idx.items():
        if len(keys) > 30:
            continue
        w = math.log(n / law_df[p])
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a, b = keys[i], keys[j]
                if a[0] != b[0]:
                    score[(a, b) if a < b else (b, a)] += w
    import difflib
    def base(k):
        return re.sub(r"\b(cap|act|amendment|establishment|est|etc|no|of|the|and|lfn|\w?\d+\w?)\b|[^a-z ]", " ", reg[k].get("title", k).lower()).split()
    per_pair, out = Counter(), []
    for (a, b), sc in score.most_common():
        if sc < 8:
            break
        lp = (a[0], b[0])
        if difflib.SequenceMatcher(None, " ".join(base(a[0])), " ".join(base(b[0]))).ratio() > 0.6:
            continue  # versions or amendments of the same law
        pa, pb = secs[a], secs[b]
        if len(pa & pb) / max(1, min(len(pa), len(pb))) > 0.5:
            continue  # copied text, not a conflict
        if per_pair[lp] >= 3:
            continue
        per_pair[lp] += 1
        out.append((a, b, sc))
    return out


def section(lid, num):
    law = load_json(LAWS / f"{lid}.json") or {}
    for s in law.get("sections", []):
        if s["num"] == num:
            return law, s
    return law, None


def main():
    if not review.KEY:
        print("conflicts: no API key"); return
    reg = registry()
    st = load_json(STATE, {"done": [], "pending": {}})
    findings = load_json(DATA / "findings.json", [])
    have = {f["id"] for f in findings}
    added = 0

    def apply(res, meta):
        nonlocal added
        for cid, text in res.items():
            m = meta.get(cid)
            j = parse_json(text)
            if not m or not j or not j.get("conflict") or float(j.get("confidence", 0)) < 6:
                continue
            (la, na), (lb, nb) = m[1], m[2]
            law_a, sa = section(la, na)
            law_b, sb = section(lb, nb)
            if not sa or not sb:
                continue
            qa, qb = j.get("quote_a", ""), j.get("quote_b", "")
            if len(qa) < 15 or len(qb) < 15 or norm(qa) not in norm(sa["text"]) or norm(qb) not in norm(sb["text"]):
                continue
            cat = j.get("type") if j.get("type") in ("clashing_authorities", "inter_law_conflict") else "inter_law_conflict"
            fid = sha(f"conflict{la}{na}{lb}{nb}")[:12]
            if fid in have:
                continue
            sc = j.get("scores") or {}
            c, a, v, o = (float(sc.get(k, 0)) for k in ("consequence", "abuse_risk", "vagueness", "obsolescence"))
            findings.append({"id": fid, "law_id": la, "law_title": law_a.get("title"), "section": na, "section_heading": sa.get("heading", ""),
                "other_law": lb, "other_law_title": law_b.get("title"), "other_section": nb, "other_quote": qb,
                "category": cat, "label": j.get("headline") or "Conflicts with another law", "detail": j.get("what_is_wrong", ""),
                "quote": qa, "offence": None, "method": "conflict_read", "kind": "issue", "status": "r1_confirmed", "escalated": False,
                "checks": {"pattern": False, "second_reader": False},
                "scores": {"consequence": c, "abuse_risk": a, "vagueness": v, "obsolescence": o,
                           "urgency": round(0.35 * c + 0.35 * a + 0.15 * v + 0.15 * o, 1)},
                "review": {"verdict": "confirmed", "category": cat, **{k: j.get(k, "") for k in ("headline", "what_is_wrong", "why_it_matters",
                           "which_prevails", "suggested_fix", "confidence")}}})
            have.add(fid); added += 1

    for bid, meta in list(st["pending"].items()):
        res = collect(bid)
        if res is None:
            continue
        apply(res, {k: (v[0], tuple(v[1]), tuple(v[2])) for k, v in meta.items()})
        st["done"] += [v[0] for v in meta.values()]
        del st["pending"][bid]
    reqs, meta = [], {}
    if not st["pending"]:
        done = set(st["done"])
        for a, b, _ in candidates(reg):
            key = sha(f"{a}{b}")[:16]
            if key in done:
                continue
            law_a, sa = section(*a)
            law_b, sb = section(*b)
            if not sa or not sb:
                continue
            user = (f"Provision A: {law_a['title']} (c.{law_a.get('year') or 'unknown'}), section {a[1]}\n{sa['text'][:6000]}\n\n"
                    f"Provision B: {law_b['title']} (c.{law_b.get('year') or 'unknown'}), section {b[1]}\n{sb['text'][:6000]}")
            cid = f"c-{key}"
            reqs.append({"custom_id": cid, "params": {"model": R1, "max_tokens": 900, "system": SYSTEM,
                         "messages": [{"role": "user", "content": user}]}})
            meta[cid] = (key, list(a), list(b))
            if len(reqs) >= LIMIT:
                break
        reqs = fit_budget(reqs)
    if reqs:
        bid = submit(reqs)
        m = {r["custom_id"]: meta[r["custom_id"]] for r in reqs}
        print(f"conflicts: submitted {len(reqs)} pairs of provisions")
        res = collect(bid)
        if res is None:
            st["pending"][bid] = m
        else:
            apply(res, {k: (v[0], tuple(v[1]), tuple(v[2])) for k, v in m.items()})
            st["done"] += [v[0] for v in m.values()]
    save_json(DATA / "findings.json", findings)
    save_json(STATE, st)
    print(f"conflicts: {added} conflicts between laws added; {len(st['done'])} pairs read so far")


if __name__ == "__main__":
    main()
