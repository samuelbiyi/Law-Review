"""Named documents and small official collections:
- Constitution of 1999 with the 1st–5th Alterations (PLAC edition; FAOLEX copy as fallback)
- Lagos State Ministry of Justice official documents (state laws published as PDFs)
Each becomes a law record with jurisdiction and source. Runs in GitHub Actions."""
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from common import RAW, LAWS, http_get, registry, save_registry, save_json, slugify, sha
from parse import parse_sections, commencement_year
from fetch_plac import pdf_text

DOCS = [
    {"id": "constitution-of-the-federal-republic-of-nigeria-1999", "title": "Constitution of the Federal Republic of Nigeria 1999 (as altered to 2023)",
     "jurisdiction": "Federal", "year": 1999, "collection": "Constitution",
     "pages": ["https://placng.org/i/documents/constitution-of-the-federal-republic-of-nigeria-1999-updated-with-the-1st-2nd-3rd-4th-and-5th-alteration/"],
     "fallback": "https://faolex.fao.org/docs/pdf/nig164561.pdf", "source_name": "PLAC edition, updated with the First to Fifth Alterations"},
]
COLLECTIONS = [
    {"jurisdiction": "Lagos", "page": "https://lagosstatemoj.org/official-documents/", "source_name": "Lagos State Ministry of Justice"},
]


def pdf_link(page):
    soup = BeautifulSoup(http_get(page).text, "html.parser")
    for a in soup.find_all("a", href=True):
        if a["href"].lower().split("?")[0].endswith(".pdf"):
            return urljoin(page, a["href"])
    return None


def add(reg, lid, title, jur, year, coll, url, name, text):
    secs = parse_sections(text)
    if len(secs) < 2:
        print("too few sections", title); return False
    law = {"id": lid, "title": title, "cap": None, "collection": coll, "jurisdiction": jur, "year": year or commencement_year(text),
           "status": "In force", "sources": [{"name": name, "url": url}], "text_hash": sha(text), "sections": secs}
    save_json(LAWS / f"{lid}.json", law)
    (RAW / f"{lid}.txt").write_text(text)
    reg[lid] = {"title": title, "cap": None, "collection": coll, "jurisdiction": jur, "year": law["year"], "status": "In force",
                "text_hash": law["text_hash"], "sections": len(secs), "origin": "extra", "source_url": url}
    print("added", title, len(secs), "sections")
    return True


def run():
    reg = registry()
    for d in DOCS:
        url = None
        for p in d["pages"]:
            try:
                url = pdf_link(p)
            except Exception as e:
                print("page failed", p, e)
            if url:
                break
        url = url or d["fallback"]
        try:
            add(reg, d["id"], d["title"], d["jurisdiction"], d["year"], d["collection"], url, d["source_name"], pdf_text(http_get(url).content))
        except Exception as e:
            print("doc failed", d["title"], e)
    for c in COLLECTIONS:
        try:
            soup = BeautifulSoup(http_get(c["page"]).text, "html.parser")
        except Exception as e:
            print("collection failed", c["page"], e); continue
        for a in soup.find_all("a", href=True):
            href = urljoin(c["page"], a["href"])
            title = a.get_text(" ", strip=True)
            if not href.lower().split("?")[0].endswith(".pdf") or not re.search(r"\bLaw\b", title, re.I):
                continue
            lid = slugify(f"{c['jurisdiction']} {title}")
            if lid in reg:
                continue
            try:
                add(reg, lid, f"{title} ({c['jurisdiction']})", c["jurisdiction"], None, f"{c['jurisdiction']} State law", href, c["source_name"], pdf_text(http_get(href).content))
            except Exception as e:
                print("pdf failed", href, e)
    save_registry(reg)


if __name__ == "__main__":
    run()
