"""Glossary of legal terms used across the laws, explained plainly in English, Pidgin, Hausa, Yoruba and Igbo.
Statutory definitions (terms each Act defines for itself) are taken from the Acts at build time; this job adds
plain explanations of general legal terms. Stored in data/glossary.json."""
import os
from common import DATA, load_json, save_json, sha
from review import FAST
import batchjob

TERMS = """accused; acquittal; adjournment; affidavit; appeal; arraignment; arrest; assent; attorney-general; bail; bench warrant;
beneficiary; bona fide; burden of proof; by-law; cause of action; caveat; certiorari; charge; citation; civil proceedings;
cognisable offence; commencement; committal; compensation; conviction; contravention; corporal punishment; customary law;
damages; decree; defendant; detention; distress; enactment; estoppel; evidence; ex parte; extradition; fair hearing;
fiduciary; forfeiture; fundamental rights; gazette; habeas corpus; hard labour; indictment; injunction; interpretation section;
judgment; judicial review; jurisdiction; lien; liable on conviction; licence; limitation period; magistrate; mandamus;
misdemeanour; felony; simple offence; mens rea; nolle prosequi; notice; oath; offence; ombudsman; order; ordinance;
ouster clause; pardon; penalty; perjury; plaintiff; plea; pre-action notice; precedent; prima facie; prohibition order;
prosecution; proviso; public officer; quorum; regulations; remand; repeal; respondent; restitution; retrospective;
revocation; schedule; search warrant; sedition; sentence; statutory instrument; subsidiary legislation; summary conviction;
summons; surety; tribunal; ultra vires; vicarious liability; warrant; whistleblower; witness; writ; reasonable suspicion;
reverse burden; strict liability; consent judgment; garnishee; receivership; winding up; body corporate; corporate veil;
data controller; data processor; licensee; levy; ad valorem; stamp duty; withholding tax; customs duty; excise""".replace("\n", " ")
TERMS = [t.strip() for t in TERMS.split(";") if t.strip()]
SYSTEM = """You explain Nigerian legal terms to ordinary people. For each term, give a plain explanation of 1-2 sentences
as used in Nigerian law, in English (en), Nigerian Pidgin (pcm), Hausa (ha), Yoruba with tone marks (yo) and Igbo (ig).
Reply with JSON only: {"terms":{"<term>":{"en":"...","pcm":"...","ha":"...","yo":"...","ig":"..."}}}"""


def build(st, limit):
    have = load_json(DATA / "glossary.json", {"terms": {}})["terms"]
    todo = [t for t in TERMS if t not in have]
    work = []
    for i in range(0, len(todo), 15):
        part = todo[i:i + 15]
        work.append((f"gl-{sha(''.join(part))[:20]}", {"model": FAST, "max_tokens": 6000, "system": SYSTEM,
                     "messages": [{"role": "user", "content": "Terms: " + "; ".join(part)}]}, {"terms": part}))
    st["remaining"] = 0
    return work[:limit]


def apply(meta, j):
    g = load_json(DATA / "glossary.json", {"terms": {}})
    for t, v in (j.get("terms") or {}).items():
        if t in meta.get("terms", []) and isinstance(v, dict) and v.get("en"):
            g["terms"][t] = v
    save_json(DATA / "glossary.json", g)
    return True


if __name__ == "__main__":
    batchjob.run("glossary", build, apply, 50)
