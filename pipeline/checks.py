"""Mechanical checks over every section of every law. Produces candidate findings that the
model review (review.py) then confirms, rejects or rewrites. Nothing here is published as
confirmed without that second reading."""
import json, re
from datetime import date
from common import DATA, LAWS, registry, save_json, load_json, sha

TODAY = date.today()
CPI = load_json(DATA / "cpi.json", {})  # {"1990": 0.9, ...} from fetch_cpi.py
CPI_NOW = max(CPI.items(), key=lambda kv: int(kv[0])) if CPI else None

OFFENCE = re.compile(r"guilty of an? (offence|felony|misdemeanou?r|simple offence)|commits an offence|liable (on|upon) conviction|liable to imprisonment", re.I)
CATS = {
    # key: (label, consequence, abuse, vagueness, obsolescence)
    "military_era": ("Refers to military-era institutions", 5, 2, 1, 9),
    "colonial_era": ("Refers to colonial-era institutions or territory", 5, 2, 1, 9),
    "old_instrument": ("Cites Decrees or Ordinances by their old form", 3, 1, 1, 6),
    "obsolete_currency": ("Penalty or sum stated in pounds, shillings or pence", 6, 2, 2, 10),
    "eroded_penalty": ("Fine too low to deter today", 6, 3, 1, 8),
    "fine_excessive": ("Fine that may be disproportionate", 6, 6, 2, 1),
    "broken_xref": ("Cross-reference to a section that does not exist", 6, 2, 3, 4),
    "unresolved_law": ("Refers to laws we do not yet hold", 4, 1, 2, 5),
    "vague_offence": ("Offence built on an undefined, subjective standard", 8, 9, 9, 5),
    "unfettered_discretion": ("Open-ended discretion over rights, property or penalties", 6, 7, 7, 3),
    "ouster": ("Ousts the jurisdiction of the courts", 8, 8, 3, 4),
    "warrantless_power": ("Non-police officials may arrest, search or seize without a warrant", 8, 8, 4, 3),
    "reverse_burden": ("Shifts the burden of proof to the accused", 7, 6, 3, 2),
    "immunity": ("Shields officials from suit without a good-faith condition", 7, 7, 3, 3),
    # categories raised by the deep read (pipeline/deep.py)
    "overbroad_offence": ("Offence drawn too widely", 8, 8, 7, 2),
    "privacy_intrusion": ("Intrusion on privacy without safeguards", 8, 8, 5, 2),
    "disproportionate_penalty": ("Penalty out of proportion to the conduct", 7, 6, 3, 3),
    "rights_conflict": ("In tension with constitutional rights", 8, 7, 4, 3),
    "contradiction": ("Contradicts another provision", 6, 4, 6, 3),
    "obsolete_body": ("Refers to a body that no longer exists", 4, 2, 3, 8),
    "drafting_error": ("Drafting error", 4, 2, 5, 3),
    "other": ("Other defect found on a full reading", 5, 4, 4, 3),
    "gender_bias": ("Treats women and men differently", 7, 6, 2, 7),
    "discrimination": ("Discriminates by religion, ethnicity, origin or disability", 8, 7, 3, 5),
    "clashing_authorities": ("Two bodies claim the same power", 7, 5, 5, 4),
    "inter_law_conflict": ("Conflicts with another law", 7, 5, 6, 4),
    "competence_conflict": ("Outside the legislature's constitutional competence", 7, 5, 4, 4),
    "excessive_delegation": ("Hands law-making power to the executive without limits", 6, 6, 5, 3),
    "retroactivity": ("Takes effect retrospectively", 6, 5, 3, 3),
    "international_obligation": ("At odds with Nigeria's treaty obligations", 6, 5, 3, 5),
    "ultra_vires": ("Regulator's rule goes beyond the powers in its Act", 7, 6, 4, 3),
    "corporal_punishment": ("Provides for whipping, flogging or caning", 8, 7, 1, 9),
    "hard_labour": ("Provides for imprisonment with hard labour", 4, 3, 1, 8),
    "death_penalty": ("Carries the death penalty", 0, 0, 0, 0),
    "goodfaith_immunity": ("Good-faith immunity for officials", 0, 0, 0, 0),
    "flagrante_arrest": ("Arrest without warrant of a person caught in the act", 0, 0, 0, 0),
    "suspicion_arrest": ("Arrest or search without warrant on suspicion", 7, 8, 5, 2),
    "lawful_excuse_burden": ("Accused must prove a lawful excuse", 0, 0, 0, 0),
    "arrestable_offence": ("Offence classed as arrestable without warrant", 0, 0, 0, 0),
    "reasonable_suspicion": ("Police power based on reasonable suspicion", 0, 0, 0, 0),
    "pre_action_notice": ("Notice required before suing a public body", 0, 0, 0, 0),
    "short_limitation": ("Short deadline to sue a public body", 6, 5, 2, 4),
    "spent_deadline": ("Deadline in the text has already passed", 4, 1, 1, 7),
    "unused_definition": ("Defined term never used in the Act", 2, 1, 2, 3),
    "duplicate_section": ("Duplicate section number", 4, 1, 2, 2),
    "text_slip": ("Repeated word or drafting slip", 1, 0, 1, 1),
}

