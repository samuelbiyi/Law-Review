"""Discretion & Safeguards Index v1: rule-based extraction of statutory powers that act on people,
property, information, licences or rules, with the safeguards found in the same provision.
Every record keeps the exact source wording. Method: rule-based; status: machine-detected.
Output: data/powers.json"""
import re
from collections import Counter
from common import DATA, LAWS, load_json, save_json, registry, sha

LAWFUL = re.compile(r"(?:it shall be lawful for|shall have (?:the )?power for)\s+(?:the|any|an?)\s+([A-Za-z -]{3,60}?)\s+to\b", re.I)
ACTOR = re.compile(r"\b(?:the|any|an?|such)\s+((?:[A-Z][\w'-]*\s+(?:of\s+(?:the\s+)?)?){0,6}?(?:Minister|President|Commission|Inspector[- ]General(?: of Police)?|[Pp]olice [Oo]fficer|[Oo]fficer|Governor|Board|Council|Agency|Director[- ]General|Attorney[- ]General(?: of the Federation)?|Comptroller[- ]General|Corporation|Authority|Registrar(?:[- ]General)?|Commissioner|[Mm]agistrate|Bank|Service|[Pp]erson authori[sz]ed|[Aa]uthori[sz]ed (?:officer|person)|[Ii]nspector|Chairman|Secretary|Tribunal|Court|Judge|Administrator|Corps))\s*,?\s+(?:may|shall have power to|is empowered to|has power to)\b")
VERBS = {
    "liberty": r"arrest|detain (?:any|such|the|a) person|detain him|remand|deport|take into custody|restrict the movement|place under (?:surveillance|restriction)",
    "search_entry": r"search|enter (?:and search|upon|into|any)|break open|inspect|stop and search|board (?:any|a|such) (?:vessel|ship|aircraft|vehicle)",
    "property": r"seize|forfeit|freeze|confiscate|attach|demolish|destroy|close (?:down|any)|seal|take possession|compulsorily acquire|detain(?!,? (?:any|such|the|a) person)",
    "information": r"require (?:any person|the production|him to|such person|a person)|demand (?:from|the production|any (?:information|document|record|payment))|call for (?:any|the) (?:information|document|record)|intercept|obtain (?:any|such) information|examine (?:any|on oath)|summon (?:any|a|such) (?:person|witness)",
    "licensing": r"(?:revoke|suspend|cancel|withdraw|refuse(?: to)? (?:grant|renew|issue|register))\b",
    "sanctions": r"impose (?:a |any )?(?:penalty|fine|levy|charge|surcharge|sanction)|prohibit|ban|order the closure|blacklist|disqualify|suspend from",
    "rule_making": r"make (?:regulations|rules|orders|bye-?laws)|by order (?:in the Federal Gazette )?(?:amend|vary|prescribe|declare|exempt)",
    "designation": r"declare (?:any|an?|such)|designate|exempt",
}
VRX = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in VERBS.items()}
BASE = {"liberty": 90, "search_entry": 75, "property": 80, "information": 55, "licensing": 60, "sanctions": 60, "rule_making": 50, "designation": 45}
LABEL = {"liberty": "Arrest, detention and movement", "search_entry": "Search, entry and inspection", "property": "Seizure, freezing and forfeiture",
         "information": "Compelling information", "licensing": "Revoking or refusing licences", "sanctions": "Penalties, bans and closures",
         "rule_making": "Making regulations", "designation": "Declarations and exemptions"}
SAFE = {
    "warrant_or_court": r"(?<!without )(?<!without a )\bwarrant\b|order of (?:a|the) (?:court|magistrate|judge)|application to (?:a|the) (?:court|judge|magistrate)|leave of (?:the )?court|ex parte order",
    "reasons": r"reasons? in writing|stating the reasons|give (?:his |its )?reasons|reasons for (?:the|such|his|its)",
    "notice": r"\bnotice\b",
    "hearing": r"opportunity (?:of being|to be) heard|show cause|make representations|fair hearing",
    "time_limit": r"within (?:a period of )?\w+ (?:hours|days|weeks|months)|not (?:later|more) than \w+ (?:hours|days|weeks|months)|period not exceeding|for a period of \w+ (?:hours|days)",
    "appeal": r"\bappeal\b|apply to the (?:Federal High )?Court",
    "compensation": r"compensation",
    "oversight": r"report (?:to|the)|lay(?:ed)? before|approval of the (?:President|Minister|Council|National Assembly|Board)|consent of the (?:Attorney|President|Minister)",
}
SRX = {k: re.compile(v, re.I) for k, v in SAFE.items()}
SUBJECTIVE = re.compile(r"thinks? fit|deems? (?:fit|necessary|expedient)|in (?:his|its) (?:opinion|discretion|absolute discretion)|is satisfied|has reason to (?:believe|suspect)|suspects|considers? (?:it )?(?:necessary|expedient|desirable)|as he may determine", re.I)
REASONABLE = re.compile(r"reasonabl[ey] (?:grounds?|suspect|believe|cause)", re.I)
NO_WARRANT = re.compile(r"without (?:a |any )?(?:warrant|order)", re.I)


