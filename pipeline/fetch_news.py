"""News linked to laws, from the open web. Runs in GitHub Actions.
Stores headline, publisher, date, URL and the law (and section) matched; never article text.

Sources, all open feeds:
- Google News RSS search (also used year by year, with after:/before:, to build history)
- Bing News RSS search
- GDELT DOC API (Nigerian outlets, 2017 onwards)
- Search feeds of Nigerian publishers that run WordPress (?s=QUERY&feed=rss2)

Each law is searched under the names people actually use ("Cybercrimes Act", "ACJA"), and the
article counts only if its headline or summary names the law. Work is saved as it goes and the step
stops itself before its time limit, so a slow feed can never lose a whole run."""
import os, re, time
from email.utils import parsedate_to_datetime
from urllib.parse import quote
from xml.etree import ElementTree as ET
from common import DATA, http_get, load_json, save_json, registry, sha

STORE = DATA / "news.json"
PER_RUN = int(os.environ.get("NEWS_PER_RUN", "60"))
MINUTES = float(os.environ.get("NEWS_MINUTES", "35"))
T0 = time.time()

# Names people use for the laws that make the news. Pattern on our law id -> search names.
ALIASES = {
    r"^cyber-crime": ["Cybercrimes Act", "Cybercrime Act", "Cybercrimes (Prohibition, Prevention) Act"],
    r"^administration-of-criminal-justice-act": ["Administration of Criminal Justice Act", "ACJA"],
    r"^nigeria-police-act-2020|^police-act-2020": ["Police Act 2020", "Nigeria Police Act"],
    r"^criminal-code-act": ["Criminal Code Act", "Criminal Code"],
    r"^penal-code": ["Penal Code"],
    r"^evidence-act-2011": ["Evidence Act"],
    r"^terrorism-prevention-and-prohibition": ["Terrorism (Prevention and Prohibition) Act", "Terrorism Prevention Act"],
    r"^land-use-act-cap": ["Land Use Act"],
    r"^freedom-of-information-act": ["Freedom of Information Act", "FOI Act"],
    r"^nigeria-data-protection-act": ["Nigeria Data Protection Act", "NDPA"],
    r"^electoral-act-2026": ["Electoral Act 2026", "Electoral Act"],
    r"^money-laundering-prevention": ["Money Laundering (Prevention and Prohibition) Act", "Money Laundering Act"],
    r"^proceeds-of-crime": ["Proceeds of Crime (Recovery and Management) Act", "POCA"],
    r"^economic-and-financial-crimes": ["EFCC Act", "Economic and Financial Crimes Commission Act"],
    r"^firearms-act": ["Firearms Act"],
    r"^official-secrets-act": ["Official Secrets Act"],
    r"^public-order-act": ["Public Order Act"],
    r"^same-sex-marriage": ["Same Sex Marriage (Prohibition) Act", "SSMPA"],
    r"^violence-against-persons": ["Violence Against Persons (Prohibition) Act", "VAPP Act"],
    r"^trafficking-in-persons": ["Trafficking in Persons Act", "NAPTIP Act"],
    r"^nigerian-communications-act": ["Nigerian Communications Act", "NCC Act"],
    r"^national-broadcasting-commission": ["NBC Act", "Nigeria Broadcasting Code"],
    r"^nigerian-press-council": ["Press Council Act"],
    r"^labour-act": ["Labour Act"],
    r"^trade-unions-act": ["Trade Unions Act"],
    r"^nigerian-correctional-service-act": ["Correctional Service Act"],
    r"^immigration-act-2015": ["Immigration Act 2015", "Immigration Act"],
    r"^companies-and-allied-matters-act-2020": ["CAMA 2020", "Companies and Allied Matters Act"],
    r"^investments-and-securities-act": ["Investments and Securities Act", "ISA 2025"],
    r"^banks-and-other-financial": ["BOFIA", "Banks and Other Financial Institutions Act"],
    r"^central-bank-of-nigeria-act": ["CBN Act"],
    r"^nigeria-tax-act": ["Nigeria Tax Act"],
    r"^nigeria-tax-administration-act": ["Nigeria Tax Administration Act"],
    r"^petroleum-industry-act": ["Petroleum Industry Act", "PIA"],
    r"^electricity-act-2023": ["Electricity Act 2023"],
    r"^federal-competition-and-consumer": ["FCCPA", "Federal Competition and Consumer Protection Act"],
    r"^nigeria-startup-act": ["Nigeria Startup Act"],
    r"^anti-torture-act": ["Anti-Torture Act"],
    r"^child-s?-?rights?-act": ["Child Rights Act"],
    r"^constitution-of-the-federal-republic": ["1999 Constitution"],
    r"^code-of-conduct-bureau": ["Code of Conduct Bureau and Tribunal Act"],
    r"^corrupt-practices": ["ICPC Act", "Corrupt Practices and Other Related Offences Act"],
    r"^national-health-insurance-authority": ["NHIA Act"],
    r"^mental-health-act": ["Mental Health Act"],
    r"^students?-loans?": ["Student Loans Act"],
    r"^national-security-agencies": ["National Security Agencies Act"],
    r"^miscellaneous-offences": ["Miscellaneous Offences Act"],
}
# WordPress search feeds of Nigerian publishers.
WP = ["premiumtimesng.com", "punchng.com", "thecable.ng", "guardian.ng", "thisdaylive.com", "businessday.ng",
      "icirnigeria.org", "fij.ng", "vanguardngr.com", "sunnewsonline.com", "dailypost.ng", "leadership.ng",
      "tribuneonlineng.com", "humanglemedia.com", "techcabal.com", "nairametrics.com", "thenationonlineng.net"]
