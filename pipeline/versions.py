"""Legal Time Machine v1: event timeline per Act and amendment instructions per provision.
Does not reconstruct consolidated wording (mandate §9: no unsupported inference). It records:
- commencement (from the Act's own commencement line), LFN 2004 consolidation (law as at 31 Dec 2002),
- amending Acts in the corpus and the sections they amend, delete or insert, with the instruction wording,
- replacement by a later principal Act (status 'superseded').
Output: data/versions.json"""
import re
from collections import defaultdict
from common import DATA, LAWS, load_json, save_json, registry
from graph import norm

INSTR = re.compile(r"\bsections?\s+(\d{1,4}[A-Z]?)(?:\s*\([^)]*\))*\s+of the Pri\w*\s+Act\s+(?:is|are)\s+(?:hereby\s+)?(amended|deleted|repealed|substituted)", re.I)
INSERT = re.compile(r"(?:insert(?:ing|ed)?|new section)\s+(?:a new section\s+)?[“\"]?(\d{1,4}[A-Z]?)[.\s]", re.I)
PRINCIPAL = re.compile(r"amend(?:s|ed)? the ([A-Z][^,.;]{3,120}?(?:Act|Decree)(?:,?\s*(?:Cap\.?\s*[\w\s]+?LFN\s*2004|\d{4}))?)", re.I)


def principal_of(law, by_norm, lid):
    t = re.sub(r"\(?amendment\)?|\bact\b|\bdecree\b|\d{4}", " ", law["title"], flags=re.I)
    hit = by_norm.get(norm(t))
    if hit:
        return [h for h in hit if h != lid][:1]
    first = " ".join(s["text"][:600] for s in law["sections"][:3])
    m = PRINCIPAL.search(first)
    if m:
        hit = by_norm.get(norm(m.group(1)))
        if hit:
            return [h for h in hit if h != lid][:1]
    return []


def run():
    reg = registry()
    by_norm = defaultdict(list)
    for lid, v in reg.items():
        if "amend" not in v["title"].lower():
            by_norm[norm(v["title"])].append(lid)
    out = {lid: {"events": [], "provisions": defaultdict(list)} for lid in reg}
    for lid, v in reg.items():
        law_year = v.get("year")
        if law_year:
            out[lid]["events"].append({"year": law_year, "type": "commencement", "label": "Commencement", "source": "Act's commencement line"})
        if v.get("collection") == "LFN 2004":
            out[lid]["events"].append({"year": 2004, "type": "consolidation", "label": "Consolidated in Laws of the Federation 2004 (law as at 31 Dec 2002)", "source": "LFN 2004"})
        if str(v.get("status", "")).startswith("superseded"):
            out[lid]["events"].append({"year": None, "type": "replaced", "label": v["status"].capitalize(), "source": "registry"})
    unmatched = []
    for lid, v in reg.items():
        if "amend" not in v["title"].lower():
            continue
        law = load_json(LAWS / f"{lid}.json")
        pr = principal_of(law, by_norm, lid)
        yr = v.get("year")
        if not pr:
            unmatched.append(v["title"]); continue
        p = pr[0]
        touched = []
        for s in law["sections"]:
            blob = f"{s['heading']} {s['text']}"
            for m in INSTR.finditer(blob):
                num, kind = m.group(1), m.group(2).lower()
                kind = "repealed" if kind in ("deleted", "repealed") else "amended"
                start = max(0, m.start() - 10)
                out[p]["provisions"][num].append({"year": yr, "kind": kind, "by_law": lid, "by_section": s["num"],
                                                  "instruction": re.sub(r"\s+", " ", blob[start:start + 600]).strip()})
                touched.append(num)
            for m in INSERT.finditer(s["text"]):
                if re.search(r"principal act", s["text"], re.I):
                    out[p]["provisions"][m.group(1)].append({"year": yr, "kind": "inserted", "by_law": lid, "by_section": s["num"],
                                                             "instruction": re.sub(r"\s+", " ", s["text"][:600]).strip()})
                    touched.append(m.group(1))
        out[p]["events"].append({"year": yr, "type": "amendment", "label": f"Amended by {v['title']}", "by_law": lid,
                                 "sections": sorted(set(touched), key=lambda x: (len(x), x)), "source": "amending Act in corpus"})
        out[lid]["events"].append({"year": yr, "type": "amends", "label": f"Amends {reg[p]['title']}", "by_law": p, "source": "this Act"})
    for lid in out:
        for num, lst in out[lid]["provisions"].items():
            seen, ded = set(), []
            for a in lst:
                k = (a["by_law"], a["by_section"], a["kind"])
                if k not in seen:
                    seen.add(k); ded.append(a)
            out[lid]["provisions"][num] = ded
        out[lid]["events"].sort(key=lambda e: (e["year"] or 9999))
        out[lid]["provisions"] = dict(out[lid]["provisions"])
    save_json(DATA / "versions.json", {"laws": out, "unmatched_amending_acts": unmatched})
    n = sum(len(x["provisions"]) for x in out.values())
    print(f"amendment links to {n} provisions; unmatched amending Acts: {len(unmatched)}")


if __name__ == "__main__":
    run()
