"""Generate the static site into site/."""
import json, re, shutil
from collections import Counter, defaultdict
from datetime import date
from html import escape as e
from common import DATA, LAWS, SITE, load_json, registry
from checks import CATS

NAME = "Nigeria Law Audit"
TODAY = date.today().strftime("%-d %b %Y")
LIVE = ("verified", "r1_confirmed", "disputed", "candidate")
BADGE = {"verified": ("Verified", "ok"), "r1_confirmed": ("Awaiting second reader", "mid"),
         "disputed": ("Disputed by second reader", "warn"), "candidate": ("Detected, awaiting review", "dim")}

CSS = """
:root{--ink:#14181c;--mut:#5b6670;--line:#e3e6e8;--bg:#fbfbf9;--card:#fff;--acc:#0b6e4f;--hi:#b42318;--mid:#b54708;--ok:#067647}
@media(prefers-color-scheme:dark){:root{--ink:#eceff1;--mut:#9aa5ad;--line:#2a3036;--bg:#111417;--card:#171b1f;--acc:#3fb68b;--hi:#f97066;--mid:#fdb022;--ok:#47cd89}}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
header{border-bottom:1px solid var(--line);background:var(--card)}nav{max-width:1080px;margin:auto;padding:14px 20px;display:flex;gap:22px;align-items:center;flex-wrap:wrap}
nav .brand{font:700 19px Georgia,serif;color:var(--ink);margin-right:auto}nav a{font-size:14px}
main{max-width:1080px;margin:auto;padding:28px 20px 60px}h1,h2,h3{font-family:Georgia,serif;line-height:1.2}h1{font-size:34px;margin:.2em 0 .4em}
.lede{font-size:19px;color:var(--mut);max-width:760px}.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:26px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}.stat b{display:block;font:700 28px Georgia,serif}.stat span{color:var(--mut);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:10px 0}
.row{display:flex;gap:14px;align-items:flex-start}.score{min-width:52px;text-align:center;font:700 20px Georgia,serif;border-radius:8px;padding:6px 0;color:#fff;background:var(--mut)}
.s-hi{background:var(--hi)}.s-mid{background:var(--mid)}.s-lo{background:var(--ok)}
.tag{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:99px;padding:1px 9px;margin:2px 4px 2px 0;color:var(--mut)}
.tag.ok{border-color:var(--ok);color:var(--ok)}.tag.warn{border-color:var(--hi);color:var(--hi)}.tag.mid{border-color:var(--mid);color:var(--mid)}
.mut{color:var(--mut)}.small{font-size:13px}blockquote{margin:12px 0;padding:10px 14px;border-left:3px solid var(--acc);background:var(--card);font-family:Georgia,serif}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.checks{display:flex;gap:10px;flex-wrap:wrap}.chk{border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:13px}.chk.y{border-color:var(--ok)}
input[type=search]{width:100%;padding:12px 14px;font-size:16px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
details{border:1px solid var(--line);border-radius:8px;margin:6px 0;background:var(--card)}summary{cursor:pointer;padding:8px 12px}details pre{white-space:pre-wrap;padding:0 14px 12px;font:14px/1.5 Georgia,serif;margin:0}
footer{border-top:1px solid var(--line);color:var(--mut);font-size:13px}footer div{max-width:1080px;margin:auto;padding:20px}
"""


def page(title, body, depth=0):
    r = "../" * depth
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · {NAME}</title><link rel="stylesheet" href="{r}style.css"></head><body>
<header><nav><a class="brand" href="{r}index.html">{NAME}</a><a href="{r}urgent.html">Urgent</a><a href="{r}laws/index.html">All laws</a>
<a href="{r}categories/index.html">Issue types</a><a href="{r}method.html">How it works</a></nav></header><main>{body}</main>
<footer><div>{NAME} audits Nigerian federal legislation for drafting defects, outdated provisions and powers open to abuse. Not legal advice. Always check the official text linked on each page. Updated {TODAY}.</div></footer></body></html>"""


def secl(n):
    n = str(n)
    return f"Schedule, para. {n[4:]}" if n.startswith("Sch.") and n != "Sch.0" else "Schedule" if n == "Sch.0" else f"s. {n}"


def cls(u):
    return "s-hi" if u >= 7 else "s-mid" if u >= 5 else "s-lo"


def headline(f):
    rv = f.get("review") or {}
    return rv.get("headline") or f"{f['label']}: {f['law_title']}" + (f", {secl(f['section'])}" if f["section"] else "")


def item(f, r):
    u = f["scores"]["urgency"]
    b, k = BADGE[f["status"]]
    sec = f"{e(secl(f['section']))} · " if f["section"] else ""
    return f"""<div class="card row"><div class="score {cls(u)}">{u:g}</div><div><a href="{r}findings/{f['id']}.html"><b>{e(headline(f))}</b></a>
