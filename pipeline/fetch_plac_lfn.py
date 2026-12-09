"""PLAC's Laws of Nigeria compendium (LFN 2004, lawsofnigeria.placng.org): 69 index pages linking to
view2.php?sn=N (HTML text) or laws/X.pdf. Fills empty or thin seed texts, adds Acts missing from the
seed, and adds PLAC as a source on every matched law. Runs in GitHub Actions; resumable."""
import re, time
from bs4 import BeautifulSoup
from common import RAW, DATA, LAWS, http_get, load_json, save_json, registry, save_registry, slugify, sha
from parse import parse_sections, commencement_year
from fetch_plac import pdf_text
from graph import norm

BASE = "https://www.lawsofnigeria.placng.org/"
STATE = DATA / "plac_lfn_state.json"


def index():
    items = []
    for page in range(1, 80):
        try:
            soup = BeautifulSoup(http_get(f"{BASE}index.php?page={page}", tries=3).text, "html.parser")
        except Exception as e:
            print("index failed", page, e); break
        got = 0
        for a in soup.find_all("a", href=True):
            h = a["href"]
            if "view2.php?sn=" in h or re.search(r"/laws/[^/]+\.pdf$", h, re.I):
                t = a.get_text(" ", strip=True)
                if len(t) > 4:
                    items.append((t, h if h.startswith("http") else BASE + h.lstrip("/"))); got += 1
        if not got:
            break
        time.sleep(0.5)
    return list(dict.fromkeys(items))


def text_of(url):
    r = http_get(url)
    if url.lower().endswith(".pdf"):
        return pdf_text(r.content)
    soup = BeautifulSoup(r.text, "html.parser")
    for t in soup(["script", "style", "nav", "header", "footer"]):
        t.decompose()
    blocks = sorted(soup.find_all(["div", "article", "td"]), key=lambda d: len(d.get_text(" ", strip=True)), reverse=True)
    best = blocks[0] if blocks else soup
    return best.get_text("\n", strip=True)


def run():
    reg = registry()
    by_norm = {}
    for lid, v in reg.items():
        by_norm.setdefault(norm(v["title"]), lid)
    st = load_json(STATE, {"done": []})
    done = set(st["done"])
    items = index()
    print(len(items), "PLAC compendium entries")
    filled = added = linked = 0
    for title, url in items:
        if url in done:
            continue
        try:
            text = text_of(url)
        except Exception as e:
            print("fetch failed", url, e); continue
        done.add(url)
        secs = parse_sections(text) if len(text) > 800 else []
        src = {"name": "PLAC Laws of Nigeria compendium (LFN 2004)", "url": url}
        lid = by_norm.get(norm(title))
        if lid:
            law = load_json(LAWS / f"{lid}.json")
            if src["url"] not in [s["url"] for s in law["sources"]]:
                law["sources"].insert(0, src); linked += 1
            if len(secs) > max(3, 1.2 * len(law["sections"])):
                law["sections"] = secs; law["text_hash"] = sha(text); filled += 1
                reg[lid]["sections"] = len(secs)
            save_json(LAWS / f"{lid}.json", law)
            (RAW / f"{lid}.txt").write_text(text)
        elif len(secs) >= 2:
            t = re.sub(r"\s+", " ", title).strip().title().replace(" Of ", " of ").replace(" And ", " and ").replace(" The ", " the ")
            lid = slugify(t)
            law = {"id": lid, "title": t, "cap": None, "collection": "LFN 2004", "jurisdiction": "Federal",
                   "year": commencement_year(text), "status": "In force (LFN 2004 text)", "sources": [src],
                   "text_hash": sha(text), "sections": secs}
            save_json(LAWS / f"{lid}.json", law)
            (RAW / f"{lid}.txt").write_text(text)
            reg[lid] = {"title": t, "cap": None, "collection": "LFN 2004", "year": law["year"], "status": law["status"],
                        "text_hash": law["text_hash"], "sections": len(secs), "origin": "plac_lfn"}
            by_norm[norm(t)] = lid; added += 1
        if (filled + added + linked) % 25 == 0:
            st["done"] = sorted(done); save_json(STATE, st); save_registry(reg)
        time.sleep(0.5)
    st["done"] = sorted(done); save_json(STATE, st); save_registry(reg)
    print(f"PLAC LFN: {added} new Acts, {filled} texts filled, {linked} sources linked")


if __name__ == "__main__":
    run()
