"""Deep read: a model reads whole sections of the laws that matter most and reports defects the
pattern checks cannot see (over-broad offences, privacy intrusions, disproportionate penalties,
conflicts with the Constitution, contradictions). Every finding must quote the text; quotes that
are not in the section are thrown away. Findings then go to Reader 2 like any other."""
import json, os, re, time
from common import DATA, LAWS, load_json, save_json, registry, sha
import review
from review import R1, submit, collect, fit_budget, parse_json

STATE = DATA / "deep_state.json"
LIMIT = int(os.environ.get("DEEP_LIMIT", "500"))   # requests per run
CHUNK = 7000                                       # characters of statute per request

# Laws read first, in this order (matched against id and title).
PRIORITY = [r"cyber", r"criminal-justice", r"police", r"criminal-code", r"penal-code", r"evidence-act", r"terror",
            r"public-order", r"official-secret", r"economic-and-financial-crimes", r"money-laundering", r"proceeds-of-crime",
            r"data-protection", r"freedom-of-information", r"electoral", r"land-use", r"companies-and-allied",
            r"nigeria-tax|tax-administration|revenue-service|personal-income-tax|companies-income-tax|value-added",
            r"firearms", r"national-security-agenc", r"same-sex", r"violence-against-persons", r"trafficking",
            r"correctional", r"immigration", r"communications", r"broadcasting", r"press-council", r"sedition|seditious",
            r"defamation", r"labour|trade-union|trade-disputes", r"national-health|mental-health", r"constitution",
            r"customs", r"banks-and-other|central-bank", r"investments-and-securities", r"petroleum-industry",
            r"anti-torture", r"child", r"armed-forces", r"emergency|quarantine", r"explosives", r"miscellaneous-offences",
            r"corrupt", r"code-of-conduct"]

SYSTEM = """You are a senior Nigerian constitutional and criminal-law scholar auditing a statute for real defects.
You get a run of consecutive sections of one law. Read them in full and report the specific problems a careful
reviewer would raise today: offences drawn so widely they catch ordinary or protected conduct (speech, assembly,
journalism, religion, privacy); vague or undefined key terms in coercive provisions; powers of arrest, search,
interception, data retention or seizure without judicial warrant, notice, time limits or remedy; penalties out of
proportion to the conduct or out of date in today's money; reverse burdens; immunity or ouster clauses that block
redress; conflicts with Chapter IV of the 1999 Constitution (as altered) or with other provisions of the same law;
broken or circular cross-references; institutions or offices that no longer exist; deadlines long spent.
Also look hard for: treatment of women and men differently (marital status, pregnancy, husband's consent, bars on
women's work or service, unequal penalties); discrimination by religion, ethnicity, state of origin, indigeneship or
disability (s.42 of the Constitution); two bodies given the same power or a power given to a body that another law
gives elsewhere; matters outside the National Assembly's competence under the Exclusive and Concurrent Lists (or a
state law on an Exclusive List matter); open-ended delegation of law-making to a Minister or agency (including power
to amend the Act itself); retrospective offences or charges (s.36(8)); clashes with treaties Nigeria has ratified
(African Charter, CEDAW, CRC, ICCPR, ECOWAS protocols).
If the text is a regulator's circular, regulation or guideline, also flag requirements that go beyond what the
enabling Act authorises (ultra vires), sanctions the Act does not provide for, and rules too vague to comply with.
Judge like a fair-minded lawyer comparing Nigeria with the UK, Ghana, Kenya, South Africa and India: do NOT report a
mainstream policy choice as a defect (death penalty as such, good-faith immunity, arrest on reasonable suspicion,
pre-action notice to public bodies, proof of lawful excuse for possession). Where courts or the ECOWAS Court have ruled
on a provision and you are sure of it, say so in one sentence; never invent cases.
Report nothing rather than something weak. Each finding must rest on words in the text given.
Reply with JSON only:
{"findings":[{"section":"<section number as given>","category":"overbroad_offence|vague_offence|privacy_intrusion|
warrantless_power|disproportionate_penalty|eroded_penalty|reverse_burden|immunity|ouster|rights_conflict|contradiction|
broken_xref|obsolete_body|spent_deadline|drafting_error|gender_bias|discrimination|clashing_authorities|competence_conflict|
excessive_delegation|retroactivity|international_obligation|ultra_vires|other","quote":"exact words copied from the section, 6-30 words",
"headline":"<=14 words, plain English","what_is_wrong":"2-4 sentences","why_it_matters":"2-3 sentences, incl. who could
misuse it","suggested_fix":"concrete amendment or action","constitutional_tension":"section(s) of the 1999 Constitution or
empty","scores":{"consequence":0-10,"abuse_risk":0-10,"vagueness":0-10,"obsolescence":0-10},"confidence":0-10}]}"""

LABELS = {"overbroad_offence": "Offence drawn too widely", "privacy_intrusion": "Intrusion on privacy without safeguards",
          "disproportionate_penalty": "Penalty out of proportion", "rights_conflict": "In tension with constitutional rights",
          "contradiction": "Contradicts another provision", "obsolete_body": "Refers to a body that no longer exists",
          "drafting_error": "Drafting error", "other": "Other defect"}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def rank(reg, priority_only=False):
    def pri(k):
        t = f"{k} {reg[k].get('title','')}".lower()
        for i, p in enumerate(PRIORITY):
            if re.search(p, t):
                return i
        return len(PRIORITY)
    from common import workable
    ids = [k for k, v in reg.items() if v.get("status") != "Amending Act" and v.get("sections", 0) >= 2 and workable(k)
           and not re.search(r"repeal|supersed|amendment", f"{v.get('status','')} {k}", re.I)]
    # read only the latest version where we hold several of the same Act
    def base(k):
        t = re.sub(r"\b(official|gazette|updated|cap|act|no|of)\b|\b[a-z]?\d+[a-z]?\b", " ", reg[k].get("title", k).lower())
        return re.sub(r"[^a-z]+", "", t)
    latest = {}
    for k in ids:
        b = base(k)
        y = reg[k].get("year") or 0
        if b not in latest or (y, -len(k)) > ((reg[latest[b]].get("year") or 0), -len(latest[b])):
            latest[b] = k
    ids = list(latest.values())
    if priority_only:
        ids = [k for k in ids if pri(k) < len(PRIORITY)]
    return sorted(ids, key=lambda k: (pri(k), -(reg[k].get("year") or 0)))


