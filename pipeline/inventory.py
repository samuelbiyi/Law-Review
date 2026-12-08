"""Master inventory, kept apart from acquired texts. Collects law titles from several independent
listings, reconciles them by normalised title, and records which are acquired.
Sources: our registry, PLAC compendium index, PLAC Acts page, NigeriaLII legislation listing.
Output: data/inventory.json. Runs in GitHub Actions."""
import re, time
from bs4 import BeautifulSoup
from common import DATA, http_get, load_json, save_json, registry
from graph import norm
from jurisdiction import jurisdiction


def leap_items(pages=120):
    """UNEP LEAP mirror of FAOLEX: title, date and PDF per item."""
    out = []
    for n in range(0, pages):
        try:
            soup = BeautifulSoup(http_get(f"https://leap.unep.org/en/countries/ng/national-legislation?page={n}", tries=3).text, "html.parser")
        except Exception as e:
            print("LEAP failed at page", n, e); break
        got = 0
        for a in soup.find_all("a", href=True):
            if not a["href"].lower().endswith(".pdf"):
                continue
            box = a
            for _ in range(4):
                box = box.parent if box.parent else box
                lines = [l.strip() for l in box.get_text("\n").split("\n") if l.strip()]
                titles = [l for l in lines if TITLE.search(l) and ".pdf" not in l.lower() and len(l) > 8]
                if titles:
                    out.append((titles[0], a["href"] if a["href"].startswith("http") else "https://leap.unep.org" + a["href"])); got += 1
                    break
        if not got:
            break
        time.sleep(0.5)
    print("LEAP/FAOLEX", len(out))
    return out

TITLE = re.compile(r"\b(Act|Law|Decree|Code|Constitution|Regulations?|Rules|Order)\b")


def collect(url_tmpl, pages, pick, label):
    out = []
    for n in range(1, pages + 1):
        try:
            soup = BeautifulSoup(http_get(url_tmpl.format(n=n), tries=3).text, "html.parser")
        except Exception as e:
            print(label, "failed at page", n, e); break
        got = [(a.get_text(" ", strip=True), a["href"]) for a in soup.find_all("a", href=True) if pick(a["href"], a.get_text(" ", strip=True))]
        if not got:
            break
        out += got
        time.sleep(0.5)
    print(label, len(out))
    return out


def run():
    reg = registry()
    inv = load_json(DATA / "inventory.json", {"items": {}})
    items = inv["items"]

    def put(title, src, url=None, jur="Federal"):
        t = re.sub(r"\s+", " ", title).strip()
        k = norm(t)
        if len(k) < 4:
            return
        it = items.setdefault(k, {"title": t, "jurisdiction": jur, "sources": {}, "acquired": None})
        it["sources"][src] = url or True

    for lid, v in reg.items():
        put(v["title"], "corpus", lid, v.get("jurisdiction", "Federal"))
        items[norm(v["title"])]["acquired"] = lid
    for t, h in collect("https://www.lawsofnigeria.placng.org/index.php?page={n}", 80,
                        lambda h, t: ("view2.php" in h or h.lower().endswith(".pdf")) and len(t) > 4, "PLAC compendium"):
        put(t, "plac_lfn", h, jurisdiction(t))
    for t, h in collect("https://placng.org/i/acts/?jsf=jet-engine&pagenum={n}", 60,
                        lambda h, t: h.lower().endswith(".pdf"), "PLAC Acts"):
        put(t or h.rsplit("/", 1)[-1].replace("-", " ")[:-4], "plac_acts", h)
    for t, h in collect("https://nigerialii.org/legislation/all?page={n}", 200,
                        lambda h, t: h.startswith("/akn/ng/") and "/judgment/" not in h and TITLE.search(t or ""), "NigeriaLII legislation"):
        put(t, "nigerialii", "https://nigerialii.org" + h)
    for t, h in leap_items():
        put(t, "faolex", h, jurisdiction(t))
    for k, it in items.items():
        if not it["acquired"]:
            hit = next((lid for lid, v in reg.items() if norm(v["title"]) == k), None)
            it["acquired"] = hit
    save_json(DATA / "inventory.json", inv)
    n = len(items); a = sum(1 for i in items.values() if i["acquired"])
    print(f"inventory: {n} distinct titles, {a} acquired, {n - a} not yet acquired")


if __name__ == "__main__":
    run()
