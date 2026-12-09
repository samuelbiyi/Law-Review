"""Regulators' rules: circulars, regulations, guidelines, frameworks and notices from the official websites of
the CBN, SEC, NDPC, NCC, PenCom, NAICOM, FIRS/NRS, FCCPC and NITDA. A small crawler starts from each
regulator's listing pages, follows its own pagination and listing links, and collects the documents.
Each document is added as an instrument linked to its regulator; the same checks, readings, obligations
and summaries then run over it. Runs in GitHub Actions; resumes where it stopped."""
import os, re, subprocess, tempfile, time
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlparse
from common import RAW, DATA, LAWS, http_get, load_json, save_json, registry, save_registry, slugify, sha
from parse import parse_sections, quality

STATE = DATA / "regulators_state.json"
PER_RUN = int(os.environ.get("REG_PER_RUN", "700"))
MINUTES = float(os.environ.get("REG_MINUTES", "100"))
T0 = time.time()

REGULATORS = {
    "CBN": {"name": "Central Bank of Nigeria", "seeds": [
                "https://www.cbn.gov.ng/documents/circulars.asp", "https://www.cbn.gov.ng/documents/bsdcirculars.asp",
                "https://www.cbn.gov.ng/documents/BODcirculars.asp", "https://www.cbn.gov.ng/documents/FPRCircularsNotices.asp",
                "https://www.cbn.gov.ng/documents/ofidcirculars.asp"],
            "follow": r"cbn\.gov\.ng/documents/[\w\-]*\.asp", "doc": r"\.pdf($|\?)"},
    "SEC": {"name": "Securities and Exchange Commission", "seeds": [
                "https://sec.gov.ng/our-mandate/regulation/rules-and-regulations/", "https://sec.gov.ng/for-investors/keep-track-of-circulars/"],
            "follow": r"sec\.gov\.ng/(for-investors/keep-track-of-circulars/[\w\-]+/?$|our-mandate/regulation/[\w\-]+/?$)", "doc": r"sec\.gov\.ng/documents/\d+/.+\.pdf",
            "html_doc": r"keep-track-of-circulars/[\w\-]+/?$"},
    "NDPC": {"name": "Nigeria Data Protection Commission", "seeds": ["https://ndpc.gov.ng/resources/"],
             "follow": r"ndpc\.gov\.ng/(resources|guidance|regulat)[\w\-/]*", "doc": r"\.pdf($|\?)"},
    "NCC": {"name": "Nigerian Communications Commission", "seeds": [
                "https://ncc.gov.ng/documents?page=0", "https://ncc.gov.ng/docman-main/legal-regulatory/regulations",
                "https://ncc.gov.ng/docman-main/legal-regulatory/guidelines", "https://ncc.gov.ng/taxonomy/term/58"],
            "follow": r"ncc\.gov\.ng/(documents\?page=\d+|taxonomy/term/58\?page=\d+|docman-main/legal-regulatory/[\w\-/]+$)", "doc": r"(\.pdf($|\?)|/file$|/media/\d+/view)"},
    "PenCom": {"name": "National Pension Commission", "seeds": [
                "https://www.pencom.gov.ng/category/regulations-codes/", "https://www.pencom.gov.ng/category/regulations-codes/circulars/"],
               "follow": r"pencom\.gov\.ng/category/regulations-codes/([\w\-]+/)?(page/\d+/?)?$", "doc": r"\.pdf($|\?)"},
    "NAICOM": {"name": "National Insurance Commission", "seeds": ["https://naicom.gov.ng/", "https://www.naicom.gov.ng/"],
               "follow": r"naicom\.gov\.ng/[\w\-/]*(circular|guideline|regulation|polic|framework|publication|download)[\w\-/]*", "doc": r"\.pdf($|\?)"},
    "NRS": {"name": "Nigeria Revenue Service (formerly FIRS)", "seeds": ["https://www.firs.gov.ng/", "https://nrs.gov.ng/"],
            "follow": r"(firs|nrs)\.gov\.ng/[\w\-/]*(circular|notice|regulation|guideline|tax-laws|resources)[\w\-/]*", "doc": r"\.pdf($|\?)"},
    "FCCPC": {"name": "Federal Competition and Consumer Protection Commission", "seeds": ["https://fccpc.gov.ng/"],
              "follow": r"fccpc\.gov\.ng/[\w\-/]*(regulation|guideline|rules|notice|resource|publication)[\w\-/]*", "doc": r"\.pdf($|\?)"},
    "NITDA": {"name": "National Information Technology Development Agency", "seeds": ["https://nitda.gov.ng/"],
              "follow": r"nitda\.gov\.ng/[\w\-/]*(regulat|guideline|framework|standard|resource|download)[\w\-/]*", "doc": r"\.pdf($|\?)"},
}
SKIP = re.compile(r"speech|remarks|annual report|press release|vacanc|recruit|scam|bulletin|newsletter|statistic|tender|advert|"
                  r"presentation|conference|workshop|calendar|financial statement|half year|quarterly report|job|career|"
                  r"exchange rate|auction result|interview|magazine|update \w+ \d{4}|photo|gallery|brochure|award", re.I)