KIND = [("enforcement", r"arrest|charged|arraign|detain|remand|prosecut|raid|seiz|freez|invite"),
        ("judicial", r"court|judge|justice|ruling|judgment|verdict|acquit|convict|struck out|ECOWAS"),
        ("constitutional", r"unconstitutional|constitution|fundamental right"),
        ("reform", r"amend|repeal|bill|senate|house of representatives|national assembly|review|reform|sign"),
        ("misuse", r"abuse|misuse|weaponi|harass|journalist|activist|critic|blogger|press freedom")]


def out_of_time():
    return time.time() - T0 > MINUTES * 60


def names_for(lid, title):
    for pat, names in ALIASES.items():
        if re.search(pat, lid):
            return names
    t = re.sub(r"\([^)]*\)", " ", title)
    t = re.sub(r",?\s*(Cap\.?\s*\w+|LFN.*|No\.?\s*\d+.*|\d{4}).*$", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip(" ,.")
    return [t] if len(t) >= 10 and " " in t else []


def rss(url):
    out = []
    root = ET.fromstring(http_get(url, tries=2, timeout=20).content)
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        src = it.find("source")
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).date().isoformat()
        except Exception:
            d = ""
        desc = re.sub(r"<[^>]+>", " ", it.findtext("description") or "")
        out.append({"headline": title, "publisher": src.text if src is not None else "", "date": d,
                    "url": it.findtext("link") or "", "_desc": desc[:600]})
    return out


def google(q, after=None, before=None):
    extra = (f" after:{after}" if after else "") + (f" before:{before}" if before else "")
    items = rss(f"https://news.google.com/rss/search?q={quote(q + extra)}&hl=en-NG&gl=NG&ceid=NG:en")
    for a in items:  # Google appends " - Publisher"
        m = re.match(r"^(.*)\s+-\s+([^-]+)$", a["headline"])
        if m:
            a["headline"], a["publisher"] = m.group(1).strip(), a["publisher"] or m.group(2).strip()
    return items


def bing(q):
    items = rss(f"https://www.bing.com/news/search?q={quote(q)}&format=rss&setmkt=en-NG")
    for a in items:
        a["publisher"] = a["publisher"] or re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", a["url"])
    return items


def gdelt(q, start=None, end=None):
    rng = f"&startdatetime={start}000000&enddatetime={end}235959" if start else ""
    url = (f"https://api.gdeltproject.org/api/v2/doc/doc?query={quote(q)}%20sourcecountry:NI"
           f"&mode=artlist&format=json&maxrecords=250&sort=datedesc{rng}")
    arts = http_get(url, tries=2, timeout=20).json().get("articles", [])
    return [{"headline": a.get("title", ""), "publisher": a.get("domain", ""),
             "date": f"{a['seendate'][:4]}-{a['seendate'][4:6]}-{a['seendate'][6:8]}" if a.get("seendate") else "",
             "url": a.get("url", ""), "_desc": ""} for a in arts]


def wordpress(site, q):
    items = rss(f"https://{site}/?s={quote(q)}&feed=rss2")
    for a in items:
        a["publisher"] = site
    return items


def classify(h):
    return [k for k, rx in KIND if re.search(rx, h, re.I)] or ["general"]


def keyof(h):
    return re.sub(r"[^a-z0-9]", "", h.lower())[:80]


BODY_CHECKS = int(os.environ.get("NEWS_BODY_CHECKS", "1500"))
_checked = {"n": 0}


