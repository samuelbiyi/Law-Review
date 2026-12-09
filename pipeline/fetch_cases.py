"""Judgments from NigeriaLII (Supreme Court NGSC, Court of Appeal NGCA). Runs in GitHub Actions.
Stores metadata and law references only (data/cases.json); judgment text is not committed.
Each run fetches up to CASES_PER_RUN new judgments and resumes next run.
Reference type in v1 is 'cited' (the judgment mentions the Act or section). Whether a court interpreted,
applied or invalidated a provision needs a reading step and is marked separately when done."""
import os, re, time
from bs4 import BeautifulSoup
from common import DATA, http_get, load_json, save_json, registry, sha
from graph import norm

BASE = "https://nigerialii.org"
COURTS = {"NGSC": "Supreme Court of Nigeria", "NGCA": "Court of Appeal of Nigeria", "NGFHC": "Federal High Court of Nigeria",
          "NGHCFCT": "High Court of the FCT", "NGNIC": "National Industrial Court of Nigeria", "NGTAT": "Tax Appeal Tribunal"}
PER_RUN = int(os.environ.get("CASES_PER_RUN", "300"))
STORE = DATA / "cases.json"
ACTREF = re.compile(r"((?:[A-Z][\w'()-]*,?\s+(?:of\s+|and\s+|the\s+)?){1,10}?(?:Act|Decree|Code|Law))(?:,?\s*(?:Cap\.?\s*[\w.]+\s*(?:LFN|Laws of the Federation of Nigeria)?\s*,?\s*)?((?:19|20)\d\d))?")
SECREF = re.compile(r"[Ss]ections?\s+(\d{1,4}[A-Z]?)(?:\s*\(\w+\))*\s+of\s+the\s+((?:[A-Z][\w'()-]*,?\s+(?:of\s+|and\s+|the\s+)?){1,10}?(?:Act|Decree|Code|Law))")
CHALLENGE = re.compile(r"unconstitutional|null and void|inconsistent with the (?:provisions of the )?Constitution|ultra vires", re.I)


def list_links(court, known):
    links = []
    for page in range(1, 2000):
        try:
            html = http_get(f"{BASE}/judgments/{court}/?page={page}&sort=-date", tries=3).text
        except Exception as e:
            print("list failed", court, page, e); break
        found = [a["href"] for a in BeautifulSoup(html, "html.parser").find_all("a", href=True) if a["href"].startswith("/akn/ng/judgment/")]
        found = list(dict.fromkeys(h.split("#")[0] for h in found))
        if not found:
            break
        new = [h for h in found if sha(h) not in known and h not in links]
        links += new
        if len(links) >= PER_RUN:
            break
        time.sleep(1)
    return links[:PER_RUN]


def parse_case(href):
    html = http_get(BASE + href).text
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.find("h1").get_text(" ", strip=True) if soup.find("h1") else href)
    meta_text = soup.get_text(" ", strip=True)[:3000]
    cit = re.search(r"\[\d{4}\]\s+NG(?:SC|CA)\s+\d+", meta_text)
    date = re.search(r"/eng@(\d{4}-\d{2}-\d{2})", href)
    body = max((d for d in soup.find_all(["div", "article"]) if len(d.get_text(" ", strip=True)) > 2000),
               key=lambda d: len(d.find_all("p")), default=soup.body)
    text = body.get_text("\n", strip=True) if body else ""
    return title, (cit.group(0) if cit else ""), (date.group(1) if date else ""), text


def link_refs(text, by_norm):
    acts, secs, chal = {}, {}, set()
    for m in ACTREF.finditer(text):
        hit = by_norm.get(norm(m.group(1)))
        if hit:
            acts[hit[0]] = acts.get(hit[0], 0) + 1
            if CHALLENGE.search(text[m.start():m.end() + 160]):
                chal.add(hit[0])
    for m in SECREF.finditer(text):
        hit = by_norm.get(norm(m.group(2)))
        if hit:
            k = f"{hit[0]}|{m.group(1)}"
            if k not in secs:
                a = max(0, m.start() - 160)
                secs[k] = re.sub(r"\s+", " ", text[a:m.end() + 160]).strip()
    return acts, secs, sorted(chal)


def run():
    reg = registry()
    by_norm = {}
    for lid, v in reg.items():
        if "amend" not in v["title"].lower():
            by_norm.setdefault(norm(v["title"]), [lid])
    store = load_json(STORE, {"cases": {}})
    known = set(store["cases"])
    added = 0
    store["more"] = False
    for court, cname in COURTS.items():
        links = list_links(court, known)
        if len(links) >= PER_RUN:
            store["more"] = True
        for href in links:
            try:
                title, cit, dt, text = parse_case(href)
            except Exception as e:
                print("case failed", href, e); continue
            acts, secs, chal = link_refs(text, by_norm)
            cid = sha(href)
            store["cases"][cid] = {"id": cid, "title": title, "citation": cit, "court": cname, "date": dt,
                                   "url": BASE + href, "acts": acts, "sections": secs, "possible_challenge": chal,
                                   "chars": len(text), "reference_type": "cited", "method": "rule-based"}
            known.add(cid); added += 1
            if added % 25 == 0:
                save_json(STORE, store)
            time.sleep(1)
    save_json(STORE, store)
    print(f"cases: +{added}, total {len(store['cases'])}")


if __name__ == "__main__":
    run()
