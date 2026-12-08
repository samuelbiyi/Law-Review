"""Knowledge graph v1 (deterministic). Edges carry type, method and confidence.
- ref_internal: provision -> provision in the same Act ("section 12")
- ref_external: provision -> another Act in the corpus, matched by title
- defines / uses_term: definitions and where defined terms are used
Output: data/graph.json"""
import re
from collections import defaultdict
from common import DATA, LAWS, load_json, save_json, registry

XREF = re.compile(r"\bsections?\s+(\d{1,4})([A-Z]?)\b")
LAWREF = re.compile(r"\b(?:the\s+)?((?:[A-Z][\w'()-]*,?\s+(?:of\s+|and\s+|the\s+)?){1,10}?)(Act|Decree|Ordinance|Code|Law)(?:,?\s+((?:19|20)\d\d))?")
DEFN = re.compile(r"[\"“']([A-Za-z][A-Za-z \-]{1,40})[\"”']\s+(?:means|includes|has the meaning)")
STOP = {"this act", "the act", "principal act", "an act", "any act", "that act", "said act"}


def norm(t):
    t = t.lower()
    t = re.sub(r"\b(cap\.?\s*\w+|lfn|\d{4}|no\.?\s*\d+|etc\.?|the|of|and|act|decree|ordinance|law)\b", " ", t)
    return re.sub(r"[^a-z]", "", t)


def run():
    reg = registry()
    by_norm = defaultdict(list)
    for lid, v in reg.items():
        by_norm[norm(v["title"])].append(lid)
    edges, defs, unresolved = [], {}, defaultdict(set)
    const_id = next((k for k, v in reg.items() if v["title"].lower().startswith("constitution of the federal republic")), None)
    for lid, meta in reg.items():
        law = load_json(LAWS / f"{lid}.json")
        secs = law["sections"]
        nums = {s["num"] for s in secs}
        code = sum(1 for s in secs if s["num"].startswith("Sch.")) > 50
        # definitions
        d = {}
        for s in secs[:15]:
            for t in DEFN.findall(s["text"]):
                t = t.strip()
                if len(t) > 2:
                    d.setdefault(t, s["num"])
        defs[lid] = d
        terms = [(t, re.compile(r"\b" + re.escape(t) + r"\b", re.I)) for t in d if len(t) > 3]
        for s in secs:
            t = s["text"]
            for m in XREF.finditer(t):
                after = t[m.end():m.end() + 60]
                if re.match(r"\s*(\(\w+\))*\s*(of|in) the (?!this)", after) and not re.match(r"\s*(\(\w+\))*\s*of this", after):
                    continue
                n = m.group(1) + m.group(2)
                cand = n if n in nums else (f"Sch.{n}" if code and s["num"].startswith("Sch.") and f"Sch.{n}" in nums else None)
                if cand and cand != s["num"]:
                    edges.append([lid, s["num"], lid, cand, "ref_internal", 0.9])
            for m in LAWREF.finditer(t):
                name = re.sub(r"\s+", " ", m.group(1) + m.group(2)).strip()
                if name.lower() in STOP or len(name) > 90:
                    continue
                hit = by_norm.get(norm(name))
                if hit and hit[0] != lid:
                    edges.append([lid, s["num"], hit[0], None, "ref_external", 0.7])
                elif not hit and norm(name):
                    unresolved[lid].add(name)
            if const_id and const_id != lid:
                for m in re.finditer(r"\bsections?\s+(\d{1,3}[A-Z]?)(?:\s*\(\w+\))*\s+of the Constitution|\bthe Constitution\b", t):
                    edges.append([lid, s["num"], const_id, m.group(1) if m.group(1) else None, "ref_external", 0.8])
            for term, rx in terms:
                if s["num"] != d[term] and rx.search(t):
                    edges.append([lid, s["num"], lid, d[term], "uses_term", 0.6])
    # de-duplicate
    seen, out = set(), []
    for e in edges:
        k = tuple(e[:5])
        if k not in seen:
            seen.add(k); out.append(e)
    save_json(DATA / "graph.json", {"edges": out, "defs": defs, "unresolved": {k: sorted(v) for k, v in unresolved.items()},
                                     "edge_fields": ["from_law", "from_prov", "to_law", "to_prov", "type", "confidence"]})
    from collections import Counter
    print(len(out), "edges", Counter(e[4] for e in out))


if __name__ == "__main__":
    run()