def institution(actor, title):
    a = re.sub(r"\s+", " ", actor).strip()
    a = re.sub(r"^(?:the|any|an?|such) ", "", a, flags=re.I)
    low = a.lower()
    if "police officer" in low or "inspector-general" in low.replace(" ", "-"):
        return "Nigeria Police"
    if low in ("minister",):
        return "Minister (as designated in the Act)"
    if low in ("president",):
        return "President"
    if low in ("governor",):
        return "State Governors"
    if low.startswith("attorney"):
        return "Attorney-General of the Federation"
    if low in ("commission", "board", "council", "agency", "corporation", "authority", "service", "bank", "corps", "director-general", "director general", "registrar", "chairman", "secretary", "tribunal"):
        t = re.sub(r"\s*\((?:establishment|etc\.?|establishment, etc\.?)\)\s*", " ", title, flags=re.I)
        t = re.sub(r"\b(?:Establishment|Act|Amendment|Etc\.?|\d{4}|Cap.*)\b|Decree.*$", "", t).strip(" ,")
        return f"{t} ({a})" if a.lower() not in t.lower() else t
    if re.search(r"officer|inspector|person authori|authori[sz]ed", low):
        return f"Authorised officers under the {title}"
    return a


def run():
    reg = registry()
    out = []
    for lid, meta in reg.items():
        if str(meta.get("status", "")).startswith("superseded"):
            continue
        law = load_json(LAWS / f"{lid}.json")
        act_text = " ".join(s["text"] for s in law["sections"])
        act_has = {"delegation": bool(re.search(r"\bdelegate\b", act_text, re.I)),
                   "immunity": bool(re.search(r"no (?:suit|action|proceedings?)[^.]{0,40}shall (?:lie|be (?:instituted|commenced|brought))[^.]{0,60}against", act_text, re.I)),
                   "ouster": bool(re.search(r"shall not be (?:called in question|questioned|inquired into) in any court", act_text, re.I))}
        for s in law["sections"]:
            t = s["text"]
            for sent in re.split(r"(?<=[.;:])\s+(?=\(|[A-Z])", t):
                if re.search(r"\bmeeting|standing orders?|committee|quorum|co-opt|[\"”] means", sent, re.I):
                    continue
                m = ACTOR.search(sent) or LAWFUL.search(sent)
                if not m or re.search(r"\b(court|judge|magistrate|tribunal)$", m.group(1).strip(), re.I):
                    continue
                tail = sent[m.end():m.end() + 260]
                head = tail
                for _ in range(2):  # skip parenthetical ", without warrant," clauses
                    head = re.sub(r"^\s*(?:,|at any time|if he|where)[^,;]{0,110},", "", head)
                cat = next((k for k in VERBS if VRX[k].match(head.strip()[:80]) or VRX[k].search(head.strip()[:75])), None)
                if not cat:
                    continue
                safe = {k: bool(rx.search(t)) for k, rx in SRX.items()}
                if NO_WARRANT.search(sent):
                    safe["warrant_or_court"] = False
                subj = bool(SUBJECTIVE.search(sent))
                reasonable = bool(REASONABLE.search(sent))
                relevant = ["warrant_or_court", "reasons", "notice", "hearing", "time_limit", "appeal", "oversight"] + (["compensation"] if cat == "property" else [])
                if cat in ("rule_making", "designation"):
                    relevant = ["notice", "oversight", "time_limit"]
                present = [k for k in relevant if safe[k]]
                breadth = min(100, BASE[cat] + (10 if subj else 0) - (5 if reasonable else 0) + (5 if re.search(r"any person|any premises|any place", tail, re.I) else 0) + (5 if NO_WARRANT.search(sent) else 0))
                rec = {
                    "id": sha(f"{lid}|{s['num']}|{sent[:120]}"), "law_id": lid, "law_title": law["title"], "section": s["num"],
                    "actor": re.sub(r"\s+", " ", m.group(1)).strip(), "institution": institution(m.group(1), law["title"]),
                    "category": cat, "action": re.sub(r"\s+", " ", tail[:180]).strip().lstrip(", "), "wording": re.sub(r"\s+", " ", sent).strip()[:900],
                    "trigger": "subjective" if subj else ("reasonable grounds" if reasonable else "stated conditions or none"),
                    "without_warrant": bool(NO_WARRANT.search(sent)),
                    "safeguards": {k: safe[k] for k in relevant}, "safeguard_score": round(100 * len(present) / len(relevant)),
                    "breadth": breadth, "act_level": act_has,
                    "method": "rule-based", "status": "candidate",
                }
                out.append(rec)
    uniq = {r["id"]: r for r in out}
    out = sorted(uniq.values(), key=lambda r: (-r["breadth"], r["safeguard_score"]))
    save_json(DATA / "powers.json", out)
    print(len(out), "powers", Counter(r["category"] for r in out).most_common())
    print(Counter(r["institution"] for r in out).most_common(15))


if __name__ == "__main__":
    run()
