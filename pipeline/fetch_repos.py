"""More public sources of official texts:
- data/priority_acts.json: major Acts we lacked, with public copies of the gazetted text;
- National Repository of Nigeria (National Library, DSpace 7): Gazettes & Circulars, Federal Government collection;
- Nigeria Governors' Forum repository (DSpace, OAI-PMH).
Each new text is parsed and added unless we already hold the same law. Runs in GitHub Actions."""
import os, re, time
from xml.etree import ElementTree as ET
from common import RAW, DATA, LAWS, http_get, load_json, save_json, registry, save_registry, slugify, sha
from parse import parse_sections, commencement_year, quality
from fetch_plac import pdf_text
from jurisdiction import jurisdiction

STATE = DATA / "repos_state.json"
PER_RUN = int(os.environ.get("REPOS_PER_RUN", "120"))
MINUTES = float(os.environ.get("REPOS_MINUTES", "70"))
T0 = time.time()
LAWLIKE = re.compile(r"\b(Act|Law|Decree|Edict|Constitution|Regulations?|Order|Rules)\b(,?\s*\d{4})?", re.I)
NLN = "https://nigeriareposit.nln.gov.ng/server/api"
NLN_SCOPES = ["246c6469-f257-4c57-8859-72d9002f2919"]   # Gazettes & Circulars > Federal Government of Nigeria
NGF_OAI = ["https://ngfrepository.org.ng:8443/oai/request", "http://ngfrepository.org.ng:8080/oai/request"]


def base(t):
    t = re.sub(r"\([^)]*\)|\b(cap|lfn|no|of|the|act|law|and|etc)\b|\d+", " ", t.lower())
    return re.sub(r"[^a-z]", "", t)


def held(reg):
    return {base(v.get("title", k)) + str(v.get("year") or "") for k, v in reg.items()} | {base(v.get("title", k)) for k, v in reg.items()}


def add_law(reg, title, url, text, source_name, year=None):
    secs = parse_sections(text)
    if quality(secs) < 3:
        return None
    jur = jurisdiction(title)
    lid = slugify(title)
    if lid in reg:
        lid = f"{lid}-{sha(url)[:5]}"
    yr = year or (int(m.group()) if (m := re.search(r"\b(1[89]\d\d|20[0-4]\d)\b", title)) else commencement_year(text))
    law = {"id": lid, "title": title, "cap": None, "collection": "Federal Act" if jur == "Federal" else "State law",
           "jurisdiction": jur, "year": yr, "status": "Status not verified",
           "sources": [{"name": source_name, "url": url}], "text_hash": sha(text), "sections": secs, "parser": 2}
    save_json(LAWS / f"{lid}.json", law)
    (RAW / f"{lid}.txt").write_text(text)
    reg[lid] = {"title": title, "cap": None, "collection": law["collection"], "jurisdiction": jur, "year": yr,
                "status": law["status"], "text_hash": law["text_hash"], "sections": len(secs), "origin": source_name, "source_url": url}
    return lid


def priority(reg, st):
    lst = load_json(DATA / "priority_acts.json", {"acts": []})["acts"]
    have = held(reg)
    got = 0
    for a in lst:
        if base(a["title"]) + str(a.get("year", "")) in have or a["title"] in st["priority_done"]:
            continue
        for url in a["urls"]:
            try:
                text = pdf_text(http_get(url, tries=3, timeout=90).content)
            except Exception as e:
                print("priority fetch failed", url, str(e)[:100]); continue
            lid = add_law(reg, a["title"], url, text, "Official text (public copy)", a.get("year"))
            if lid:
                st["priority_done"].append(a["title"]); got += 1
                print("priority act added:", a["title"], len(load_json(LAWS / f"{lid}.json")["sections"]), "sections")
                break
            print("priority text did not parse:", url)
    return got


def nln_items():
    """DSpace 7 REST: items in the federal gazette collection, plus a repository-wide search for Acts."""
    queries = [("scope", s) for s in NLN_SCOPES] + [("query", q) for q in ("Act", "Decree", "Law")]
    for kind, val in queries:
        page = 0
        while page < 60:
            url = f"{NLN}/discover/search/objects?dsoType=ITEM&size=100&page={page}&{kind}={val}"
            try:
                j = http_get(url, tries=2, timeout=40).json()
            except Exception as e:
                print("nln list failed", kind, val, page, str(e)[:100]); break
            objs = j.get("_embedded", {}).get("searchResult", {}).get("_embedded", {}).get("objects", [])
            if not objs:
                break
            for o in objs:
                it = o.get("_embedded", {}).get("indexableObject", {})
                yield it.get("uuid"), it.get("name") or ""
            page += 1


