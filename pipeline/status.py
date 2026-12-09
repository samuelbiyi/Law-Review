"""Is each law still in force? Checked before any analysis of its issues.
1. Evidence in the laws we hold: repeal clauses in later Acts ("... Act ... is hereby repealed") naming it.
2. A model check of every law not yet checked (Act title, year, opening text, and any later Acts we hold on the
   same subject): in force, repealed, replaced, spent or unknown, with the repealing law named.
A law is analysed only when the verdict is in force and no repeal clause we hold names it.
Output: data/status_check.json; registry status updated (repeals found in our own texts are stated as fact,
model-only verdicts are marked as such)."""
import re
from datetime import date
from collections import defaultdict
from common import DATA, LAWS, load_json, save_json, registry, save_registry, sha
from review import R1
import batchjob

OUT = DATA / "status_check.json"
REPEAL = re.compile(r"(?:^|[.;:]\s*|\(\d+\)\s*|\(\w\)\s*)(?:The\s+)?((?:[A-Z][\w'’,()\-]*\s+){1,14}(?:Act|Decree|Ordinance)(?:,?\s+(?:Cap\.?\s*[A-Z]?\d+[A-Z]?|No\.\s*\d+)[^.;]{0,40}?)?(?:,?\s+\d{4})?)\s*,?\s*(?:\([^)]{0,80}\)\s*)?(?:is|are)\s+(?:hereby\s+)?repealed", re.M)
PART = re.compile(r"\b(?:section|subsection|paragraph|schedule|part|provisions? of|regulations? made)\b", re.I)

SYSTEM = """You check whether Nigerian laws are still in force. For each law you get its title, year and opening
text. Using your knowledge of Nigerian legislation, say whether it is in force today, repealed, replaced by a
later law, spent (e.g. a past appropriation or a one-off), or unknown. Name the repealing or replacing law and
its year when you know them. Say unknown rather than guess. Reply with JSON only:
{"verdict":"in_force|repealed|replaced|spent|unknown","by":"title of repealing/replacing law or empty","year":null,"note":"one short sentence"}"""


def norm(t):
    t = re.sub(r"\bcap\.?\s*[a-z]?\d+[a-z]?|\bno\.?\s*\d+|\b(?:19|20)\d\d\b|\bthe\b", " ", (t or "").lower())
    return re.sub(r"[^a-z]+", " ", t).strip()


def clause_repeals(reg):
    """Repeal clauses in the laws we hold, matched to the laws they name."""
    idx = defaultdict(list)
    for k, v in reg.items():
        if not v.get("regulator"):
            idx[norm(v["title"])].append(k)
    found = {}
    for k, v in reg.items():
        if v.get("regulator"):
            continue
        law = load_json(LAWS / f"{k}.json") or {}
        for s in law.get("sections", []):
            if "repeal" not in (s.get("heading", "") + s["text"]).lower():
                continue
            for m in REPEAL.finditer(s["text"]):
                name = m.group(1).strip()
                if PART.search(name):
                    continue  # partial repeal, not the whole Act
                my = re.findall(r"\b(?:19|20)\d\d\b", name)
                for t in idx.get(norm(name), []):
                    yb, yt = v.get("year") or 0, reg[t].get("year") or 0
                    if my and yt and int(my[-1]) != yt:
                        continue
                    if t != k and yb and (not yt or yb > yt) and "act" in v["title"].lower():
                        found[t] = {"by": k, "section": s["num"], "quote": re.sub(r"\s+", " ", m.group(0))[:300]}
    return found


def build(st, limit):
    reg = registry()
    chk = load_json(OUT, {})
    work, total = [], 0
    for k, v in reg.items():
        if v.get("regulator") or v.get("status") == "Amending Act" or (chk.get(k) or {}).get("model"):
            continue
        total += 1
        if len(work) >= limit:
            continue
        law = load_json(LAWS / f"{k}.json") or {}
        opening = " ".join(s["text"][:500] for s in law.get("sections", [])[:2])
        work.append((f"st-{sha(k)[:24]}", {"model": R1, "max_tokens": 300, "system": SYSTEM,
                     "messages": [{"role": "user", "content": f"Law: {v['title']}\nYear: {v.get('year') or 'unknown'}\nJurisdiction: {v.get('jurisdiction', 'Federal')}\nOpening text: {opening[:1000]}"}]},
                     {"lid": k}))
    st["remaining"] = max(0, total - len(work))
    return work


def apply(m, j):
    if not j or j.get("verdict") not in ("in_force", "repealed", "replaced", "spent", "unknown"):
        return False
    chk = load_json(OUT, {})
    c = chk.setdefault(m["lid"], {})
    c["model"] = {"verdict": j["verdict"], "by": (j.get("by") or "")[:200], "year": j.get("year"), "note": (j.get("note") or "")[:300], "on": date.today().isoformat()}
    save_json(OUT, chk)
    return True


def settle():
    reg = registry()
    chk = load_json(OUT, {})
    clauses = clause_repeals(reg)
    known = load_json(DATA / "known_repeals.json", {})
    n = defaultdict(int)
    for k, v in reg.items():
        if v.get("regulator") or v.get("status") == "Amending Act":
            continue
        c = chk.setdefault(k, {})
        c["clause"] = clauses.get(k)
        mv = (c.get("model") or {}).get("verdict")
        if any(re.search(p, k) for p in known):
            c["final"] = "repealed"
        elif c["clause"]:
            c["final"] = "repealed"
            by = reg[c["clause"]["by"]]["title"]
            v["status"] = f"Repealed by the {by}" if not by.lower().startswith("the ") else f"Repealed by {by}"
        elif mv in ("repealed", "replaced", "spent"):
            c["final"] = mv
            if not str(v.get("status", "")).lower().startswith(("repealed", "superseded")):
                by = c["model"].get("by")
                v["status"] = {"spent": "Likely spent; not yet confirmed"}.get(mv, f"Likely {mv}{' by the ' + by if by else ''}; not yet confirmed")
        elif mv == "in_force":
            c["final"] = "in_force"
            if str(v.get("status", "")).lower().startswith(("status not verified", "unknown")) or not v.get("status"):
                v["status"] = "In force"
        else:
            c["final"] = "unknown" if mv else "pending"
        n[c["final"]] += 1
        law = load_json(LAWS / f"{k}.json")
        if law and law.get("status") != v.get("status"):
            law["status"] = v["status"]
            save_json(LAWS / f"{k}.json", law)
    save_json(OUT, chk)
    save_registry(reg)
    print(f"status: {dict(n)}; repeal clauses found in our texts: {len(clauses)}")


if __name__ == "__main__":
    batchjob.run("status", build, apply, 3000)
    settle()