KIND = [("Regulations", r"regulation"), ("Guidelines", r"guideline|guidance"), ("Framework", r"framework"), ("Rules", r"\brules?\b"),
        ("Code", r"\bcode\b"), ("Exposure draft", r"exposure draft|draft"), ("Public notice", r"notice"), ("Circular", r"circular|letter|directive")]
LINK = re.compile(r'<a\b[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', re.I | re.S)


def kind_of(t):
    return next((k for k, rx in KIND if re.search(rx, t, re.I)), "Circular")


def text_of_pdf(data):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "a.pdf"
        p.write_bytes(data)
        out = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
        if len(out.strip()) < 400:  # scanned: OCR short documents only, to keep runs moving
            pages = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout
            n = int(m.group(1)) if (m := re.search(r"Pages:\s+(\d+)", pages)) else 99
            if n <= 25:
                try:
                    subprocess.run(["ocrmypdf", "--force-ocr", "-q", str(p), str(p) + ".o.pdf"], check=True, timeout=300)
                    out = subprocess.run(["pdftotext", "-layout", str(p) + ".o.pdf", "-"], capture_output=True, text=True).stdout
                except Exception as e:
                    print("OCR skipped", str(e)[:60])
        return out


def html_text(html):
    html = re.sub(r"(?is)<(script|style|noscript|nav|footer|header|aside|form)[^>]*>.*?</\1>", " ", html)
    paras = [unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))).strip() for p in re.findall(r"(?is)<(?:p|li|h\d)[^>]*>(.*?)</(?:p|li|h\d)>", html)]
    return "\n".join(p for p in paras if len(p) > 20)


def crawl(code, cfg, st):
    """Breadth-first over listing pages; returns [(title, url, context, kind)] documents not yet seen."""
    seen_pages = set(st["pages"].get(code, []))
    queue = list(cfg["seeds"]) + [u for u in st.get("queue", {}).get(code, [])]
    docs, pages = [], 0
    host = lambda u: urlparse(u).netloc.replace("www.", "")
    while queue and pages < 200 and time.time() - T0 < MINUTES * 60 * 0.35:
        url = queue.pop(0)
        if url in seen_pages and url not in cfg["seeds"]:
            continue
        seen_pages.add(url)
        try:
            r = http_get(url, tries=2, timeout=30)
        except Exception as e:
            print(f"{code}: page failed {url} {str(e)[:80]}"); continue
        pages += 1
        if "pdf" in r.headers.get("content-type", ""):
            continue
        html = r.text
        if cfg.get("html_doc") and re.search(cfg["html_doc"], url) and url not in cfg["seeds"]:
            pdfs = [urljoin(url, h) for h, _ in LINK.findall(html) if re.search(cfg["doc"], urljoin(url, h), re.I)]
            if not pdfs:
                t = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", html)
                docs.append((unescape(re.sub(r"<[^>]+>|\s+", " ", t.group(1))).strip() if t else url.rstrip("/").split("/")[-1].replace("-", " ").title(), url, html_text(html)[:400], "html", html))
        for h, label in LINK.findall(html):
            u = urljoin(url, unescape(h)).split("#")[0]
            if host(u) != host(url):
                continue
            lab = unescape(re.sub(r"<[^>]+>|\s+", " ", label)).strip()
            if re.search(cfg["doc"], u, re.I):
                name = lab if len(lab) > 12 and not re.fullmatch(r"(download|view|read more|click here|here|pdf|file)[\w ()\.]*", lab, re.I) else \
                    re.sub(r"[_\-%20]+", " ", u.split("?")[0].rstrip("/").split("/")[-1 if not u.endswith(("/file", "/view")) else -2]).replace(".pdf", "").strip()
                docs.append((name, u, "", "pdf", None))
            elif re.search(cfg["follow"], u, re.I) and u not in seen_pages and u not in queue:
                queue.append(u)
    st["pages"][code] = sorted(seen_pages)[-3000:]
    st.setdefault("queue", {})[code] = queue[:2000]
    return docs, bool(queue)


