"""Pull federal Acts passed after 2002 from PLAC (placng.org/i/acts), convert PDF to text,
parse, and add to the registry. Newer principal Acts mark older seed versions as superseded.
Runs in GitHub Actions (the sites are not reachable from every environment)."""
import re, subprocess, tempfile
from pathlib import Path
from urllib.parse import unquote
from bs4 import BeautifulSoup
from common import LAWS, RAW, http_get, registry, save_registry, save_json, slugify, sha
from parse import parse_sections, commencement_year

LIST_URLS = ["https://placng.org/i/acts/?jsf=jet-engine&pagenum={n}",
             "https://placng.org/i/i/acts/?jsf=jet-engine&pagenum={n}"]
SKIP = re.compile(r"appropriation|budget", re.I)


def list_pdfs():
    found = {}
    for tmpl in LIST_URLS:
        empty = 0
        for n in range(1, 60):
            try:
                html = http_get(tmpl.format(n=n), tries=3).text
            except Exception as e:
                print("list page failed", n, e); break
            links = {a["href"] for a in BeautifulSoup(html, "html.parser").find_all("a", href=True)
                     if a["href"].lower().endswith(".pdf")}
            new = links - found.keys()
            for l in links:
                found.setdefault(l, n)
            empty = empty + 1 if not new else 0
            if empty >= 2:
                break
        if found:
            break
    return sorted(found)


def title_from_url(url):
    t = unquote(Path(url).stem)
    t = re.sub(r"[-_]+", " ", t)
    no = re.search(r"\bNo\.?\s*(\d{1,2})\b", t, re.I)
    t = re.sub(r"\b(Official Gazette|Gazette|signed|final|copy|No\.?\s*\d{1,2}|\d{1,2})\b", " ", t, flags=re.I)
    if no:
        t += f" No. {no.group(1)}"
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", t)
    t = re.sub(r"(Act)(\d{4})", r"\1 \2", t)
    return re.sub(r"\s+", " ", t).strip().title().replace(" Of ", " of ").replace(" And ", " and ").replace(" The ", " the ")


def pdf_text(data):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.pdf"
        p.write_bytes(data)
        out = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
        if len(out.strip()) < 1500:  # scanned PDF: OCR if available
            try:
                subprocess.run(["ocrmypdf", "--force-ocr", "-q", str(p), str(p) + ".o.pdf"], check=True, timeout=1800)
                out = subprocess.run(["pdftotext", "-layout", str(p) + ".o.pdf", "-"], capture_output=True, text=True).stdout
            except Exception as e:
                print("OCR unavailable/failed", e)
        return out


def base(t):
    return re.sub(r"[^a-z]", "", re.sub(r"\b(19|20)\d\d\b|\bact\b|\bno\b.*", "", t.lower()))


def main():
    reg = registry()
    have = {v.get("source_url") for v in reg.values()}
    pdfs = list_pdfs()
    print(len(pdfs), "PDFs listed on PLAC")
    for url in pdfs:
        if url in have or SKIP.search(url):
            continue
        title = title_from_url(url)
        try:
            text = pdf_text(http_get(url).content)
        except Exception as e:
            print("fetch failed", url, e); continue
        lid = slugify(title)
        if lid in reg and reg[lid].get("source_url") != url:
            lid = f"{lid}-{sha(url)[:5]}"
        (RAW / f"{lid}.txt").write_text(text)
        secs = parse_sections(text)
        yr = re.search(r"(19|20)\d\d", title)
        law = {"id": lid, "title": title, "cap": None, "collection": "Post-2002 Act (PLAC)",
               "year": int(yr.group()) if yr else commencement_year(text),
               "status": "In force" if "amend" not in title.lower() else "Amending Act",
               "sources": [{"name": "Official PDF (PLAC)", "url": url}],
               "text_hash": sha(text), "sections": secs, "needs_ocr": len(text.strip()) < 1500}
        save_json(LAWS / f"{lid}.json", law)
        reg[lid] = {k: law[k] for k in ("title", "cap", "collection", "year", "status", "text_hash")}
        reg[lid].update(sections=len(secs), origin="plac", source_url=url)
        print("added", title, len(secs), "sections")
    # newer principal Acts supersede older versions
    by_base = {}
    for k, v in reg.items():
        if "amend" in v["title"].lower():
            continue
        by_base.setdefault(base(v["title"]), []).append(k)
    for ks in by_base.values():
        if len(ks) > 1:
            ks.sort(key=lambda k: reg[k].get("year") or 0)
            for old in ks[:-1]:
                reg[old]["status"] = f"superseded by {reg[ks[-1]]['title']}"
    save_registry(reg)


if __name__ == "__main__":
    main()
