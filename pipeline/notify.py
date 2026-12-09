"""Email alerts to people who follow a law or section: new issues found, news alerts about its use,
amendments. One digest per person per run; each item is sent once. Needs RESEND_API_KEY and a verified
sending domain (MAIL_FROM). Items already known when someone subscribed are not sent."""
import json, os, re
from datetime import datetime, timezone
import requests
from common import DATA, load_json, save_json, registry
from sync_db import connection_string, BASE



def items_by_law(reg):
    out = {}
    for f in load_json(DATA / "findings.json", []):
        if f.get("kind", "issue") == "issue" and f["status"] in ("r1_confirmed", "cross_checked", "verified"):
            for lid, sec in ((f["law_id"], f["section"]), (f.get("other_law"), f.get("other_section"))):
                if lid:
                    out.setdefault(lid, []).append((f"f:{f['id']}", sec or "", (f.get("review") or {}).get("headline") or f["label"], f"{BASE}/findings/{f['id']}.html", "New issue found"))
    for a in load_json(DATA / "news.json", {"articles": {}})["articles"].values():
        rv = a.get("review") or {}
        if rv.get("assessment") in ("problematic", "questionable", "appropriate"):
            secs = rv.get("sections") or [a.get("section") or ""]
            for sec in secs or [""]:
                out.setdefault(a["law_id"], []).append((f"n:{a['id']}", sec or "", f"{a['headline']} ({rv['assessment']} use)", a["url"], "In the news"))
    for lid, v in load_json(DATA / "versions.json", {"laws": {}})["laws"].items():
        for ev in v.get("events", []):
            if ev.get("type") == "amendment":
                out.setdefault(lid, []).append((f"a:{lid}:{ev.get('by_law')}", "", ev["label"], f"{BASE}/laws/{lid}.html#history", "Amended"))
    return out


def main():
    key, sender = os.environ.get("RESEND_API_KEY"), os.environ.get("MAIL_FROM")
    reg = registry()
    items = items_by_law(reg)
    cs = connection_string()
    if not cs:
        return
    import psycopg
    sent = 0
    with psycopg.connect(cs, autocommit=True) as con, con.cursor() as cur:
        cur.execute("SELECT count(*) FROM alert_items")
        first_run = cur.fetchone()[0] == 0
        all_ids = sorted({iid for lst in items.values() for iid, *_ in lst})
        for i in range(0, len(all_ids), 1000):  # first sighting of each item; on the very first run, treat everything as old
            cur.executemany("INSERT INTO alert_items (item, first_seen) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                            [(x, "1970-01-01T00:00:00+00:00" if first_run else datetime.now(timezone.utc)) for x in all_ids[i:i + 1000]])
        cur.execute("SELECT item, first_seen FROM alert_items")
        ledger = dict(cur.fetchall())
        epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
        cur.execute("""SELECT s.id, s.email, s.token, f.law_id, f.section, f.created_at FROM subscribers s JOIN follows f ON f.subscriber_id = s.id WHERE s.confirmed""")
        by_sub = {}
        for sid, email, tok, lid, sec, created in cur.fetchall():
            by_sub.setdefault((sid, email, tok), []).append((lid, sec, created))
        for (sid, email, tok), follows in by_sub.items():
            cur.execute("SELECT item FROM alerts_sent WHERE subscriber_id=%s", (sid,))
            done = {r[0] for r in cur.fetchall()}
            digest = []
            for lid, sec, created in follows:
                for iid, isec, title, url, kind in items.get(lid, []):
                    if iid in done or (sec and isec != sec) or ledger.get(iid, epoch) <= created:
                        continue
                    digest.append((iid, reg.get(lid, {}).get("title", lid), kind, title, url))
            if not digest:
                continue
            if not (key and sender):
                print(f"notify: {len(digest)} alerts waiting for subscriber {sid}; email sending not configured"); continue
            rows = "".join(f'<tr><td style="padding:8px 0;border-bottom:1px solid #eee"><div style="color:#007345;font-size:12px">{k} · {lt}</div><a href="{u}">{t}</a></td></tr>' for _, lt, k, t, u in digest[:30])
            html = (f'<div style="font:15px/1.5 -apple-system,Segoe UI,sans-serif;max-width:560px"><h2 style="font-size:18px">Updates on the laws you follow</h2><table width="100%">{rows}</table>'
                    f'<p style="color:#777;font-size:12px"><a href="{BASE}/api/confirm?t={tok}&stop=1">Unsubscribe</a> · Nigeria Law Check · Not legal advice.</p></div>')
            r = requests.post("https://api.resend.com/emails", headers={"Authorization": f"Bearer {key}"},
                              json={"from": sender, "to": [email], "subject": f"{len(digest)} update{'s' if len(digest) != 1 else ''} on laws you follow", "html": html}, timeout=30)
            if r.ok:
                cur.executemany("INSERT INTO alerts_sent (subscriber_id, item) VALUES (%s,%s) ON CONFLICT DO NOTHING", [(sid, d[0]) for d in digest])
                sent += 1
            else:
                print("notify: send failed", r.status_code, r.text[:120])
    print(f"notify: {sent} digests sent")


if __name__ == "__main__":
    main()