def run():
    reg = registry()
    st = load_json(STATE, {"pages": {}, "docs": {}, "queue": {}})
    have = {v.get("source_url") for v in reg.values()}
    added, tried, more = 0, 0, False
    for code, cfg in REGULATORS.items():
        if time.time() - T0 > MINUTES * 60:
            more = True; break
        docs, left = crawl(code, cfg, st)
        more = more or left
        new = [d for d in docs if d[1] not in st["docs"] and d[1] not in have and not SKIP.search(d[0])]
        print(f"{code}: {len(docs)} documents listed, {len(new)} new")
        for title, url, _, typ, html in new:
            if time.time() - T0 > MINUTES * 60 or tried >= PER_RUN:
                more = True; break
            tried += 1
            try:
                text = html_text(html) if typ == "html" else text_of_pdf(http_get(url, tries=2, timeout=90).content)
            except Exception as e:
                st["docs"][url] = {"failed": str(e)[:80]}; continue
            if len(text.strip()) < 300:
                st["docs"][url] = {"failed": "no text"}; continue
            secs = parse_sections(text)
            if quality(secs) < 2:
                secs = [{"num": "1", "heading": title[:150], "text": re.sub(r"\n{3,}", "\n\n", text.strip())[:60000]}]
            yr = re.search(r"\b(19[6-9]\d|20[0-4]\d)\b", title + " " + url)
            t = re.sub(r"\s+", " ", title).strip(" .-")[:200]
            k = kind_of(t + " " + url)
            lid = slugify(f"{code} {t}")[:110]
            if lid in reg:
                lid = f"{lid}-{sha(url)[:5]}"
            law = {"id": lid, "title": f"{t}" if code.lower() in t.lower() else f"{t} ({code})", "cap": None,
                   "collection": f"{k} ({code})", "jurisdiction": "Federal", "year": int(yr.group()) if yr else None,
                   "status": f"Issued by the {cfg['name']}", "regulator": code, "instrument": k,
                   "sources": [{"name": f"{cfg['name']} website", "url": url}], "text_hash": sha(text), "sections": secs, "parser": 2}
            save_json(LAWS / f"{lid}.json", law)
            (RAW / f"{lid}.txt").write_text(text)
            reg[lid] = {"title": law["title"], "cap": None, "collection": law["collection"], "jurisdiction": "Federal", "year": law["year"],
                        "status": law["status"], "text_hash": law["text_hash"], "sections": len(secs), "origin": f"regulator:{code}",
                        "source_url": url, "regulator": code, "instrument": k}
            st["docs"][url] = {"lid": lid}
            added += 1
            if added % 25 == 0:
                save_registry(reg); save_json(STATE, st)
            time.sleep(0.4)
    st["more"] = more
    save_registry(reg)
    save_json(STATE, st)
    print(f"regulators: +{added} instruments ({tried} documents read); more to fetch: {more}")


if __name__ == "__main__":
    run()
