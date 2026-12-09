"""Split a statute's text into sections. Tolerant of the messy formats in the sources."""
import re

HEAD = re.compile(r"^[^\w(]{0,6}\s*(\d{1,4})([A-Z]{0,2})\s*[.\-—]\s*(.*)$")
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


def normalise(text):
    """Clean PDF-extraction noise: tabs, non-breaking and soft hyphens, one-word-per-line layouts."""
    text = text.replace("\r", "").replace("\t", " ").replace("\xa0", " ").replace("\u00ad", "").replace("\u2010", "-")
    raw = text.split("\n")
    lines = []
    for l in raw:
        lead = len(l) - len(l.lstrip(" "))
        body = l.strip()
        if lead >= 45 and len(body) < 45:
            continue  # marginal note printed in the right-hand column
        # long line ending in a marginal note after a wide gap: drop the note
        m = re.match(r"^(.{30,}?\S)\s{5,}(\S.{0,34})$", body)
        if m and not re.search(r"\d\s*$", m.group(2)):
            body = m.group(1)
        lines.append(re.sub(r" {2,}", " ", body))
    words = sum(len(l.split()) for l in lines)
    nonblank = [l for l in lines if l]
    if nonblank and words / len(nonblank) < 2.5:
        # one or two words per line: rebuild paragraphs, keeping headings on their own line
        out, buf = [], []
        for l in lines:
            if not l:
                continue
            if re.match(r"^\(\s*[a-z0-9ivx]{0,4}\s*\)$", l):
                if buf:
                    out.append(" ".join(buf))
                buf = [l]
            elif HEAD.match(l) or SCHED.match(l):
                if buf:
                    out.append(" ".join(buf)); buf = []
                out.append(l)
            else:
                buf.append(l)
        if buf:
            out.append(" ".join(buf))
        lines = out
    return "\n".join(lines)


def garbled(text):
    """True when PDF text lost letters (e.g. every 'a' dropped: 'th t', ' nd ')."""
    w = text.split()
    if len(w) < 200:
        return False
    bad = len(re.findall(r"\b(nd|th t|sh ll|m y|th n|wh t|ny|s|n)\b", " ".join(w)))
    good = len(re.findall(r"\b(and|that|shall|may|than|what|any|as|an)\b", " ".join(w)))
    return bad > good * 0.5


def _is_sched(line):
    sm = SCHED.match(line)
    return bool(sm and len(line) < 80 and (line.strip(" #").isupper() or sm.group(2)))


def _chain(lines):
    """Pick the most plausible run of section headings: numbers rising in small steps, each
    followed by real text. Beats the arrangement of sections, cross-references and OCR noise."""
    cands = []
    for i, l in enumerate(lines):
        m = HEAD.match(l)
        if m and int(m.group(1)) <= 1500:
            cands.append((i, int(m.group(1)), m.group(2) or ""))
    if not cands:
        return []
    k = len(cands)
    w = []
    for a in range(k):
        nxt = cands[a + 1][0] if a + 1 < k else min(len(lines), cands[a][0] + 40)
        chars = sum(len(x) for x in lines[cands[a][0]:nxt])
        w.append(1 + min(chars, 400) / 400)
    best = w[:]
    back = [-1] * k
    for b in range(k):
        _, nb, sb = cands[b]
        for a in range(max(0, b - 400), b):
            _, na, sa = cands[a]
            if (na < nb <= na + 15 and (not sb or nb == na + 1 or True)) or (na == nb and sb > sa):
                v = best[a] + w[b]
                if v > best[b]:
                    best[b], back[b] = v, a
    b = max(range(k), key=lambda x: best[x])
    out = []
    while b != -1:
        out.append(cands[b])
        b = back[b]
    return out[::-1]


def _arrangement_end(lines):
    """End of a printed arrangement of sections: a dense block of numbered one-liners near the top."""
    idx = [i for i, l in enumerate(lines) if HEAD.match(l) or re.match(r"^\W{0,4}\d{1,3}[A-Z]?\s{1,}[A-Z][^.]{2,110}\.?$", l)]
    best_end, run_start, prev = 0, None, None
    for i in idx:
        if prev is not None and i - prev <= 4:
            if run_start is None:
                run_start = prev
            if i - run_start >= 0 and run_start < len(lines) * 0.4:
                count = sum(1 for x in idx if run_start <= x <= i)
                if count >= 8:
                    best_end = i + 1
        else:
            run_start = None
        prev = i
    rest = sum(len(x) for x in lines[best_end:])
    return best_end if best_end and rest > 2000 else 0