def nln_pdf(uuid):
    b = http_get(f"{NLN}/core/items/{uuid}/bundles", tries=2, timeout=40).json()
    for bundle in b.get("_embedded", {}).get("bundles", []):
        if bundle.get("name") != "ORIGINAL":
            continue
        bs = http_get(bundle["_links"]["bitstreams"]["href"], tries=2, timeout=40).json()
        for x in bs.get("_embedded", {}).get("bitstreams", []):
            if x.get("name", "").lower().endswith(".pdf"):
                return f"https://nigeriareposit.nln.gov.ng/bitstreams/{x['uuid']}/download", x["_links"]["content"]["href"]
    return None, None


def ngf_items():
    """OAI-PMH ORE records carry the PDF links."""
    ns = {"oai": "http://www.openarchives.org/OAI/2.0/", "atom": "http://www.w3.org/2005/Atom"}
    for ep in NGF_OAI:
        token, pages = None, 0
        while pages < 80:
            url = f"{ep}?verb=ListRecords&" + (f"resumptionToken={token}" if token else "metadataPrefix=ore")
            try:
                root = ET.fromstring(http_get(url, tries=2, timeout=60).content)
            except Exception as e:
                print("ngf oai failed", ep, str(e)[:100]); break
            for rec in root.iter("{http://www.openarchives.org/OAI/2.0/}record"):
                title = next((t.text for t in rec.iter("{http://www.w3.org/2005/Atom}title") if t.text), "")
                pdfs = [l.get("href") for l in rec.iter("{http://www.w3.org/2005/Atom}link")
                        if (l.get("href") or "").lower().split("?")[0].endswith(".pdf")]
                if pdfs:
                    yield title, pdfs[0]
            t = root.find(".//oai:resumptionToken", ns)
            token = t.text if t is not None and t.text else None
            pages += 1
            if not token:
                break
        if pages:
            return


NASS = "https://nass.gov.ng/documents/download/{}"
NASS_TOP = int(os.environ.get("NASS_TOP", "11400"))


def nass_items(st, budget):
    """National Assembly documents are numbered; walk the numbers down from the newest, reading only
    each file's name from the response headers, and keep the ones that are Acts (not Bills)."""
    import requests
    cur = st.get("nass_cursor", NASS_TOP)
    tried = 0
    while cur > 0 and tried < budget and time.time() - T0 < MINUTES * 60:
        url = NASS.format(cur)
        cur -= 1; tried += 1
        try:
            r = requests.get(url, stream=True, timeout=20, headers={"User-Agent": "NigeriaLawAudit/0.1 (research; contact via repo)"})
            cd = r.headers.get("content-disposition", "")
            r.close()
        except Exception:
            continue
        m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)', cd)
        name = re.sub(r"[_-]+", " ", m.group(1)) if m else ""
        if name and re.search(r"\bact\b", name, re.I) and not re.search(r"\bbill\b", name, re.I):
            yield re.sub(r"\.pdf$", "", name, flags=re.I).strip(), url
    st["nass_cursor"] = cur
    st["nass_done"] = cur <= 0


def run():
    reg = registry()
    st = load_json(STATE, {"seen": [], "priority_done": []})
    seen = set(st["seen"])
    got = priority(reg, st)
    have = held(reg)
    n = 0
    def consider(title, fetch_url, show_url, src):
        nonlocal got, n
        key = sha(show_url)
        if key in seen or not LAWLIKE.search(title) or re.search(r"\bbill\b", title, re.I):
            return
        seen.add(key)
        yr = re.search(r"\b(1[89]\d\d|20[0-4]\d)\b", title)
        if base(title) + (yr.group() if yr else "") in have or (not yr and base(title) in have):
            return
        n += 1
        try:
            text = pdf_text(http_get(fetch_url, tries=2, timeout=90).content)
        except Exception as e:
            print("repo fetch failed", show_url, str(e)[:80]); return
        title_clean = re.sub(r"\s+", " ", re.sub(r"\.pdf$", "", title, flags=re.I)).strip()
        if add_law(reg, title_clean, show_url, text, src):
            got += 1; have.add(base(title_clean))
    capped = False
    try:
        for uuid, title in nln_items():
            if time.time() - T0 > MINUTES * 60 / 2 or n >= PER_RUN:
                capped = True
                break
            if not uuid or sha(uuid) in seen or not LAWLIKE.search(title):
                continue
            try:
                show, content = nln_pdf(uuid)
            except Exception as e:
                print("nln item failed", uuid, str(e)[:80]); continue
            if show:
                consider(title, content, show, "National Repository of Nigeria (National Library)")
            seen.add(sha(uuid))
        for title, pdf in ngf_items():
            if time.time() - T0 > MINUTES * 60 or n >= 2 * PER_RUN:
                capped = True
                break
            consider(title, pdf, pdf, "Nigeria Governors' Forum repository")
        for title, url in nass_items(st, int(os.environ.get("NASS_PER_RUN", "3000"))):
            consider(title, url, url, "National Assembly of Nigeria")
        if not st.get("nass_done"):
            capped = True
    finally:
        st["more"] = capped
        st["seen"] = sorted(seen)
        save_json(STATE, st)
        save_registry(reg)
    print(f"repositories: +{got} laws ({n} texts tried)")


if __name__ == "__main__":
    run()