FEATURES = {"death_penalty", "goodfaith_immunity", "flagrante_arrest", "lawful_excuse_burden", "arrestable_offence", "reasonable_suspicion", "pre_action_notice", "unresolved_law", "text_slip"}  # text slips are mostly extraction artefacts from PDFs
ADMIN = re.compile(r"\b(appoint|committee|meeting|remuneration|allowance|quorum|seal of|standing orders|pension|gratuity|leave of absence|staff|secretary|financial year|accounts|annual report|estimates)\b", re.I)
COERCIVE = re.compile(r"\b(revoke|suspend|cancel|refuse|deny|arrest|detain|seize|search|forfeit|close|prohibit|penalty|fine|licen[cs]e|permit|deport|demolish|acquire|compensation|right|property)\b", re.I)
POLICE = re.compile(r"police officer|constable", re.I)
FLAGRANTE = re.compile(r"finds? (?:him |any person )?committing|in (?:his|the) (?:presence|view)|caught in the act|found committing", re.I)
SUSPICION = re.compile(r"suspect|reason to believe|reasonable grounds", re.I)
GOODFAITH = re.compile(r"good faith|bona fide|bonâ fide", re.I)
LAWFUL_EXCUSE = re.compile(r"lawful (?:excuse|authority)[^.]{0,60}(?:proof|burden)|(?:proof|burden)[^.]{0,60}lawful (?:excuse|authority)", re.I)

