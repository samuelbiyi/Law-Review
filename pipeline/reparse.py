"""Re-split every law with the current parser and keep the result where it finds more real sections.
Uses the saved source text where we have it, otherwise the text we already hold."""
import collections, difflib, math, re
from common import DATA, LAWS, RAW, load_json, save_json, registry, save_registry, sha
from parse import parse_sections, quality


def rebuild(secs):
    out = []
    for s in secs:
        n, h, t = str(s.get("num", "")), s.get("heading", ""), s.get("text", "")
        if n.startswith("Sch"):
            out += [h.upper() if "schedule" in h.lower() else "SCHEDULE", t]
        elif h and not t.startswith(h[:20]):
            out += [f"{n}. {h}", t]
        else:
            first, _, rest = t.partition("\n")
            out += [f"{n}. {first}", rest]
    return "\n".join(out)


def dedupe(reg):
    """Same text fetched twice under two spellings of the title: keep the better-spelt record."""
    freq = collections.Counter(t for k in reg for t in k.split("-"))
    def score(k):
        toks = k.split("-")
        return sum(math.log(freq[t]) for t in toks) / len(toks) - 3 * sum(t in ("official", "gazette", "updated") or bool(re.fullmatch(r"\d{4}[a-z]", t)) for t in toks)
    groups = collections.defaultdict(list)
    for k, v in reg.items():
        if v.get("text_hash") and v.get("sections", 0) >= 2:
            groups[v["text_hash"]].append(k)
    gone = 0
    merged = load_json(DATA / "merged_ids.json", {}) if (DATA / "merged_ids.json").exists() else {}
    for ids in groups.values():
        if len(ids) < 2:
            continue
        keep = max(ids, key=score)
        for k in ids:
            if k != keep and difflib.SequenceMatcher(None, k, keep).ratio() > 0.75:
                law = load_json(LAWS / f"{keep}.json")
                other = load_json(LAWS / f"{k}.json")
                urls = {s["url"] for s in law.get("sources", [])}
                law["sources"] = law.get("sources", []) + [s for s in other.get("sources", []) if s["url"] not in urls]
                # a record marked superseded by its own duplicate takes the duplicate's status
                if str(reg[keep].get("status", "")).lower().startswith("superseded") and not str(reg[k].get("status", "")).lower().startswith("superseded"):
                    reg[keep]["status"] = law["status"] = reg[k].get("status", "In force")
                save_json(LAWS / f"{keep}.json", law)
                del reg[k]
                merged[k] = keep
                (LAWS / f"{k}.json").unlink(missing_ok=True)
                gone += 1
    for k, v in reg.items():
        clean = re.sub(r"\s*[→»]+\s*$", "", v.get("title", "")).strip()
        if clean != v.get("title"):
            v["title"] = clean
            law = load_json(LAWS / f"{k}.json")
            if law:
                law["title"] = clean
                save_json(LAWS / f"{k}.json", law)
    if gone:
        save_json(DATA / "merged_ids.json", merged)
    print(f"dedupe: {gone} duplicate records merged")


def repeals(reg):
    rules = load_json(LAWS.parent / "known_repeals.json", {})
    n = 0
    for k, v in reg.items():
        for pat, note in rules.items():
            if re.search(pat, k) and v.get("status") != note:
                v["status"] = note
                law = load_json(LAWS / f"{k}.json")
                if law:
                    law["status"] = note
                    save_json(LAWS / f"{k}.json", law)
                n += 1
    print(f"repeal notes applied: {n}")


def main():
    reg = registry()
    dedupe(reg)
    repeals(reg)
    better = 0
    for f in sorted(LAWS.glob("*.json")):
        law = load_json(f)
        old = law.get("sections") or []
        raw = RAW / f"{f.stem}.txt"
        text = raw.read_text(errors="ignore") if raw.exists() else rebuild(old)
        if not text.strip():
            continue
        new = parse_sections(text)
        if quality(new) > quality(old) * 1.1 + 1 or (raw.exists() and quality(new) >= quality(old) and new != old):
            law["sections"] = new
            law["parser"] = 2
            save_json(f, law)
            if f.stem in reg:
                reg[f.stem]["sections"] = len(new)
            better += 1
    save_registry(reg)
    print(f"reparse: {better} laws re-split with more sections")


if __name__ == "__main__":
    main()
