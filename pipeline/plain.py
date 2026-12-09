"""Plain-language summaries of every law and section, in English, Nigerian Pidgin, Hausa, Yoruba and Igbo.
Summaries sit beside the original wording and never replace it. Uses the fast model; stored per law in
data/plain/<law>.json and refreshed when a section's text changes."""
import os, re
from common import DATA, LAWS, load_json, save_json, registry, sha
from review import FAST
import batchjob

OUT = DATA / "plain"
OUT.mkdir(exist_ok=True)
CHUNK = 9000
LANGS = ("en", "pcm", "ha", "yo", "ig")

SEC_SYSTEM = """You explain Nigerian laws to ordinary people. For each section given, write a plain summary of what it
does and who it affects, 1-2 short sentences, no legal jargon, no opinions, no advice. Skip pure boilerplate
(citation, commencement) with an empty string. Give each summary in English (en), Nigerian Pidgin (pcm), Hausa (ha),
Yoruba with tone marks (yo) and Igbo (ig). Keep section numbers, amounts and names exactly as in the text.
Reply with JSON only: {"sections":{"<section number>":{"en":"...","pcm":"...","ha":"...","yo":"...","ig":"..."}}}"""

LAW_SYSTEM = """You explain Nigerian laws to ordinary people. From the title and contents of a law, write a plain
overview: what the law is for, who it affects, the main rules and penalties. No jargon, no opinions, no advice.
Give it in English (en), Nigerian Pidgin (pcm), Hausa (ha), Yoruba with tone marks (yo) and Igbo (ig).
Reply with JSON only: {"<lang>":{"what":"1-2 sentences","who":"1 sentence","points":["3-5 short points"]}} for each of en, pcm, ha, yo, ig."""


def law_store(lid):
    return load_json(OUT / f"{lid}.json", {"law": None, "law_h": "", "sections": {}})


def build(st, limit):
    reg = registry()
    work, total = [], 0
    from deep import rank
    for lid in rank(reg):
        law = load_json(LAWS / f"{lid}.json") or {}
        store = law_store(lid)
        secs = [s for s in law.get("sections", []) if len(s.get("text", "")) >= 40]
        lh = sha(law.get("title", "") + "".join(s["num"] for s in secs))[:10]
        if store.get("law_h") != lh and secs:
            total += 1
            if len(work) < limit:
                toc = "\n".join(f"s.{s['num']} {s.get('heading','')[:90]}" for s in secs[:150])
                body = "\n\n".join(f"Section {s['num']}. {s['text'][:800]}" for s in secs[:6])
                work.append((f"pl-{sha(lid)[:24]}", {"model": FAST, "max_tokens": 2500, "system": LAW_SYSTEM,
                             "messages": [{"role": "user", "content": f"Law: {law['title']} (c.{law.get('year') or 'unknown'})\nContents:\n{toc}\n\nOpening sections:\n{body}"[:12000]}]},
                             {"kind": "law", "lid": lid, "h": lh}))
        cur, size = [], 0
        todo = [s for s in secs if store["sections"].get(s["num"], {}).get("h") != sha(s["text"])[:10]]
        for s in todo + [None]:
            t = f"Section {s['num']}. {s.get('heading','')}\n{s['text'][:CHUNK]}" if s else ""
            if cur and (s is None or size + len(t) > CHUNK):
                total += 1
                if len(work) < limit:
                    work.append((f"ps-{sha(lid + cur[0][0])[:24]}", {"model": FAST, "max_tokens": 600 * len(cur) + 300, "system": SEC_SYSTEM,
                                 "messages": [{"role": "user", "content": f"Law: {law['title']}\n\n" + "\n\n".join(x[1] for x in cur)}]},
                                 {"kind": "sec", "lid": lid, "h": {n: sha(next(z["text"] for z in secs if z["num"] == n))[:10] for n, _ in cur}}))
                cur, size = [], 0
            if s:
                cur.append((s["num"], t)); size += len(t)
    st["remaining"] = max(0, total - len(work))
    return work


def apply(meta, j):
    lid = meta.get("lid")
    if not lid:
        return False
    store = law_store(lid)
    if meta["kind"] == "law":
        if not j.get("en"):
            return False
        store["law"] = {k: j[k] for k in LANGS if isinstance(j.get(k), dict)}
        store["law_h"] = meta["h"]
    else:
        for n, v in (j.get("sections") or {}).items():
            n = str(n).replace("Section", "").strip()
            if n in meta["h"] and isinstance(v, dict):
                store["sections"][n] = {**{k: v.get(k, "") for k in LANGS}, "h": meta["h"][n]}
    save_json(OUT / f"{lid}.json", store)
    return True


if __name__ == "__main__":
    batchjob.run("plain", build, apply, int(os.environ.get("PLAIN_LIMIT", "6000")))
