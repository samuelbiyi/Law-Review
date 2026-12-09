"""Copy the laws, sections, summaries and findings into the Netlify Database that powers Ask the Law,
follows and reports. Provisions the database on first run. Only changed rows are written."""
import hashlib, json, os, sys
import requests
from common import DATA, LAWS, load_json, registry
from pathlib import Path

SITE_ID = os.environ.get("NETLIFY_SITE_ID", "")
TOKEN = os.environ.get("NETLIFY_AUTH_TOKEN", "")
BASE = os.environ.get("SITE_URL", "https://nigerialawcheck.com").rstrip("/")
MIGRATIONS = Path(__file__).resolve().parent.parent / "netlify" / "database" / "migrations"


def connection_string():
    h = {"Authorization": f"Bearer {TOKEN}"}
    u = f"https://api.netlify.com/api/v1/sites/{SITE_ID}/database"
    r = requests.get(u, headers=h, timeout=30)
    if r.status_code == 404:
        r = requests.post(u, headers=h, json={}, timeout=60)
        print("database: created" if r.ok else f"database: could not create ({r.status_code}) {r.text[:200]}")
    if not r.ok:
        print(f"database: not available ({r.status_code}) {r.text[:200]}")
        return None
    return r.json().get("connection_string")


def slug(n):
    import re
    return re.sub(r"[^A-Za-z0-9]+", "-", str(n)).strip("-").lower() or "x"


def main():
    if not (SITE_ID and TOKEN):
        print("sync_db: no Netlify credentials"); return
    cs = connection_string()
    if not cs:
        return
    import psycopg
    with psycopg.connect(cs, autocommit=True) as con, con.cursor() as cur:
        for f in sorted(MIGRATIONS.glob("*.sql")):
            cur.execute(f.read_text())
        reg = registry()
        cur.execute("SELECT law_id, num, h FROM sections")
        have = {(a, b): c for a, b, c in cur.fetchall()}
        laws_rows, sec_rows, keep = [], [], set()
        for lid, v in reg.items():
            law = load_json(LAWS / f"{lid}.json") or {}
            plain = (load_json(DATA / "plain" / f"{lid}.json", {}) or {}).get("sections", {})
            laws_rows.append((lid, v["title"], v.get("year"), str(v.get("status", "")), v.get("jurisdiction", "Federal"), f"{BASE}/laws/{lid}.html"))
            for s in law.get("sections", []):
                if not s.get("text", "").strip():
                    continue
                summ = (plain.get(s["num"]) or {}).get("en", "")
                h = hashlib.sha1((s["text"] + summ + s.get("heading", "")).encode()).hexdigest()[:12]
                keep.add((lid, s["num"]))
                if have.get((lid, s["num"])) != h:
                    sec_rows.append((lid, s["num"], s.get("heading", "")[:500], s["text"][:100000], summ, f"{BASE}/laws/{lid}/{slug(s['num'])}.html", h))
        cur.executemany("""INSERT INTO laws (id, title, year, status, jurisdiction, url) VALUES (%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (id) DO UPDATE SET title=EXCLUDED.title, year=EXCLUDED.year, status=EXCLUDED.status,
                           jurisdiction=EXCLUDED.jurisdiction, url=EXCLUDED.url, updated_at=NOW()""", laws_rows)
        for i in range(0, len(sec_rows), 500):
            cur.executemany("""INSERT INTO sections (law_id, num, heading, text, summary, url, h) VALUES (%s,%s,%s,%s,%s,%s,%s)
                               ON CONFLICT (law_id, num) DO UPDATE SET heading=EXCLUDED.heading, text=EXCLUDED.text,
                               summary=EXCLUDED.summary, url=EXCLUDED.url, h=EXCLUDED.h""", sec_rows[i:i + 500])
        gone = [k for k in have if k not in keep]
        for i in range(0, len(gone), 500):
            cur.executemany("DELETE FROM sections WHERE law_id=%s AND num=%s", gone[i:i + 500])
        cur.execute("DELETE FROM laws WHERE NOT (id = ANY(%s))", (list(reg),))
        F = [f for f in load_json(DATA / "findings.json", []) if f.get("kind", "issue") == "issue" and f["status"] != "rejected" and f["law_id"] in reg]
        cur.execute("DELETE FROM findings")
        cur.executemany("INSERT INTO findings (id, law_id, section, label, what, url, priority) VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                        [(f["id"], f["law_id"], f["section"] or "", (f.get("review") or {}).get("headline") or f["label"],
                          ((f.get("review") or {}).get("what_is_wrong") or f.get("detail") or "")[:1000], f"{BASE}/findings/{f['id']}.html",
                          f["scores"]["urgency"]) for f in F])
        cur.execute("SELECT count(*) FROM reports WHERE status='new'")
        new_reports = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM subscribers WHERE confirmed")
        subs = cur.fetchone()[0]
    print(f"sync_db: {len(laws_rows)} laws, {len(sec_rows)} sections updated, {len(gone)} removed, {len(F)} findings; "
          f"{new_reports} new mistake reports; {subs} confirmed subscribers")


if __name__ == "__main__":
    main()