def chunks(law):
    cur, size = [], 0
    for s in law.get("sections", []):
        t = f"Section {s['num']}. {s.get('heading','')}\n{s.get('text','')}".strip()
        if len(s.get("text", "")) < 60:
            continue
        t = t[:CHUNK]
        if size + len(t) > CHUNK and cur:
            yield cur; cur, size = [], 0
        cur.append((s["num"], t)); size += len(t)
    if cur:
        yield cur


def requests(reg, state, limit=None, priority_only=False):
    limit = limit or LIMIT
    out = []
    for lid in rank(reg, priority_only):
        law = load_json(LAWS / f"{lid}.json")
        if not law:
            continue
        for part in chunks(law):
            key = sha(lid + "".join(t for _, t in part))[:16]
            if key in state["done"]:
                continue
            user = (f"Law: {law['title']} ({law.get('jurisdiction','Federal')}, c.{law.get('year') or 'unknown'}). "
                    f"Status in our records: {law.get('status','')}.\n\n" + "\n\n".join(t for _, t in part))
            out.append({"custom_id": f"d-{key}-{lid}"[:64], "params": {"model": R1, "max_tokens": 2500, "system": SYSTEM,
                        "messages": [{"role": "user", "content": user}]}, "_meta": (key, lid)})
            if len(out) >= limit:
                return out
    return out


def add_results(findings, res, meta):
    have = {f["id"] for f in findings}
    added = 0
    for cid, text in res.items():
        key, lid = meta.get(cid, (None, None))
        j = parse_json(text)
        if not lid or not j:
            continue
        law = load_json(LAWS / f"{lid}.json") or {}
        secs = {s["num"]: s for s in law.get("sections", [])}
        for x in j.get("findings", [])[:12]:
            s = secs.get(str(x.get("section", "")).replace("Section", "").strip())
            q = x.get("quote", "")
            if not s or len(q) < 15 or norm(q) not in norm(s.get("heading", "") + " " + s.get("text", "")):
                continue  # not anchored in the text: drop
            if float(x.get("confidence", 0)) < 6:
                continue
            cat = x.get("category", "other")
            fid = sha(f"deep{lid}{s['num']}{cat}{norm(q)[:60]}")[:12]
            if fid in have:
                continue
            sc = x.get("scores") or {}
            c, a, v, o = (float(sc.get(k, 0)) for k in ("consequence", "abuse_risk", "vagueness", "obsolescence"))
            findings.append({"id": fid, "law_id": lid, "law_title": law.get("title"), "section": s["num"],
                "section_heading": s.get("heading", ""), "category": cat,
                "label": x.get("headline") or LABELS.get(cat, cat), "detail": x.get("what_is_wrong", ""), "quote": q,
                "offence": None, "method": "deep_read", "kind": "issue", "status": "r1_confirmed",
                "escalated": a >= 7, "checks": {"pattern": False, "second_reader": False},
                "scores": {"consequence": c, "abuse_risk": a, "vagueness": v, "obsolescence": o,
                           "urgency": round(0.35 * c + 0.35 * a + 0.15 * v + 0.15 * o, 1)},
                "review": {"verdict": "confirmed", **{k: x.get(k, "") for k in ("headline", "what_is_wrong", "why_it_matters",
                           "suggested_fix", "constitutional_tension", "confidence")}, "category": cat}})
            have.add(fid); added += 1
    return added


def main():
    if not review.KEY:
        print("deep read: no API key"); return
    reg = registry()
    state = load_json(STATE, {"done": [], "pending": {}})
    findings = load_json(DATA / "findings.json", [])
    added = 0
    for bid, meta in list(state["pending"].items()):
        res = collect(bid)
        if res is None:
            continue
        added += add_results(findings, res, {k: tuple(v) for k, v in meta.items()})
        state["done"] += [v[0] for v in meta.values()]
        del state["pending"][bid]
    reqs = requests(reg, state) if not state["pending"] else []
    meta = {r["custom_id"]: r.pop("_meta") for r in reqs}
    reqs = fit_budget(reqs)
    if reqs:
        bid = submit(reqs)
        m = {r["custom_id"]: meta[r["custom_id"]] for r in reqs}
        print(f"deep read: submitted {len(reqs)} requests ({len({v[1] for v in m.values()})} laws)")
        res = collect(bid)
        if res is None:
            state["pending"][bid] = m
        else:
            added += add_results(findings, res, m)
            state["done"] += [v[0] for v in m.values()]
    left = requests(reg, state, limit=10**6) if not state["pending"] else [1]
    # keep chaining runs only while this month's budget allows another batch
    state["all_remaining"] = len(left)
    state["priority_remaining"] = len(left) if review.spent() < review.CAP_OVERRIDE.get(review.month(), review.MONTHLY_CAP) - 2 else 0
    save_json(DATA / "findings.json", findings)
    save_json(STATE, state)
    print(f"deep read: {len(left)} passages still to read across all laws;", end=" ")
    print(f"deep read: {added} findings added; {len(state['done'])} passages read so far")


if __name__ == "__main__":
    main()