<div class="small mut">{e(f['law_title'])} · {sec}{e(CATS.get(f['category'], (f['label'],))[0])}</div><span class="tag {k}">{b}</span></div></div>"""


def finding_page(f, law, same):
    rv, r2 = f.get("review") or {}, f.get("second_reader") or {}
    s = f["scores"]
    b, k = BADGE[f["status"]]
    src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a></li>' for x in law["sources"])
    chk = [("Detected", True), ("First reader", bool(rv)), ("Second reader", f["checks"].get("second_reader")),
           ("Checked against source text", f["checks"].get("official_text"))]
    chks = "".join(f'<div class="chk {"y" if v else ""}">{"✓" if v else "○"} {n}</div>' for n, v in chk)
    body = f"""<p class="small"><a href="../index.html">Home</a> › <a href="../laws/{law['id']}.html">{e(law['title'])}</a></p>
<span class="tag {k}">{b}</span><span class="tag">{e(f['label'])}</span>{'<span class="tag warn">Creates an offence</span>' if f['offence'] else ''}
<h1>{e(headline(f))}</h1>
<div class="stats"><div class="stat"><b>{s['urgency']:g}</b><span>Urgency /10</span></div><div class="stat"><b>{s['abuse_risk']:g}</b><span>Abuse risk</span></div>
<div class="stat"><b>{s['consequence']:g}</b><span>Consequence</span></div><div class="stat"><b>{s['vagueness']:g}</b><span>Vagueness</span></div><div class="stat"><b>{s['obsolescence']:g}</b><span>Obsolescence</span></div></div>
{f'<h2>What is wrong</h2><p>{e(rv["what_is_wrong"])}</p>' if rv.get('what_is_wrong') else f'<p>{e(f["detail"])}</p>'}
{f'<h2>Why it matters</h2><p>{e(rv["why_it_matters"])}</p>' if rv.get('why_it_matters') else ''}
{f'<p><b>Constitutional tension:</b> {e(rv["constitutional_tension"])}</p>' if rv.get('constitutional_tension') else ''}
<h2>The provision</h2><p class="mut small">{e(law['title'])}{', ' + e(secl(f['section'])) if f['section'] else ''}{' · ' + e(f['section_heading']) if f.get('section_heading') else ''}</p>
<blockquote>{e(f['quote'])}</blockquote>
{f'<h2>Suggested fix</h2><p>{e(rv["suggested_fix"])}</p>' if rv.get('suggested_fix') else ''}
<h2>How sure we are</h2><div class="checks">{chks}</div>
{f'<p class="small mut">Second reader: {e(r2.get("reason",""))}</p>' if r2 else ''}
<h2>Check it yourself</h2><ul>{src}</ul>
<h2>Case law and news</h2><p class="mut small">Citation counts and news history for this provision are being compiled.</p>
<h2>More in this law</h2>{''.join(item(x, '../') for x in same[:6])}"""
    return page(headline(f), body, 1)


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    for d in ("findings", "laws", "categories"):
        (SITE / d).mkdir(parents=True)
    (SITE / "style.css").write_text(CSS)
    reg = registry()
    F = [f for f in load_json(DATA / "findings.json", []) if f["status"] in LIVE]
    F.sort(key=lambda f: (f["status"] != "verified", -f["scores"]["urgency"]))
    by_law, by_cat = defaultdict(list), defaultdict(list)
    for f in F:
        by_law[f["law_id"]].append(f)
        by_cat[f["category"]].append(f)
    laws = {}
    for lid in reg:
        laws[lid] = load_json(LAWS / f"{lid}.json")
    verified = [f for f in F if f["status"] == "verified"]
    board = (verified or F)[:30]
    nsec = sum(v["sections"] for v in reg.values())
    # home
    body = f"""<h1>Every federal law in Nigeria, read for what is broken.</h1>
<p class="lede">We check each section of each federal Act for contradictions, dead references, undefined offences, powers open to abuse and rules the country has outgrown, then rank what needs fixing first.</p>
<div class="stats"><div class="stat"><b>{len(reg):,}</b><span>federal laws</span></div><div class="stat"><b>{nsec:,}</b><span>sections read</span></div>
<div class="stat"><b>{len(verified):,}</b><span>verified findings</span></div><div class="stat"><b>{len(F):,}</b><span>issues detected</span></div></div>
<input type="search" id="q" placeholder="Search a law or an issue, e.g. Police Act, without warrant, sedition"><div id="res"></div>
<h2>Most urgent</h2>{''.join(item(f, '') for f in board[:12])}<p><a href="urgent.html">See the full ranking →</a></p>
<h2>By issue type</h2><div class="grid">{''.join(f'<a class="card" href="categories/{c}.html"><b>{e(CATS[c][0])}</b><div class="small mut">{len(v)} issues</div></a>' for c, v in sorted(by_cat.items(), key=lambda kv: -len(kv[1])))}</div>
<script>
let idx=null;const q=document.getElementById('q'),res=document.getElementById('res');
q.addEventListener('input',async()=>{{if(!idx)idx=await (await fetch('search.json')).json();const t=q.value.toLowerCase().trim();if(t.length<3){{res.innerHTML='';return}}
const hits=idx.filter(x=>x.t.toLowerCase().includes(t)).slice(0,25);res.innerHTML=hits.map(x=>`<div class="card"><a href="${{x.u}}">${{x.t}}</a><div class="small mut">${{x.k}}</div></div>`).join('')||'<p class="mut">No match.</p>'}});
</script>"""
    (SITE / "index.html").write_text(page("Home", body))
    (SITE / "urgent.html").write_text(page("Urgent", "<h1>Ranked by urgency</h1><p class='lede'>Urgency weighs consequence and abuse risk most, then vagueness and how out of date the provision is.</p>" + "".join(item(f, "") for f in board + [x for x in F if x not in board][:270])))
    # laws
    rows = []
    for lid, v in sorted(reg.items(), key=lambda kv: kv[1]["title"]):
        fs = by_law.get(lid, [])
        top = max((f["scores"]["urgency"] for f in fs), default=0)
        rows.append(f"<tr><td><a href='{lid}.html'>{e(v['title'])}</a></td><td>{v.get('year') or ''}</td><td>{e(v.get('cap') or '')}</td><td>{len(fs)}</td><td>{top:g}</td><td class='small mut'>{e(v['status'])}</td></tr>")
        law = laws[lid]
        secs = "".join(f"<details><summary>{e(secl(s['num']))} {e(s['heading'][:120])}</summary><pre>{e(s['text'][:20000])}</pre></details>" for s in law["sections"])
        src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a></li>' for x in law["sources"])
        lb = f"""<p class="small"><a href="../index.html">Home</a> › <a href="index.html">All laws</a></p><h1>{e(law['title'])}</h1>
