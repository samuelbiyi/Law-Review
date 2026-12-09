"""Acquire texts for inventory items that are known but not yet in the corpus, where a PDF link exists
(FAOLEX via LEAP, PLAC). Up to INV_PER_RUN per run, state laws first. Runs in GitHub Actions."""
import os, re, time
from common import RAW, DATA, LAWS, http_get, load_json, save_json, registry, save_registry, slugify, sha
from parse import parse_sections, commencement_year
from fetch_plac import pdf_text
from jurisdiction import jurisdiction

PER_RUN = int(os.environ.get("INV_PER_RUN", "150"))


def run():
    inv = load_json(DATA / "inventory.json", {"items": {}})
    reg = registry()
    todo = [(k, it) for k, it in inv["items"].items() if not it["acquired"] and not it.get("failed")
            and any(isinstance(u, str) and u.lower().endswith(".pdf") for u in it["sources"].values())]
    todo.sort(key=lambda kv: kv[1]["jurisdiction"] == "Federal")  # states first: they have the least coverage
    got = 0
    for k, it in todo[:PER_RUN]:
        src, url = next((s, u) for s, u in it["sources"].items() if isinstance(u, str) and u.lower().endswith(".pdf"))
        try:
            text = pdf_text(http_get(url).content)
        except Exception as e:
            it["failed"] = str(e)[:120]; continue
        secs = parse_sections(text)
        if len(secs) < 2:
            it["failed"] = "too few sections parsed"; continue
        title = it["title"].rstrip(".")
        jur = it.get("jurisdiction") or jurisdiction(title)
        lid = slugify(title)
        yr = re.search(r"\b(1[89]\d\d|20[0-4]\d)\b", title)
        name = {"faolex": "FAOLEX (FAO legal database)", "plac_acts": "Official PDF (PLAC)", "plac_lfn": "PLAC Laws of Nigeria compendium"}.get(src, src)
        law = {"id": lid, "title": title, "cap": None, "collection": "State law" if jur != "Federal" else "Federal Act",
               "jurisdiction": jur, "year": int(yr.group()) if yr else commencement_year(text), "status": "Status not verified",
               "sources": [{"name": name, "url": url}], "text_hash": sha(text), "sections": secs}
        save_json(LAWS / f"{lid}.json", law)
        (RAW / f"{lid}.txt").write_text(text)
        reg[lid] = {"title": title, "cap": None, "collection": law["collection"], "jurisdiction": jur, "year": law["year"],
                    "status": law["status"], "text_hash": law["text_hash"], "sections": len(secs), "origin": src, "source_url": url}
        it["acquired"] = lid; got += 1
        if got % 20 == 0:
            save_registry(reg); save_json(DATA / "inventory.json", inv)
        time.sleep(0.5)
    inv["remaining"] = max(0, len(todo) - PER_RUN)
    save_registry(reg); save_json(DATA / "inventory.json", inv)
    print(f"inventory texts: +{got} acquired")


if __name__ == "__main__":
    run()