def _heading_text(rest):
    rest = rest.strip()
    heading = rest if len(rest) < 160 and not rest.startswith("(") else ""
    return heading, ("" if heading else rest)


SUB1 = re.compile(r"^\W{0,3}\(\s*1\s*\)\s")
SUBN = re.compile(r"^\W{0,3}\(\s*([2-9]|1\d)\s*\)\s")


def _split_unnumbered(n, suf, heading, body, nxt):
    """Where a printed section number was lost, a fresh '(1)' after '(2)' or more marks a new section."""
    parts, cur, seen_hi, num = [], [], False, n
    seen1 = False
    for l in body.split("\n"):
        if SUB1.match(l):
            if (seen_hi or (not seen1 and sum(len(x) for x in cur) > 150)) and num + 1 < nxt and not suf:
                parts.append((num, cur)); cur, seen_hi = [], False
                num += 1
            seen1 = True
        if SUBN.match(l):
            seen_hi = True
        cur.append(l)
    parts.append((num, cur))
    out = []
    for i, (k, ls) in enumerate(parts):
        out.append({"num": f"{k}{suf if i == 0 else ''}", "heading": heading if i == 0 else "",
                    "text": "\n".join(ls), **({} if i == 0 else {"inferred_number": True})})
    return out


def parse_sections(text):
    lines = normalise(text).split("\n")
    off = _arrangement_end(lines)
    chain = [(i + off, n, s_) for i, n, s_ in _chain(lines[off:])] if off else _chain(lines)
    if chain:
        span = sum(len(x) for x in lines[chain[0][0]:chain[-1][0] + 1])
        rest = sum(len(x) for x in lines[chain[-1][0] + 1:])
        if span / len(chain) < 100 and rest > span * 3:
            # that run was the arrangement of sections; the body follows it
            off = chain[-1][0] + 1
            body = _chain(lines[off:])
            if len(body) >= 3:
                chain = [(i + off, n, s_) for i, n, s_ in body]
    sections = []
    if chain:
        last_line = chain[-1][0]
        sched_at = next((i for i in range(last_line + 1, len(lines)) if _is_sched(lines[i])), len(lines))
        if chain[0][1] > 1:
            pre = lines[:chain[0][0]]
            first = next((i for i, l in enumerate(pre) if SUB1.match(l)), None)
            if first is not None and first > len(pre) - 400:
                sections.extend(_split_unnumbered(1, "", "", "\n".join(pre[first:]), chain[0][1]))
        for idx, (li, n, suf) in enumerate(chain):
            end = chain[idx + 1][0] if idx + 1 < len(chain) else sched_at
            heading, first = _heading_text(HEAD.match(lines[li]).group(3))
            body = "\n".join(([first] if first else []) + lines[li + 1:end])
            nxt = chain[idx + 1][1] if idx + 1 < len(chain) else n + 50
            sections.extend(_split_unnumbered(n, suf, heading, body, nxt))
    else:
        sched_at = next((i for i in range(len(lines)) if _is_sched(lines[i])), len(lines))
        if sched_at > 0:
            sections.append({"num": "1", "heading": "", "text": "\n".join(lines[body_start(lines):sched_at])})
    # schedules: one section each
    k = 0
    i = sched_at
    while i < len(lines):
        j = next((x for x in range(i + 1, len(lines)) if _is_sched(lines[x])), len(lines))
        k += 1
        sections.append({"num": f"Sch.{k}", "heading": lines[i].strip("# ").strip(), "text": "\n".join(lines[i + 1:j])})
        i = j
    seen = set()
    out = []
    for s in sections:
        s["text"] = re.sub(r"\n{3,}", "\n\n", s["text"]).strip()
        if not s["heading"]:
            first = s["text"].split("\n", 1)[0]
            s["heading"] = first[:90] + ("…" if len(first) > 90 else "")
        if s["num"] in seen:
            s["num"] += "-" + str(len(out))
        seen.add(s["num"])
        if s["text"] or s["heading"]:
            out.append(s)
    return out


def quality(sections):
    """Main-body sections that carry real text."""
    return sum(1 for s in sections if not str(s.get("num", "")).startswith("Sch") and len(s.get("text", "")) > 40)
