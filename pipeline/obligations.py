"""Compliance burden: what each law requires of companies, employers, banks, operators, professionals and
individuals. Sections that impose duties are read by the fast model, which lists each obligation, who bears it,
how often it recurs, the penalty and the regulator. Each item must quote the provision's own words or it is
dropped. Stored in data/obligations/<law>.json."""
import os, re
from common import DATA, LAWS, load_json, save_json, registry, sha
from review import FAST
import batchjob

OUT = DATA / "obligations"
OUT.mkdir(exist_ok=True)
CHUNK = 9000
DUTY = re.compile(r"\bshall\b|\bmust\b|\bis required to\b|\bno person shall\b", re.I)
BEARERS = ["any_person", "companies", "banks_financial", "fintech_payments", "capital_market", "insurers", "employers",
           "data_controllers", "telecoms", "broadcasters_media", "oil_gas_mining", "power_utilities", "importers_exporters",
           "manufacturers", "transport_aviation", "health_providers", "schools_universities", "professionals", "ngos_charities",
           "landlords_property", "public_bodies", "foreign_entities"]

SYSTEM = """You map compliance obligations in Nigerian laws. For the sections given, list every duty the law imposes on
private persons or organisations (and public bodies only where they are regulated, not where they are the regulator).
Include: licences and registration, returns and reports, record keeping, payments (fees, levies, taxes, contributions),
disclosure and notification, appointing officers, standards of conduct, prohibitions on conduct, audits and inspections
to submit to. Ignore duties of the Minister, the regulator's own staff or boards running themselves.
duty_bearer must be one of: """ + ", ".join(BEARERS) + """.
Reply with JSON only:
{"obligations":[{"section":"<number as given>","quote":"exact words from the section, 5-25 words","duty_bearer":"...",
"bearer_text":"who, as the law puts it","type":"licence|registration|reporting|record_keeping|payment|disclosure|notification|appointment|conduct|prohibition|audit_inspection|other",
"what":"plain sentence: what must be done","frequency":"one_off|annual|semi_annual|quarterly|monthly|per_event|ongoing",
"deadline":"when, if stated, else empty","penalty":"plain sentence, or empty if none in these sections",
"max_fine_naira":number or null,"max_prison_years":number or null,"regulator":"body that enforces it, or empty"}]}
Return {"obligations":[]} if the sections impose none."""


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def build(st, limit):
    reg = registry()
    done = set(st.get("done", []))
    work, total = [], 0
    from deep import rank
    for lid in rank(reg):
        law = load_json(LAWS / f"{lid}.json") or {}
        secs = [s for s in law.get("sections", []) if DUTY.search(s.get("text", "")) and len(s["text"]) > 60]
        cur, size = [], 0
        for s in secs + [None]:
            t = f"Section {s['num']}. {s.get('heading','')}\n{s['text'][:CHUNK]}" if s else ""
            if cur and (s is None or size + len(t) > CHUNK):
                key = sha(lid + "".join(x[1] for x in cur))[:16]
                if key not in done:
                    total += 1
                    if len(work) < limit:
                        work.append((f"ob-{key}", {"model": FAST, "max_tokens": 3000, "system": SYSTEM,
                                     "messages": [{"role": "user", "content": f"Law: {law['title']} (c.{law.get('year') or 'unknown'})\n\n" + "\n\n".join(x[1] for x in cur)}]},
                                     {"key": key, "lid": lid, "nums": [x[0] for x in cur]}))
                cur, size = [], 0
            if s:
                cur.append((s["num"], t)); size += len(t)
    st["remaining"] = max(0, total - len(work))
    return work


def apply(meta, j):
    lid = meta.get("lid")
    if not lid:
        return False
    law = load_json(LAWS / f"{lid}.json") or {}
    secs = {s["num"]: s for s in law.get("sections", [])}
    store = load_json(OUT / f"{lid}.json", {"items": []})
    keep = [x for x in store["items"] if x.get("section") not in meta["nums"]]
    for o in j.get("obligations") or []:
        n = str(o.get("section", "")).replace("Section", "").strip()
        s = secs.get(n)
        if not s or n not in meta["nums"] or len(o.get("quote", "")) < 12 or norm(o["quote"]) not in norm(s["text"]):
            continue
        if o.get("duty_bearer") not in BEARERS:
            o["duty_bearer"] = "any_person"
        o["section"] = n
        o["id"] = sha(lid + n + norm(o.get("what", "")))[:10]
        keep.append({k: o.get(k) for k in ("id", "section", "quote", "duty_bearer", "bearer_text", "type", "what", "frequency",
                                            "deadline", "penalty", "max_fine_naira", "max_prison_years", "regulator")})
    store["items"] = keep
    save_json(OUT / f"{lid}.json", store)
    return True


if __name__ == "__main__":
    batchjob.run("obligations", build, apply, int(os.environ.get("OBLIGATION_LIMIT", "6000")))