<p><span class="tag">{e(law.get('collection') or '')}</span>{f'<span class="tag">Cap. {e(law["cap"])}</span>' if law.get('cap') else ''}<span class="tag">{e(law['status'])}</span>{f'<span class="tag">c. {law["year"]}</span>' if law.get('year') else ''}</p>
<h2>Sources</h2><ul>{src}</ul><h2>Issues found ({len(fs)})</h2>{''.join(item(f, '../') for f in fs) or '<p class="mut">None detected yet.</p>'}
<h2>Case law and news</h2><p class="mut small">Citation counts and news history are being compiled.</p><h2>Text ({len(law['sections'])} sections)</h2>{secs}"""
        (SITE / "laws" / f"{lid}.html").write_text(page(law["title"], lb, 1))
    (SITE / "laws" / "index.html").write_text(page("All laws", f"<h1>All federal laws ({len(reg)})</h1><table><tr><th>Law</th><th>Year</th><th>Cap</th><th>Issues</th><th>Top urgency</th><th>Status</th></tr>{''.join(rows)}</table>", 1))
    # categories
    tiles = []
    for c, fs in sorted(by_cat.items(), key=lambda kv: -len(kv[1])):
        (SITE / "categories" / f"{c}.html").write_text(page(CATS[c][0], f"<h1>{e(CATS[c][0])}</h1><p class='mut'>{len(fs)} issues</p>" + "".join(item(f, "../") for f in fs[:400]), 1))
        tiles.append(f'<a class="card" href="{c}.html"><b>{e(CATS[c][0])}</b><div class="small mut">{len(fs)} issues</div></a>')
    (SITE / "categories" / "index.html").write_text(page("Issue types", f"<h1>Issue types</h1><div class='grid'>{''.join(tiles)}</div>", 1))
    # findings
    for f in F:
        same = [x for x in by_law[f["law_id"]] if x["id"] != f["id"]]
        (SITE / "findings" / f"{f['id']}.html").write_text(finding_page(f, laws[f["law_id"]], same))
    # search index
    idx = [{"t": v["title"], "u": f"laws/{k}.html", "k": "Law"} for k, v in reg.items()]
    idx += [{"t": headline(f) + " — " + f["quote"][:120], "u": f"findings/{f['id']}.html", "k": f"{f['law_title']} · {f['label']}"} for f in F]
    (SITE / "search.json").write_text(json.dumps(idx, ensure_ascii=False))
    method = """<h1>How it works</h1>
<p><b>1. Collect.</b> Federal Acts come from the Laws of the Federation of Nigeria 2004 and from Acts passed since 2002, published as official PDFs by PLAC. Each law page links to the text we used.</p>
<p><b>2. Detect.</b> Every section is checked by rules for dead cross-references, military and colonial-era institutions, obsolete currency, fines eroded by inflation, deadlines already passed, offences built on undefined words, unlimited discretion, warrantless powers, reversed burdens of proof, immunity and ouster clauses.</p>
<p><b>3. Read.</b> A first model reads each detected issue against the full provision and either rejects it or writes it up with a suggested fix and scores.</p>
<p><b>4. Re-read.</b> A second, different model checks the write-up independently. Only issues both confirm are marked Verified.</p>
<p><b>5. Rank.</b> Urgency = 35% consequence + 35% abuse risk + 15% vagueness + 15% obsolescence.</p>
<p><b>6. Refresh.</b> Sources are re-checked weekly and new Acts are added as they are published.</p>
<p class="mut">Not legal advice. Laws may have been amended after the text we hold; the linked official source is authoritative.</p>"""
    (SITE / "method.html").write_text(page("How it works", method))
    print(f"site: {len(reg)} laws, {len(F)} findings ({len(verified)} verified)")


if __name__ == "__main__":
    main()