PAT = {
    "military_era": re.compile(r"Federal Military Government|Military Governor|Military Administrator|Supreme Military Council|Armed Forces Ruling Council|Provisional Ruling Council|Head of the Federal Military Government|Chief of General Staff", re.I),
    "colonial_era": re.compile(r"(?-i:Governor[- ]General)|Her Majesty|His Majesty|\bthe Crown\b|Colony of Lagos|Protectorate|(Northern|Eastern|Western|Mid-Western) Region\b|Regional Government|Privy Council|Secretary of State for the Colonies", re.I),
    "old_instrument": re.compile(r"\bDecree(?: No\.?)?\s*\d+\s*of\s*\d{4}|\bOrdinance\b", re.I),
    "obsolete_currency": re.compile(r"£\s?\d|\b\d+\s*(pounds?|shillings?|pence)\b|\bshillings?\b", re.I),
    "vague": re.compile(r"\b(annoyance|annoy|insult|immoral|offensive(?! (weapon|or dangerous|instrument))|public morality|good morals|disaffection|ill[- ]will|hatred or contempt|prejudicial to (the )?(public|security|interest|safety)|idle and disorderly|rogue and vagabond|disrepute|ridicule|false news|rumour or report|disturb the public peace|economic sabotage|inconvenience)\b", re.I),
    "unfettered_discretion": re.compile(r"(absolute discretion|as (he|it|the \w+) (may )?(thinks?|deems?|considers?) (fit|necessary|expedient)|as (he|it) may in (his|its) discretion)", re.I),
    "ouster": re.compile(r"shall not be (called in question|questioned|inquired into) in any court|no court shall (have jurisdiction|entertain)|shall not be subject to (review|challenge) (by|in) any court", re.I),
    "warrantless_power": re.compile(r"without (a )?warrant", re.I),
    "reverse_burden": re.compile(r"(burden of proving[^.]{0,80}(shall (lie|be) on|upon) the (accused|person charged|defendant))|unless the contrary is proved|shall be presumed,? (until|unless) the contrary", re.I),
    "immunity": re.compile(r"no (suit|action|proceedings?)[^.]{0,40}shall (lie|be (instituted|commenced|brought|maintained))[^.]{0,60}against", re.I),
    "corporal_punishment": re.compile(r"\b(whipping|flogging|caning|strokes of the cane|lashes)\b", re.I),
    "hard_labour": re.compile(r"hard labour", re.I),
    "gender_bias": re.compile(r"married woman|unmarried woman|consent of (her|the) husband|husband'?s consent|correcti(on|ng) (of )?(his )?wife|chastis\w* (his )?wife|"
                              r"wom[ae]n shall not be employed|no wom[ae]n shall|female (employees?|officers?|persons?) shall not|"
                              r"wife (of|or) (a|the) (police|officer|soldier)|(pregnant|unmarried) (woman|women|officer)s?[^.]{0,60}(dismiss|discharg|shall not)", re.I),
    "death_penalty": re.compile(r"(sentenced to|punish(ed|able) with|liable to) death", re.I),
    "slip": re.compile(r"\b(the|a|an|of|to|and|or|in|shall|be|be be|is)\s+\1\b", re.I),
}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DEADLINE = re.compile(rf"(not later than|on or before|before|by|within the period ending)\s+(the\s+)?(\d{{1,2}})(st|nd|rd|th)?\s+(day of\s+)?({MONTHS}),?\s+((19|20)\d\d)", re.I)
MIN_WAGE = 70000          # National Minimum Wage (Amendment) Act 2024
LOW_FINE = 50000          # below this, a maximum fine is treated as too low to deter today
HIGH_FINE = 50_000_000    # at or above this for an individual, flagged as possibly disproportionate
NAIRA_ANY = re.compile(r"(?:₦|\bN)\s?(\d{1,3}(?:,\s?\d{3})+|\d+(?:\.\d+)?)\s*(million|billion|m\b|bn\b)?|(\d{1,3}(?:,\s?\d{3})+|\d+(?:\.\d+)?)\s*(million|billion)?\s*naira", re.I)


def naira_value(m):
    num = m.group(1) or m.group(3)
    mult = (m.group(2) or m.group(4) or "").lower()
    try:
        v = float(re.sub(r"[,\s]", "", num))
    except ValueError:
        return 0
    return v * (1e9 if mult in ("billion", "bn") else 1e6 if mult in ("million", "m") else 1)


NAIRA = re.compile(r"(?:₦|\bN)\s?(\d{1,3}(?:,\s?\d{3})+|\d+)|(\d{1,3}(?:,\s?\d{3})+|\d+)\s*naira", re.I)
FINE_CTX = re.compile(r"fine|penalty|forfeit", re.I)
XREF = re.compile(r"\bsections?\s+(\d{1,4})([A-Z]?)(?![\d(]*\s*(of|in) the (Constitution|\w[\w ,()']{0,80}(Act|Law|Decree|Code|Ordinance)))", re.I)
LAWREF = re.compile(r"\bthe ((?:[A-Z][\w'()]*,?\s+){1,10}?)(Act|Decree|Ordinance)(?:,?\s+((?:19|20)\d\d))?")
DEFN = re.compile(r"[\"“']([A-Za-z][A-Za-z \-]{1,40})[\"”']\s+(?:means|includes|has the meaning)")


