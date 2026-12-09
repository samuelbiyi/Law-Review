"""Consolidate amended laws: apply each amending Act we hold to its principal Act, so the current wording is
what gets checked, read and shown. Every change must quote the amending instruction it comes from (verified
against the amending Act's text); unverified changes are dropped. The original wording is kept beside it.
Output: data/consolidated/<law>.json, then applied to data/laws/<law>.json by common.apply_consolidation."""
import re
from common import DATA, LAWS, load_json, save_json, registry, sha, apply_consolidation
from review import R1
import batchjob

OUT = DATA / "consolidated"
OUT.mkdir(exist_ok=True)

SYSTEM = """You consolidate Nigerian legislation. You get an amending Act and the affected sections of its
principal Act. Apply every amendment exactly as instructed and give the full resulting text of each affected
section, or mark it repealed. Do not paraphrase, improve or summarise: keep the principal Act's words except
where the amending Act changes them, and use the amending Act's words for anything substituted or inserted.
For each change, quote the amending instruction verbatim (at least 8 consecutive words from the amending Act).
Reply with JSON only: {"changes":[{"section":"24","action":"substituted|amended|inserted|repealed",
"text":"full section text after amendment (empty if repealed)","instruction":"verbatim quote"}]}"""


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def build(st, limit):
    reg = registry()
    V = load_json(DATA / "versions.json", {"laws": {}})["laws"]
    work, total = [], 0
    for p, vv in V.items():
        if p not in reg:
            continue
        for ev in vv.get("events", []):
            a = ev.get("by_law")
            if ev.get("type") != "amendment" or not a or a not in reg:
                continue
            key = f"{p}|{a}"
            if key in st["done"]:
                continue
            total += 1
            if len(work) >= limit:
                continue
            am = load_json(LAWS / f"{a}.json") or {}
            pr = load_json(LAWS / f"{p}.json") or {}
            amtext = "\n\n".join(f"Section {s['num']}. {s.get('heading', '')}\n{s['text']}" for s in am.get("sections", []))[:40000]
            nums = set(ev.get("sections") or []) | set(re.findall(r"\bsections?\s+(\d{1,3}[A-Z]?)", amtext, re.I))
            secs = [s for s in pr.get("sections", []) if s["num"] in nums or s["num"].rstrip("ABCDEFGH") in nums]
            ptxt = "\n\n".join(f"Section {s['num']}. {s.get('heading', '')}\n{s.get('text_original') or s['text']}" for s in secs)[:40000]
            toc = ", ".join(s["num"] for s in pr.get("sections", []))[:3000]
            work.append((f"cn-{sha(key)[:24]}", {"model": R1, "max_tokens": 12000, "system": SYSTEM,
                         "messages": [{"role": "user", "content": f"Principal Act: {reg[p]['title']}\nIts sections: {toc}\n\nAffected sections (current wording):\n{ptxt}\n\n---\nAmending Act: {reg[a]['title']}\n{amtext}"}]},
                         {"key": key, "p": p, "a": a, "year": ev.get("year")}))
    st["remaining"] = max(0, total - len(work))
    return work


def grams(t, n=5):
    w = norm(t).split()
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def spliced(text, pool):
    """True when the new wording is assembled from official text (principal or amending Act), not written fresh."""
    w = norm(text).split()
    if len(w) < 5:
        return True
    hit = [False] * len(w)
    for i in range(len(w) - 4):
        if " ".join(w[i:i + 5]) in pool:
            for k in range(i, i + 5):
                hit[k] = True
    return sum(hit) / len(w) >= 0.93


def apply(m, j):
    am = load_json(LAWS / f"{m['a']}.json") or {}
    pr = load_json(LAWS / f"{m['p']}.json") or {}
    src = norm(" ".join(s.get("heading", "") + " " + s["text"] for s in am.get("sections", [])))
    pool = grams(src) | grams(" ".join((s.get("text_original") or s["text"]) for s in pr.get("sections", [])))
    store = load_json(OUT / f"{m['p']}.json", {"sections": {}, "by": []})
    ok = 0
    for c in (j or {}).get("changes", []):
        num, ins = str(c.get("section", "")).strip(), norm(c.get("instruction"))
        if not num or len(ins.split()) < 6 or ins not in src:
            continue  # must trace to the amending Act's own words
        act = c.get("action", "amended")
        if act != "repealed" and (len(c.get("text", "")) < 20 or not spliced(c["text"], pool)):
            continue  # new wording must come from the official texts
        store["sections"][num] = {"text": "" if act == "repealed" else c["text"].strip(), "action": act,
                                  "by_law": m["a"], "year": m["year"], "instruction": c["instruction"][:600]}
        ok += 1
    if m["a"] not in store["by"]:
        store["by"].append(m["a"])
    save_json(OUT / f"{m['p']}.json", store)
    law = load_json(LAWS / f"{m['p']}.json")
    if law and apply_consolidation(m["p"], law):
        save_json(LAWS / f"{m['p']}.json", law)
    return ok > 0


if __name__ == "__main__":
    st = load_json(DATA / "consolidate_state.json", {"pending": {}, "done": []})
    batchjob.run("consolidate", build, apply, 200)
    st = load_json(DATA / "consolidate_state.json", {"pending": {}, "done": []})
    print(f"consolidate: {len(list(OUT.glob('*.json')))} laws carry amendments; {st.get('remaining', 0)} amending Acts left")
