"""News linked to laws. Runs in GitHub Actions. Stores headline, publisher, date, URL and the law matched;
never article text. Sources: Google News RSS search and the GDELT DOC API (both open).
Each run queries NEWS_PER_RUN laws, priority laws first, then a rotation through the rest, so history
accumulates daily. Articles are de-duplicated by normalised headline."""
import os, re, time
from email.utils import parsedate_to_datetime
from urllib.parse import quote
from xml.etree import ElementTree as ET
from common import DATA, http_get, load_json, save_json, registry, sha

STORE = DATA / "news.json"
PER_RUN = int(os.environ.get("NEWS_PER_RUN", "40"))
PRIORITY = ["criminal code", "penal code", "police", "land use", "cybercrime", "evidence", "administration of criminal justice",
            "economic and financial crimes", "money laundering", "companies and allied", "freedom of information", "data protection",
            "investments and securities", "banks and other financial", "electoral", "firearms", "official secrets", "public order",
            "terrorism", "trade union", "labour", "nigerian communications", "national broadcasting", "customs and excise"]
KIND = [("enforcement", r"arrest|charged|arraign|detain|remand|prosecut|raid|seiz|freez"),
        ("judicial", r"court|judge|justice|ruling|judgment|verdict|acquit|convict|struck out"),
        ("constitutional", r"unconstitutional|constitution|fundamental right"),
        ("reform", r"amend|repeal|bill|senate|house of representatives|national assembly|review|reform"),
        ("misuse", r"abuse|misuse|weaponi|harass|journalist|activist|critic")]


def short_title(t):
    t = re.sub(r"\s*\((?:establishment|etc\.?|registration,? etc\.?)\)\s*", " ", t, flags=re.I)
    return re.sub(r"\s+(?:Cap\.?.*|LFN.*|\d{4})$", "", t).strip()


def google(q):
    url = f"https://news.google.com/rss/search?q={quote(q)}&hl=en-NG&gl=NG&ceid=NG:en"
    out = []
    root = ET.fromstring(http_get(url, tries=3).content)
    for it in root.iter("item"):
        title = it.findtext("title") or ""
        src = it.find("source")
        pub = src.text if src is not None else ""
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
        except Exception:
            d = ""
        out.append({"headline": re.sub(r"\s+-\s+[^-]+$", "", title).strip(), "publisher": pub, "date": d, "url": it.findtext("link") or ""})
    return out


def gdelt(q):
    url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={quote(q)}%20sourcecountry:NI&mode=artlist&format=json&maxrecords=75&sort=datedesc"
    try:
        arts = http_get(url, tries=2).json().get("articles", [])
    except Exception:
        return []
    return [{"headline": a.get("title", ""), "publisher": a.get("domain", ""), "date": (a.get("seendate", "")[:8] and f"{a['seendate'][:4]}-{a['seendate'][4:6]}-{a['seendate'][6:8]}"),
             "url": a.get("url", "")} for a in arts]


def classify(h):
    return [k for k, rx in KIND if re.search(rx, h, re.I)] or ["general"]


def run():
    reg = registry()
    store = load_json(STORE, {"articles": {}, "cursor": 0})
    ids = sorted(k for k, v in reg.items() if "amend" not in v["title"].lower() and not str(v.get("status", "")).startswith("superseded"))
    pri = [k for k in ids if any(p in reg[k]["title"].lower() for p in PRIORITY)]
    rest = [k for k in ids if k not in pri]
    cur = store.get("cursor", 0) % max(1, len(rest))
    batch = pri + rest[cur:cur + max(0, PER_RUN - len(pri))]
    store["cursor"] = cur + max(0, PER_RUN - len(pri))
    seen = {re.sub(r"[^a-z]", "", a["headline"].lower())[:80] for a in store["articles"].values()}
    added = 0
    for lid in batch:
        name = short_title(reg[lid]["title"])
        if len(name) < 6:
            continue
        q = f'"{name}"'
        items = []
        for fn in (google, gdelt):
            try:
                items += fn(q)
            except Exception as e:
                print("news source failed", fn.__name__, name, e)
            time.sleep(1.5)
        for a in items:
            key = re.sub(r"[^a-z]", "", a["headline"].lower())[:80]
            if not a["headline"] or key in seen:
                continue
            if name.lower().split(" act")[0][:25] not in a["headline"].lower() and "act" in name.lower():
                # headline must name the law itself to count as linked
                continue
            seen.add(key)
            sec = re.search(r"[Ss]ection\s+(\d{1,4}[A-Z]?)", a["headline"])
            aid = sha(a["url"] or key)
            store["articles"][aid] = {**a, "id": aid, "law_id": lid, "section": sec.group(1) if sec else None,
                                      "kinds": classify(a["headline"]), "method": "headline match"}
            added += 1
    save_json(STORE, store)
    print(f"news: +{added}, total {len(store['articles'])}")


if __name__ == "__main__":
    run()
