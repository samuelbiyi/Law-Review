"""Split a statute's text into sections. Tolerant of the messy formats in the sources."""
import re

HEAD = re.compile(r"^\s*(\d{1,4})([A-Z]{0,2})\s*[.\-—]\s*(.*)$")
SCHED = re.compile(r"^\s*#*\s*(the\s+)?(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)?\s*schedule\b", re.I)
BODY_START = re.compile(r"^\s*(an act\b|an act to\b|\[.*commencement|\[\s*\d{1,2}(st|nd|rd|th)?\s+\w+,?\s+\d{4})", re.I)
COMMENCE = re.compile(r"\[\s*([^\]]{4,60}?\d{4})\s*\]\s*(\[\s*commencement)?", re.I)
YEAR = re.compile(r"(1[89]\d\d|20[0-4]\d)")


def body_start(lines):
    for i, l in enumerate(lines[:400]):
        if BODY_START.search(l):
            return i
    # fall back: skip an arrangement-of-sections block if present
    for i, l in enumerate(lines[:50]):
        if "ARRANGEMENT OF SECTIONS" in l.upper():
            # body begins at second occurrence of "1." heading
            seen = 0
            for j in range(i, len(lines)):
                if re.match(r"^\s*1\s*\.", lines[j]):
                    seen += 1
                    if seen == 2:
                        return j
    return 0


def commencement_year(text):
    m = COMMENCE.search(text[:20000])
    if m:
        y = YEAR.search(m.group(1))
        if y:
            return int(y.group(1))
    return None


def parse_sections(text):
    lines = text.replace("\r", "").split("\n")
    start = body_start(lines)
    sections, cur, prev, prefix = [], None, 0, ""
    for idx in range(start, len(lines)):
        line = lines[idx]
        if SCHED.match(line) and len(line) < 80:
            prefix = "Sch." if not prefix else prefix
            # a new schedule restarts numbering
            prev = 0
            if cur:
                sections.append(cur)
            cur = {"num": f"{prefix}0", "heading": line.strip("# ").strip(), "text": ""}
            continue
        m = HEAD.match(line)
        if m:
            n = int(m.group(1))
            ok = (prev < n <= prev + 12) or (n == prev and m.group(2))
            if ok:
                if cur:
                    sections.append(cur)
                rest = m.group(3).strip()
                heading = rest if len(rest) < 160 and not rest.startswith("(") else ""
                cur = {"num": f"{prefix}{n}{m.group(2)}", "heading": heading,
                       "text": "" if heading else rest}
                prev = n
                continue
        if cur is not None:
            cur["text"] += ("\n" if cur["text"] else "") + line
    if cur:
        sections.append(cur)
    for s in sections:
        s["text"] = re.sub(r"\n{3,}", "\n\n", s["text"]).strip()
        if not s["heading"]:
            first = s["text"].split("\n", 1)[0]
            s["heading"] = first[:90] + ("…" if len(first) > 90 else "")
    return [s for s in sections if s["text"] or s["heading"]]