def snippet(text, m, width=220):
    a = max(0, m.start() - width // 2)
    b = min(len(text), m.end() + width // 2)
    s = re.sub(r"\s+", " ", text[a:b]).strip()
    return ("…" if a else "") + s + ("…" if b < len(text) else "")


def score(cat, offence=False, extra=0):
    _, c, a, v, o = CATS[cat]
    if offence and cat in ("vague_offence", "unfettered_discretion", "warrantless_power"):
        a = min(10, a + 1)
    urgency = round(min(10, 0.35 * c + 0.35 * a + 0.15 * v + 0.15 * o + extra), 1)
    return {"consequence": c, "abuse_risk": a, "vagueness": v, "obsolescence": o, "urgency": urgency}


def norm_title(t):
    return re.sub(r"[^a-z]", "", re.sub(r"\b(act|decree|ordinance|cap.*|lfn.*|\d{4})\b", "", t.lower()))


def run():
    reg = registry()
    known = {norm_title(v["title"]) for v in reg.values()}
    findings = []

    def add(law, sec, cat, text, m=None, detail="", offence=False, extra=0, quote=None):
        label = CATS[cat][0]
        q = quote or (snippet(text, m) if m else "")
        fid = sha(f"{law['id']}|{sec['num'] if sec else '-'}|{cat}|{q[:60]}")
        findings.append({
            "id": fid, "law_id": law["id"], "law_title": law["title"],
            "section": sec["num"] if sec else None,
            "section_heading": sec["heading"] if sec else None,
            "category": cat, "label": label, "detail": detail, "quote": q, "match": m.group(0) if m else None,
            "offence": offence, "scores": score(cat, offence, extra),
            "method": "mechanical", "checks": {"detected": True}, "status": "candidate",
            "kind": "feature" if cat in FEATURES else "issue",
        })

    for lid, meta in reg.items():
        if str(meta.get("status", "")).startswith("superseded"):
            continue
        law = load_json(LAWS / f"{lid}.json")
        secs = law["sections"]
        year = law.get("year")
        main_nums = {re.match(r"\d+", s["num"]).group() for s in secs if not s["num"].startswith("Sch") and re.match(r"\d+", s["num"])}
        sch_nums = {re.sub(r"\D", "", s["num"]) for s in secs if s["num"].startswith("Sch")}
        # duplicate section numbers
        seen = {}
        for s in secs:
            if s["num"] in seen and not s["num"].startswith("Sch"):
                add(law, s, "duplicate_section", s["text"], quote=f"Section {s['num']} appears more than once.")
            seen[s["num"]] = 1
        full = "\n".join(s["text"] for s in secs)
        # definitions never used
        for s in [x for x in secs if not x["num"].startswith("Sch")][:12]:
            if "interpretation" in s["heading"].lower() or "means" in s["text"][:400]:
                for d in set(DEFN.findall(s["text"])):
                    term = d.strip()
                    if len(term) < 4:
                        continue
                    rest = full.replace(s["text"], "")
                    if not re.search(re.escape(term), rest, re.I):
                        add(law, s, "unused_definition", s["text"], quote=f"“{term}” is defined in section {s['num']} but not used anywhere else in the Act.")
        unresolved = set()
        for s in secs:
            t = s["text"]
            if not t:
                continue
            off = bool(OFFENCE.search(t))
            for cat in ("military_era", "colonial_era", "old_instrument", "obsolete_currency",
                        "ouster", "corporal_punishment", "hard_labour", "gender_bias"):
                m = PAT[cat].search(t)
                if m:
                    add(law, s, cat, t, m, offence=off)
            m = PAT["death_penalty"].search(t)
            if m:  # a policy choice shared by many countries: recorded, not scored as a defect
                add(law, s, "death_penalty", t, m, offence=off)
            m = PAT["warrantless_power"].search(t)
            if m:
                ctx = t[max(0, m.start() - 300):m.end() + 200]
                near = t[max(0, m.start() - 60):m.end()]
                if re.search(r"cannot be arrested without", near, re.I):
                    pass  # a safeguard, not a power
                elif re.search(r"offender may be arrested without", near, re.I):
                    add(law, s, "arrestable_offence", t, m, offence=off)
                elif SUSPICION.search(ctx) and re.search(r"reasonabl[ey]", ctx, re.I) and (POLICE.search(ctx) or re.search(r"private person", ctx, re.I)):
                    add(law, s, "reasonable_suspicion", t, m, offence=off,
                        detail="Reasonable suspicion is the usual standard for police arrest and search in most legal systems.")
                elif POLICE.search(ctx) and FLAGRANTE.search(ctx):
                    add(law, s, "flagrante_arrest", t, m, offence=off,
                        detail="Arrest of someone caught committing an offence is a standard police power in most legal systems.")
                elif SUSPICION.search(ctx):
                    add(law, s, "suspicion_arrest", t, m, offence=off,
                        detail="The power is triggered by suspicion alone, with no prior check by a court.")
                elif not POLICE.search(ctx):
                    add(law, s, "warrantless_power", t, m, offence=off,
                        detail="The power is given to officials other than the police, with no warrant.")
                else:
                    add(law, s, "flagrante_arrest", t, m, offence=off)
            m = PAT["reverse_burden"].search(t)
            if m:
                if LAWFUL_EXCUSE.search(t):
                    add(law, s, "lawful_excuse_burden", t, m, offence=off,
                        detail="Requiring the accused to show a lawful excuse for possession is common and usually upheld.")
                elif off:
                    add(law, s, "reverse_burden", t, m, offence=True)
            m = PAT["immunity"].search(t)
            if m:
                ctx = t[m.start():m.end() + 260]
                lim = re.search(r"within (three|3|six|6) months|(three|3|six|6) months (next )?after", ctx, re.I)
                if lim:
                    add(law, s, "short_limitation", t, m, offence=off,
                        detail=f"Claims must be brought within {lim.group(1) or lim.group(3)} months, which can bar valid claims against public bodies.")
                elif re.search(r"notice|expiration of", ctx, re.I):
                    add(law, s, "pre_action_notice", t, m, offence=off)
                else:
                    add(law, s, "goodfaith_immunity" if GOODFAITH.search(t) else "immunity", t, m, offence=off)
            m = PAT["unfettered_discretion"].search(t)
            if m:
                sent = t[max(0, t.rfind(".", 0, m.start()) + 1):t.find(".", m.end()) + 1 or len(t)]
                near = t[max(0, m.start() - 160):m.end() + 40]
                if COERCIVE.search(near) and not ADMIN.search(sent) and not re.search(r"\bborrow|invest|lease|contract|employ", near, re.I):
                    add(law, s, "unfettered_discretion", t, m, offence=off)
            if off:
                m = PAT["vague"].search(t)
                if m and not re.search(r"[\"“']" + re.escape(m.group(0)) + r"[\"”']\s+(?:means|includes)", full, re.I):
                    add(law, s, "vague_offence", t, m, offence=True,
                        detail=f"The offence turns on “{m.group(0)}”, which the Act does not define.")
            m = PAT["slip"].search(t)
            if m and m.group(0).lower() != "that that":
                add(law, s, "text_slip", t, m)
            for m in DEADLINE.finditer(t):
                y = int(m.group(7))
                if y < TODAY.year and re.search(r"\bshall\b", t):
                    add(law, s, "spent_deadline", t, m, detail=f"Date {m.group(3)} {m.group(6)} {y} has passed.")
                    break
            if FINE_CTX.search(t) and off:
                amts = []
                for m in NAIRA_ANY.finditer(t):
                    v = naira_value(m)
                    ctx = t[max(0, m.start() - 70):m.start()]
                    if v and re.search(r"fine|penalty|forfeit|sum of", ctx, re.I):
                        amts.append((v, m, ctx))
                if amts:
                    v, m, ctx = max(amts, key=lambda x: x[0])  # the highest fine the court can impose
                    if v < LOW_FINE:
                        pct = 100 * v / MIN_WAGE
                        det = (f"The highest fine here is ₦{v:,.0f}, about {pct:.1f}% of one month's national minimum wage "
                               f"(₦{MIN_WAGE:,} since 2024). At that level it no longer deters or reflects the seriousness of the offence.")
                        if year and CPI and str(year) in CPI:
                            now_y, now_v = CPI_NOW
                            det += f" Set around {year}; adjusted for inflation it would be about ₦{v * now_v / CPI[str(year)]:,.0f} in {now_y}."
                        elif year:
                            det += f" The sum dates from around {year}."
                        add(law, s, "eroded_penalty", t, m, detail=det, offence=off, extra=1 if v <= 1000 else 0)
                    elif v >= HIGH_FINE and not re.search(r"body corporate|company|corporation|firm", ctx + t[m.end():m.end() + 80], re.I):
                        det = (f"A fine of up to ₦{v:,.0f} on an individual is about {v / (MIN_WAGE * 12):,.0f} years of minimum-wage income. "
                               "Compare it with fines for similar conduct elsewhere in Nigerian law before treating it as proportionate.")
                        add(law, s, "fine_excessive", t, m, detail=det, offence=off)
            for m in XREF.finditer(t) if not (s["num"].startswith("Sch") or "Amendment" in law["title"]) else []:
                n = m.group(1)
                if re.search(r"\b(Act|Law|Decree|Code|Constitution|Ordinance|Regulations?|Rules|Article|Agreement|Convention|Treaty|Protocol)\b", t[m.end():m.end() + 160]):
                    continue
                pool = sch_nums if s["num"].startswith("Sch") and sch_nums else main_nums
                if pool and n not in pool and int(n) > 0:
                    # only flag when the number is beyond anything in the Act
                    if int(n) > max(int(x) for x in pool if x.isdigit()):
                        add(law, s, "broken_xref", t, m, detail=f"Refers to section {n}; the highest section in this part of the Act is {max(int(x) for x in pool if x.isdigit())}.")
            for m in LAWREF.finditer(t):
                name = (m.group(1) + m.group(2)).strip()
                if norm_title(name) and norm_title(name) not in known and len(name) < 90:
                    unresolved.add(re.sub(r"\s+", " ", name))
        if unresolved:
            q = "; ".join(sorted(unresolved)[:12])
            add(law, None, "unresolved_law", "", quote=q,
                detail=f"{len(unresolved)} referenced law(s) not yet held. Some will be repealed or renamed.")
    # de-duplicate by id
    uniq = {f["id"]: f for f in findings}
    out = sorted(uniq.values(), key=lambda f: -f["scores"]["urgency"])
    prev = {f["id"]: f for f in load_json(DATA / "findings.json", [])}
    live = {l for l in reg}
    out += [f for f in prev.values() if f.get("method") in ("deep_read", "conflict_read") and f["law_id"] in live and f.get("other_law", f["law_id"]) in live and f["id"] not in uniq]
    for f in out:  # keep review results from earlier runs
        if f["id"] in prev and prev[f["id"]].get("status") != "candidate":
            f.update({k: prev[f["id"]][k] for k in ("status", "checks", "review", "scores", "label", "detail", "escalated", "second_reader", "fix") if k in prev[f["id"]]})
    save_json(DATA / "findings.json", out)
    from collections import Counter
    print(len(out), "candidate findings")
    print(Counter(f["category"] for f in out).most_common())


if __name__ == "__main__":
    run()