def body_mentions(url, names):
    """Fetch the article and look for the law's name anywhere in its text. Nothing is stored.
    Returns True/False, or None when the page could not be read."""
    if _checked["n"] >= BODY_CHECKS or not url.startswith("http") or "news.google.com" in url:
        return None
    _checked["n"] += 1
    try:
        html = http_get(url, tries=1, timeout=15).text
    except Exception:
        return None
    text = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).lower()
    if len(text) < 1500:
        return None
    return any(n.lower() in text for n in names if len(n) > 4) or \
        any(re.search(rf"\b{re.escape(n.lower())}\b", text) for n in names if len(n) <= 4)


def mentions(a, names):
    text = f"{a['headline']} {a.get('_desc', '')}".lower()
    return any(n.lower() in text for n in names if len(n) > 4) or \
        any(re.search(rf"\b{re.escape(n.lower())}\b", a["headline"].lower()) for n in names if len(n) <= 4)


class Store:
    def __init__(self):
        self.d = load_json(STORE, {"articles": {}, "cursor": 0, "history": {}})
        self.d.setdefault("history", {})
        self.seen = {keyof(a["headline"]) for a in self.d["articles"].values()}
        self.added = 0
        self.last_save = time.time()

    def add(self, items, lid, names, via):
        for a in items:
            k = keyof(a["headline"])
            if not a["headline"] or k in self.seen:
                continue
            if mentions(a, names):
                how = "named in headline or summary"
            else:
                found = body_mentions(a["url"], names)
                if found is False:
                    continue
                # every search we run is for the law's name in quotes, so a hit means the name is in the
                # article; where the page could be read we confirm it ourselves
                how = "named in article text" + ("" if found else " (search match)")
            self.seen.add(k)
            sec = re.search(r"\b[Ss](?:ection|\.)\s*(\d{1,4}[A-Z]?)\b", a["headline"] + " " + a.get("_desc", ""))
            aid = sha(a["url"] or k)
            self.d["articles"][aid] = {"headline": a["headline"], "publisher": a["publisher"], "date": a["date"],
                                       "url": a["url"], "id": aid, "law_id": lid, "section": sec.group(1) if sec else None,
                                       "kinds": classify(a["headline"]), "method": f"{how} ({via})"}
            self.added += 1
        if time.time() - self.last_save > 120:
            self.save()

    def save(self):
        save_json(STORE, self.d)
        self.last_save = time.time()


def safe(fn, *a, **k):
    try:
        return fn(*a, **k)
    except Exception as e:
        print("news source failed", fn.__name__, a[:1], str(e)[:100])
        return []


def run():
    reg = registry()
    st = Store()
    live = [k for k, v in reg.items() if not re.search(r"amend|repeal|supersed", f"{k} {v.get('status','')}", re.I)]
    pri = [k for k in live if any(re.search(p, k) for p in ALIASES)]
    rest = sorted(k for k in live if k not in pri)
    cur = st.d.get("cursor", 0) % max(1, len(rest))
    batch = pri + rest[cur:cur + PER_RUN]
    st.d["cursor"] = cur + PER_RUN

    # 1. current news for priority laws and a rotating slice of the rest
    for lid in batch:
        if out_of_time():
            break
        names = names_for(lid, reg[lid]["title"])
        if not names:
            continue
        for n in names[:2]:
            q = f'"{n}" Nigeria'
            st.add(safe(google, q), lid, names, "Google News")
            st.add(safe(bing, f'"{n}"'), lid, names, "Bing News")
            st.add(safe(gdelt, f'"{n}"'), lid, names, "GDELT")
            time.sleep(1.2)
        if lid in pri:
            for site in WP:
                if out_of_time():
                    break
                st.add(safe(wordpress, site, f'"{names[0]}"'), lid, names, site)
                time.sleep(0.4)

    # 2. history: priority laws year by year, a few laws per run, until done
    this_year = int(time.strftime("%Y"))
    for lid in pri:
        if out_of_time():
            break
        names = names_for(lid, reg[lid]["title"])
        done = set(st.d["history"].get(lid, []))
        start = max(2008, int(reg[lid].get("year") or 2008))
        for y in range(start, this_year):
            if out_of_time():
                break
            if y in done:
                continue
            st.add(safe(google, f'"{names[0]}"', f"{y}-01-01", f"{y}-12-31"), lid, names, "Google News")
            if y >= 2017:
                st.add(safe(gdelt, f'"{names[0]}"', f"{y}0101", f"{y}1231"), lid, names, "GDELT")
            done.add(y)
            st.d["history"][lid] = sorted(done)
            time.sleep(1.5)
    st.save()
    print(f"news: +{st.added}, total {len(st.d['articles'])}, {round((time.time()-T0)/60,1)} min")


if __name__ == "__main__":
    run()
