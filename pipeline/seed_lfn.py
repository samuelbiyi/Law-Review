"""Import the public LFN 2004 dataset (github.com/mykeels/nigerian-laws) as the seed corpus.
Usage: python pipeline/seed_lfn.py <path-to-clone>"""
import re, sys
from pathlib import Path
from common import LAWS, registry, save_registry, save_json, slugify, sha
from parse import parse_sections, commencement_year

GH = "https://github.com/mykeels/nigerian-laws/blob/master/"
CAP = re.compile(r"cap-?([a-z])-?(\d+[a-z]?)", re.I)


def title_of(text, fname):
    lines = [l.strip() for l in text.split("\n")]
    for i, l in enumerate(lines[:400]):
        if re.match(r"^an act\b", l, re.I):
            for j in range(i - 1, max(0, i - 8), -1):
                t = lines[j].strip("# *")
                if len(t) > 6 and t.upper() == t and re.search(r"[A-Z]{3}", t):
                    return t.title().replace("'S", "'s")
            break
    base = re.sub(r"-?(cap|no)-.*$", "", Path(fname).stem)
    return base.replace("-", " ").title()


SMALL = {"of", "and", "the", "for", "in", "on", "to", "etc", "a", "an", "by", "with"}


def nice_title(fname):
    base = Path(fname).stem
    base = re.sub(r"-(cap-?[a-z]-?\d+[a-z]?|c\d+)-lfn-2004$", "", base)
    base = re.sub(r"-(no-\d+-?\d{4}|lfn-2004)$", "", base)
    words = base.split("-")
    out = []
    for i, w in enumerate(words):
        if w == "etc":
            out.append("etc.")
        elif i and w in SMALL:
            out.append(w)
        else:
            out.append(w.capitalize())
    t = " ".join(out)
    return t.replace("Childs Right", "Child's Rights")


def main(src):
    src = Path(src)
    reg = {k: v for k, v in registry().items() if v.get('origin') != 'seed'}
    n = 0
    seen = set()
    for f in sorted(src.glob("*/*.md")):
        text = f.read_text(errors="ignore")
        if len(text) < 1500:
            continue  # empty stubs in the dataset
        title = nice_title(f.name)
        m = CAP.search(f.name)
        cap = f"{m.group(1).upper()}{m.group(2).upper()}" if m else None
        lid = slugify(title + (f"-cap-{cap}" if cap else f"-{f.parent.name}"))
        if lid in seen:
            lid = f"{lid}-{f.parent.name}-{sha(f.name)[:4]}"
        seen.add(lid)
        secs = parse_sections(text)
        if len(secs) < 2:
            continue
        rel = f"{f.parent.name}/{f.name}"
        law = {
            "id": lid, "title": title, "cap": cap,
            "collection": "LFN 2004" if f.parent.name == "2004" else f"Annual volume {f.parent.name}",
            "year": commencement_year(text) or (int(f.parent.name) if f.parent.name != "2004" else None),
            "status": "in force (per LFN 2004; verify against LFN 2025)",
            "sources": [
                {"name": "Text used (LFN dataset on GitHub)", "url": GH + rel},
                {"name": "PLAC Laws of Nigeria compendium", "url": "https://lawsofnigeria.placng.org/index.php"},
            ],
            "text_hash": sha(text),
            "sections": secs,
        }
        save_json(LAWS / f"{lid}.json", law)
        reg[lid] = {k: law[k] for k in ("title", "cap", "collection", "year", "status", "text_hash")}
        reg[lid]["sections"] = len(secs)
        reg[lid]["origin"] = "seed"
        n += 1
    save_registry(reg)
    print(f"seeded {n} laws")


if __name__ == "__main__":
    main(sys.argv[1])
