"""Generate the static site into site/. Design system: DESIGN_SYSTEM.md."""
import json, math, re, shutil
from collections import defaultdict, Counter
from datetime import date
from html import escape as e
from common import DATA, LAWS, SITE, load_json, registry
from checks import CATS

NAME = "Nigeria Law Check"
TODAY = date.today().strftime("%-d %B %Y")
LIVE = ("cross_checked", "r1_confirmed", "disputed", "candidate", "verified")
STATUS = {  # mandate §25 labels
    "candidate": ("Machine-detected", "st-det"),
    "r1_confirmed": ("Awaiting cross-check", "st-det"),
    "cross_checked": ("Machine cross-checked", "st-ok"),
    "verified": ("Machine cross-checked", "st-ok"),
    "disputed": ("Disputed", "st-warn"),
}
SUBJECTS = [  # (slug, label, title keywords); multi-label, rule-based on title
    ("constitution-governance", "Constitution and governance", r"constitution|legislative houses|assembly|public service|federal character|code of conduct|census|boundary|local government|salaries|remuneration|national honours|oaths|acts authentication|interpretation"),
    ("criminal-justice", "Criminal law and justice", r"criminal|penal|offences|code act|evidence|prison|correctional|firearms|robbery|terrorism|trafficking|drug|narcotic|corrupt|fraud|explosives|sedition|coroner|witness|justice"),
    ("police-security", "Police, security and defence", r"police|armed forces|army|navy|air force|security|defence|civil defen|intelligence|immigration|customs|state security|national guard"),
    ("rights", "Human rights and civil liberties", r"human rights|child|disabilit|freedom of information|african charter|violence against|legal aid|discrimination"),
    ("business", "Business and corporate law", r"compan|partnership|business|trade|industr|commerc|investment|enterprise|chamber|standards|consumer|competition|bankrupt|insolven|secured transactions|collateral"),
    ("finance", "Banking, finance and fintech", r"bank|financ|insurance|securities|stock|capital market|currency|loan|mortgage|pension|deposit|money|debt|fiscal|budget|accountant|asset management"),
    ("tax", "Taxation", r"tax|revenue|excise|duty|duties|levy|stamp"),
    ("labour", "Employment and labour", r"labour|trade union|employ|workmen|wages|factories|industrial arbitration|pension|productivity"),
    ("land-property", "Property and land", r"land|property|survey|estate|rent|housing|town planning|acquisition"),
    ("family", "Family and inheritance", r"marriage|matrimonial|wills|succession|adoption|child|legitima|divorce"),
    ("education", "Education", r"universit|college|education|school|examination|institute|polytechnic|teachers|literacy|research"),
    ("health", "Healthcare", r"health|hospital|medical|medicine|pharmac|nurs|dental|food and drug|nafdac|quarantine|tobacco|blood|laborator|veterinar"),
    ("technology", "Technology, data and privacy", r"cyber|data protection|information technology|computer|electronic|nitda|identity|space|digital"),
    ("telecoms", "Telecommunications and media", r"communication|telecom|postal|broadcast|press|film|video|censor|news agency|wireless"),
    ("energy", "Energy and natural resources", r"petroleum|oil|gas|mineral|mining|electric|power|energy|nuclear|coal|niger delta"),
    ("environment", "Environment", r"environment|forest|wildlife|endangered|water|pollution|waste|erosion|parks|ecolog|harmful"),
    ("agriculture", "Agriculture", r"agricultur|crop|livestock|fish|produce|cocoa|seed|fertili|bees|plant|animal|grains|rubber|cotton"),
    ("transport", "Transportation", r"road|rail|aviation|airport|shipping|maritime|ports|inland waterways|transport|motor|vehicle|highway|civil aviation"),
    ("ip", "Intellectual property", r"copyright|patent|trade marks?|designs"),
    ("procurement", "Public procurement and finance", r"procurement|fiscal responsibility|audit|appropriation|public finance|treasury"),
    ("elections", "Elections", r"electoral|election|political part"),
    ("international", "International law and treaties", r"convention|treaty|ratification|international|diplomatic|consular|extradition|ecowas|african|commonwealth|united nations"),
    ("courts", "Courts and procedure", r"court|judicial|judges|sheriff|arbitration|legal practitioners|law reform|attorney|admiralty|tribunal"),
]
SUBJ_RE = [(s, l, re.compile(p, re.I)) for s, l, p in SUBJECTS]


def subjects_for(title):
    return [s for s, _, rx in SUBJ_RE if rx.search(title)] or ["other"]


SUBJ_LABEL = {s: l for s, l, _ in SUBJECTS} | {"other": "Other"}

CSS = """
:root{--bg:#faf8f3;--paper:#fffdf8;--ink:#1c1f22;--ink2:#41474d;--mut:#6b7178;--line:#e6e1d6;--line2:#d8d1c2;--acc:#1f5a44;--acc2:#e7efe9;--amb:#a6660f;--amb2:#fbf1df;--red:#a2392b;--red2:#f8e6e2;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Charter,Georgia,serif;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#141516;--paper:#1a1c1e;--ink:#ecebe6;--ink2:#c9c7bf;--mut:#9a9890;--line:#2b2d2f;--line2:#3a3c3e;--acc:#6fbf9a;--acc2:#1d2a24;--amb:#e0a44a;--amb2:#2a2217;--red:#e2786a;--red2:#2c1b18}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans)}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:3px}:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;background:var(--paper);padding:8px 12px;z-index:9}
header.top{border-bottom:1px solid var(--line);background:var(--bg);position:sticky;top:0;z-index:5}
.bar{max-width:1160px;margin:auto;padding:0 20px;display:flex;align-items:center;gap:26px;height:60px}
.wm{font:600 21px/1 var(--serif);color:var(--ink);letter-spacing:-.01em;display:flex;align-items:center;gap:9px;white-space:nowrap}.wm b{color:var(--acc);font-weight:600;font-size:23px}
.nav{display:flex;gap:20px;font-size:14px;flex:1;overflow-x:auto;scrollbar-width:none}.nav a{color:var(--ink2);white-space:nowrap}.nav a.on{color:var(--ink);font-weight:600}
.askbtn{font-size:14px;border:1px solid var(--ink);color:var(--ink);padding:6px 12px;border-radius:3px;white-space:nowrap}.askbtn:hover{background:var(--ink);color:var(--bg);text-decoration:none}
main{max-width:1160px;margin:auto;padding:36px 20px 80px}
h1,h2,h3{font-family:var(--serif);font-weight:600;letter-spacing:-.012em;line-height:1.18;color:var(--ink)}
h1{font-size:clamp(30px,4.4vw,46px);margin:.1em 0 .35em}h2{font-size:25px;margin:48px 0 14px}h3{font-size:19px;margin:0 0 6px}
.kick{font:600 11.5px/1 var(--sans);letter-spacing:.09em;text-transform:uppercase;color:var(--mut);margin:0 0 10px}
.lede{font:19px/1.5 var(--serif);color:var(--ink2);max-width:700px}
.rule{border-top:2px solid var(--ink);padding-top:12px;margin-top:44px}
.grid2{display:grid;grid-template-columns:1.6fr 1fr;gap:40px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:28px}.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
@media(max-width:860px){.grid2,.grid3{grid-template-columns:1fr}.grid4{grid-template-columns:1fr 1fr}.nav{display:none}.bar{gap:12px}}
.search{display:flex;border:1.5px solid var(--ink);background:var(--paper);border-radius:3px;max-width:760px}.search input{flex:1;border:0;background:transparent;font:18px var(--sans);padding:15px 16px;color:var(--ink);min-width:0}.search input:focus{outline:none}
.search button{border:0;background:var(--ink);color:var(--bg);font:600 14px var(--sans);padding:0 20px;cursor:pointer}
.hints{font-size:13.5px;color:var(--mut);margin-top:10px}.hints a{margin-right:14px}
.res{max-width:760px;margin-top:6px}.res a{display:block;padding:11px 2px;border-bottom:1px solid var(--line);color:var(--ink)}.res small{display:block;color:var(--mut);font-size:12.5px}
.fig{font:600 34px/1 var(--serif);color:var(--ink)}.figl{font-size:13px;color:var(--mut);margin-top:6px}
.stat{border-top:1px solid var(--line2);padding-top:12px}
.item{display:grid;grid-template-columns:54px 1fr;gap:14px;padding:16px 0;border-bottom:1px solid var(--line)}
.sc{font:600 17px/1 var(--serif);text-align:center;padding:9px 0;border-radius:2px;background:var(--acc2);color:var(--acc)}.sc.h{background:var(--red2);color:var(--red)}.sc.m{background:var(--amb2);color:var(--amb)}
.item h3 a{color:var(--ink)}.meta{font-size:13px;color:var(--mut)}
.pill{display:inline-block;font:600 11px/1 var(--sans);letter-spacing:.04em;text-transform:uppercase;padding:5px 7px;border-radius:2px;margin-right:6px;vertical-align:1px}
.st-det{background:var(--line);color:var(--ink2)}.st-ok{background:var(--acc2);color:var(--acc)}.st-warn{background:var(--amb2);color:var(--amb)}.st-off{background:var(--red2);color:var(--red)}
.cite{font:13px var(--mono);color:var(--ink2)}
.statute{font:17px/1.7 var(--serif);background:var(--paper);border:1px solid var(--line);padding:18px 22px;white-space:pre-wrap;max-width:780px}
.statute a{border-bottom:1px dotted var(--acc)}.statute a:hover{text-decoration:none}
.card{border:1px solid var(--line);background:var(--paper);padding:18px 20px;border-radius:3px}.card h3 a{color:var(--ink)}
.tool{border-top:3px solid var(--acc);padding-top:14px}.tool p{color:var(--ink2);font-size:14.5px;margin:6px 0 0}
.toc{font-size:14px;line-height:1.9;columns:2;column-gap:32px}@media(max-width:860px){.toc{columns:1}}
.tabs{display:flex;gap:22px;border-bottom:1px solid var(--line);margin:26px 0 8px;font-size:14px;overflow-x:auto}.tabs a{color:var(--ink2);padding:9px 0;white-space:nowrap}
table{width:100%;border-collapse:collapse;font-size:14.5px}th{font:600 11.5px var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--mut);text-align:left;border-bottom:1.5px solid var(--ink);padding:8px 6px}
td{border-bottom:1px solid var(--line);padding:9px 6px;vertical-align:top}
.bars div{display:grid;grid-template-columns:220px 1fr 50px;gap:12px;align-items:center;font-size:14px;margin:6px 0}.bars span.b{height:9px;background:var(--acc);display:block;border-radius:1px}
@media(max-width:600px){.bars div{grid-template-columns:130px 1fr 40px}}
.empty{color:var(--mut);font-size:14.5px;padding:4px 0}
.crumbs{font-size:13px;color:var(--mut);margin-bottom:14px}.pn{display:flex;justify-content:space-between;font-size:14px;margin-top:22px;max-width:780px}
.checks{display:flex;flex-wrap:wrap;gap:8px}.chk{font-size:13px;border:1px solid var(--line2);padding:6px 10px;border-radius:2px;color:var(--mut)}.chk.y{border-color:var(--acc);color:var(--acc)}
button.copy{font:13px var(--sans);border:1px solid var(--line2);background:var(--paper);color:var(--ink2);padding:5px 10px;border-radius:2px;cursor:pointer}
.mnav{display:none;margin-left:auto}.mnav summary{list-style:none;cursor:pointer;font-size:14px;padding:6px 4px}.mnav summary::-webkit-details-marker{display:none}
.mnav div{position:absolute;left:0;right:0;top:60px;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 20px 16px;display:flex;flex-direction:column}.mnav div a{padding:10px 0;border-bottom:1px solid var(--line);color:var(--ink)}
@media(max-width:860px){.mnav{display:block}}
footer{border-top:1px solid var(--line);font-size:13px;color:var(--mut)}footer div{max-width:1160px;margin:auto;padding:26px 20px;display:flex;gap:30px;flex-wrap:wrap;justify-content:space-between}
"""

from design import CSS3, CSS4, CSS5, INTERACT_JS, CSS_MOBILE, LOGO, ICON_APP, ICON, SHELL_JS, SHELL_JS4, MOBILE_JS, sidebar, tabbar  # v3 shell + v4 elevation + mobile app
CSS = CSS3 + CSS4 + CSS5 + CSS_MOBILE

NAV = [("Explore Laws", "laws/index.html"), ("Findings", "findings/index.html"), ("Cases & Enforcement", "cases.html"),
       ("Intelligence", "intelligence.html"), ("Bills & Reform", "reform.html"), ("Coverage", "coverage.html")]

TM_JS = """<script>
(function(){let y=null;try{y=localStorage.getItem('nlc_year')}catch(e){}const el=document.getElementById('tm');if(!el||!y)return;y=+y;
const st=+el.dataset.start||0,base=+el.dataset.base||0,am=(el.dataset.amend||'').split(',').filter(Boolean).map(Number);let msg='';
if(st&&y<st)msg=`This Act was not yet in force in ${y} (commenced ${st}).`;else if(base&&y<base)msg=`You are researching ${y}. The wording below is the ${base} version; earlier wording is not held.`;
else{const a=am.filter(v=>v<=y);const later=am.filter(v=>v>y);if(a.length)msg=`You are researching ${y}. This provision was changed in ${a.join(', ')}; the wording below predates that change. See History.`;else if(later.length)msg=`You are researching ${y}. The wording below applied then; it was changed later, in ${later.join(', ')}.`;else msg=`You are researching ${y}. No later change to this provision is recorded here.`}
el.innerHTML=`<p class="empty" style="border-color:var(--amb);color:var(--ink)"><b>Time Machine · ${y}</b> ${msg} <a href="#" onclick="try{localStorage.removeItem('nlc_year')}catch(e){};location.reload();return false">Clear date</a></p>`})();
</script>"""

SEARCH_JS = """<script>
(function(){let idx=null;const q=document.getElementById('q'),res=document.getElementById('res'),root=document.body.dataset.root;
let prov=null,pl=false;async function load(){if(!idx){idx=await (await fetch(root+'search.json')).json()}if(!pl){pl=true;fetch(root+'search-prov.json').then(r=>r.json()).then(p=>{prov=p;idx=idx.concat(p);run()})}return idx}
function norm(s){return s.toLowerCase().replace(/[^a-z0-9 ]/g,' ')}
async function run(){const t=norm(q.value).trim();if(t.length<2){res.innerHTML='';return}const d=await load();const ws=t.split(/\\s+/);
const hits=[];for(const x of d){const h=x.n||(x.n=norm(x.t+' '+(x.s||'')));let ok=true,sc=0;for(const w of ws){const i=h.indexOf(w);if(i<0){ok=false;break}sc+=i<40?2:1}if(ok){hits.push([sc+(x.k==='Law'?3:0),x]);if(hits.length>400)break}}
hits.sort((a,b)=>b[0]-a[0]);res.innerHTML=hits.slice(0,20).map(([_,x])=>`<a href="${root+x.u}">${x.t}<small>${x.k}${x.s?' · '+x.s.slice(0,110):''}</small></a>`).join('')||'<p class="empty">No match yet.</p>'}
if(q){q.addEventListener('input',run);q.form&&q.form.addEventListener('submit',ev=>{ev.preventDefault();run()});const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;run()}}})();
</script>"""


ON_MAP = {"Regulators": "Regulators' rules", "Compliance": "Compliance burden", "Glossary": "Glossary", "Explore Laws": "Explore laws", "Findings": "Findings", "Issues": "Issues", "Cases & Enforcement": "Cases & enforcement", "Coverage": "Coverage", "Bills & Reform": "Bills & reform"}


def page(title, body, depth=0, on=None, desc="", ld=None):
    r = "../" * depth
    on2 = ON_MAP.get(on, on)
    if on == "Intelligence":
        on2 = "Time Machine" if "Time Machine" in title else "Powers & safeguards" if ("Discretion" in title or depth and "institution" in desc.lower()) else "States"
    if on == "Bills & Reform" and "Simulator" in title:
        on2 = "Impact simulator"
    if title == "Understand Nigerian law":
        on2 = "Overview"
    if title in ("Ask the Law", "News & alerts", "Methodology"):
        on2 = {"Ask the Law": "Ask the Law", "News & alerts": "News & alerts", "Methodology": "Methodology"}[title]
    fav = ICON_APP.replace("#", "%23").replace('"', "'")
    return f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · {NAME}</title><meta name="description" content="{e((desc or 'An analysis of all Nigerian laws.')[:300])}"><meta name="theme-color" content="#0a0d0c">
<script>(function(){{let t=null,l=null;try{{t=localStorage.getItem('nlc_theme');l=localStorage.getItem('nlc_lang')}}catch(e){{}}if(t!=='light')document.documentElement.classList.add('dark');document.documentElement.dataset.lang=l||'en'}})()</script>
<link rel="preload" href="/fonts/geist.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}style.css">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"><!--SEO-->{'<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>' if ld else ''}</head>
<body data-root="{r}"><a class="skip" href="#main">Skip to content</a>
<header class="mbar"><a href="{r}index.html" style="display:flex;align-items:center;gap:10px">{LOGO}<span class="mt">nigeria<b>law</b>check</span></a><button id="msearch" aria-label="Search">{ICON['search']}</button></header>
<div class="app">
<aside class="side"><a class="wm" href="{r}index.html" aria-label="{NAME}">{LOGO}<span class="wt">nigeria<b>law</b>check</span></a>{sidebar(r, on2)}<div class="foot">Not legal advice.</div></aside>
<div><div class="top"><button class="iconbtn mtop" id="menu" aria-label="Menu">{ICON['grid']}</button>
<label class="tsearch">{ICON['search']}<input id="tq" type="search" placeholder="Search laws, sections, findings, institutions" aria-label="Search"><span class="kbd">⌘K</span></label>
<button class="mclose" id="mclose">Cancel</button><div id="tres" class="tres"></div><div class="tright"><button class="iconbtn" id="theme" aria-label="Switch theme">{ICON['sun']}</button><a class="btn" href="{r}ask.html">{ICON['search']}<span class="lbl">Ask the Law</span></a></div></div>
<main id="main">{body}</main></div></div>
<nav class="tabbar" aria-label="Main">{tabbar(r, on2)}</nav>
<div class="msheet" id="msheet"><div><div class="grab"></div>{sidebar(r, on2)}<a class="nl" id="mtheme" href="javascript:void 0">{ICON['sun']}Light or dark</a></div></div><script src="/app.js" defer></script></body></html>"""


CODE_LAWS = set()  # Acts whose substance is a Code in the Schedule (Criminal Code, Penal Code)


def attention(F, NEWS, CASES):
    """Blend public attention into reform priority: reporting on the law (more weight for reports of arrests,
    charges, misuse or court action, and for reports that name the section) and published judgments citing it.
    priority = 0.35 impact + 0.35 abuse + 0.15 vagueness + 0.15 obsolescence, plus up to 2.5 for attention."""
    import math
    yr = date.today().year
    nl, nm, ns = Counter(), Counter(), Counter()
    for a in NEWS:
        if (a.get("date") or "0")[:4] >= str(yr - 6):
            nl[a["law_id"]] += 1
            if set(a.get("kinds", [])) & {"misuse", "enforcement", "judicial"}:
                nm[a["law_id"]] += 1
            if a.get("section"):
                ns[(a["law_id"], a["section"])] += 1
    cs = Counter()
    for c in CASES.values():
        for k in c.get("sections", {}):
            l, n = k.split("|", 1)
            cs[(l, n)] += 1
    for f in F:
        s = f["scores"]
        key = (f["law_id"], re.sub(r"^Sch\.", "", str(f["section"] or "")))
        att = min(10, 1.6 * math.log2(1 + nl[f["law_id"]]) + 2.2 * math.log2(1 + nm[f["law_id"]]) + 3 * math.log2(1 + ns[key]) + 1.5 * math.log2(1 + cs[key]))
        s["attention"] = round(att, 1)
        s["news"], s["news_misuse"], s["judgments"] = nl[f["law_id"]], nm[f["law_id"]], cs[key]
        base = 0.35 * s["consequence"] + 0.35 * s["abuse_risk"] + 0.15 * s["vagueness"] + 0.15 * s["obsolescence"]
        s["urgency"] = round(min(10, base + 0.25 * att), 1)


THEMES = [
    ("Rights and liberty", ["overbroad_offence", "vague_offence", "warrantless_power", "suspicion_arrest", "privacy_intrusion", "reverse_burden",
                            "rights_conflict", "gender_bias", "discrimination", "corporal_punishment", "hard_labour", "ouster", "immunity", "short_limitation"]),
    ("Power and accountability", ["unfettered_discretion", "excessive_delegation", "clashing_authorities", "competence_conflict", "retroactivity"]),
    ("Conflicts between and within laws", ["inter_law_conflict", "contradiction", "international_obligation", "broken_xref"]),
    ("Penalties", ["eroded_penalty", "fine_excessive", "disproportionate_penalty", "obsolete_currency"]),
    ("Out of date", ["military_era", "colonial_era", "obsolete_body", "old_instrument", "spent_deadline"]),
    ("Drafting", ["drafting_error", "unused_definition", "duplicate_section", "other"]),
]
ISSUE_DESC = {
    "overbroad_offence": "Offences worded so widely they can catch ordinary or protected conduct such as speech, reporting or protest.",
    "vague_offence": "Criminal liability that turns on words the law never defines, such as “annoyance” or “insult”.",
    "warrantless_power": "Powers to arrest, search or seize without a warrant or court order, held by someone other than the police acting in the moment.",
    "suspicion_arrest": "Arrest or detention on bare suspicion, with no standard of reasonableness.",
    "privacy_intrusion": "Interception, data retention or disclosure without judicial approval, limits or remedies.",
    "reverse_burden": "The accused must prove innocence on a key element of the offence.",
    "rights_conflict": "Provisions in tension with the fundamental rights in Chapter IV of the Constitution.",
    "gender_bias": "Different treatment of women and men: marital status, pregnancy, a husband’s consent, bars on women’s work or service.",
    "discrimination": "Different treatment by religion, ethnicity, state of origin or disability (section 42 of the Constitution).",
    "corporal_punishment": "Whipping, flogging or caning as punishment.",
    "hard_labour": "Imprisonment with hard labour.",
    "ouster": "Clauses that stop the courts from reviewing a decision.",
    "immunity": "Officials shielded from being sued, without a good-faith condition.",
    "short_limitation": "Very short deadlines to sue a public body.",
    "unfettered_discretion": "Open-ended discretion (“as he thinks fit”) attached to coercive powers.",
    "excessive_delegation": "Law-making handed to a Minister or agency without limits, sometimes including power to amend the Act itself.",
    "clashing_authorities": "Two bodies given the same power or mandate, inviting turf wars and forum shopping.",
    "competence_conflict": "Laws on matters outside the legislature’s competence under the Constitution’s legislative lists.",
    "retroactivity": "Offences or charges that reach back in time.",
    "inter_law_conflict": "Provisions of different laws that contradict each other, define the same thing differently or regulate the same conduct twice.",
    "contradiction": "Provisions of the same law that contradict each other.",
    "international_obligation": "Provisions at odds with treaties Nigeria has ratified.",
    "broken_xref": "References to sections that do not exist.",
    "eroded_penalty": "Fines inflation has made too small to deter, measured against today’s minimum wage.",
    "fine_excessive": "Fines on individuals that may be out of proportion.",
    "disproportionate_penalty": "Punishment out of proportion to the conduct.",
    "obsolete_currency": "Sums still stated in pounds and shillings.",
    "military_era": "References to military-era bodies and offices.",
    "colonial_era": "References to colonial institutions.",
    "obsolete_body": "References to bodies that no longer exist.",
    "old_instrument": "Decrees and Ordinances cited in their old form.",
    "spent_deadline": "Deadlines in the text that have already passed.",
}


ISSUE_ICON = {"Rights and liberty": "shield", "Power and accountability": "scale", "Conflicts between and within laws": "conflict",
              "Penalties": "coin", "Out of date": "clock", "Drafting": "edit"}


def theme_of(c):
    return next((t for t, cs in THEMES if c in cs), "Drafting")


def slugify_j(j):
    return re.sub(r"[^a-z0-9]+", "-", j.lower()).strip("-")


def secl(n, lid=None):
    n = str(n)
    if n == "Sch.0":
        return "Schedule"
    if n.startswith("Sch."):
        return f"s. {n[4:]} (Code)" if lid in CODE_LAWS else f"Schedule, para. {n[4:]}"
    return f"s. {n}"


def real_heading(s):
    h = s["heading"].rstrip("…")
    return "" if not h or s["text"].startswith(h[:40]) else s["heading"]


def slug_sec(n):
    return re.sub(r"[^A-Za-z0-9]+", "-", str(n)).strip("-").lower() or "x"


def urg_cls(u):
    return "h" if u >= 7 else "m" if u >= 5 else ""


LANG_NAMES = {"en": "English"}


def ml(d, tag="span"):
    """Multilingual text: one element per language; CSS shows the reader's choice (English if missing)."""
    if not d:
        return ""
    return "".join(f'<{tag} data-l="{k}"{" data-fb" if k == "en" else ""}>{e(d.get(k) or d.get("en", ""))}</{tag}>' for k in LANG_NAMES if d.get(k) or k == "en")


def amend_note(s, reg, r):
    by = s.get("amended_by")
    if not by:
        return ""
    t = (reg.get(by) or {}).get("title", "a later Act")
    verb = {"substituted": "Substituted", "inserted": "Inserted", "repealed": "Repealed"}.get(s.get("amend_action"), "Amended")
    return f'<p class="amn"><span class="pill st-ok">{verb} {s.get("amended_year") or ""}</span><a href="{r}laws/{by}.html">{e(t)}</a></p>'


def purpose_block(secs):
    """Until a plain summary exists, show the Act's own statement of purpose."""
    for x in secs[:6]:
        if re.search(r"objective|purpose|object of|aims", (x.get("heading") or "") + " " + x["text"][:120], re.I):
            t = re.sub(r"\s+", " ", x["text"]).strip()
            return f'<div class="plain glass"><div class="ph"><span class="kick">What it is for</span></div><p class="pw">{e(t[:420])}{"…" if len(t) > 420 else ""}</p><p class="meta">From the Act, {e(secl(x["num"]))}</p></div>'
    return ""


def plain_law_block(pl):
    if not pl:
        return ""
    def one(k):
        x = pl.get(k) or pl.get("en") or {}
        pts = "".join(f"<li>{e(p)}</li>" for p in x.get("points", [])[:5])
        return f'<div data-l="{k}"><p class="pw">{e(x.get("what", ""))}</p><p class="meta">{e(x.get("who", ""))}</p><ul>{pts}</ul></div>'
    return f'<div class="plain glass"><div class="ph"><span class="kick">In plain words</span></div>{"".join(one(k) for k in LANG_NAMES)}</div>'


def gloss_html(html, terms):
    """Underline the first use of each known term in text (not inside links or tags) with its meaning on hover."""
    if not terms:
        return html
    parts = re.split(r"(<[^>]+>)", html)
    depth, used = 0, set()
    rx = re.compile(r"\b(" + "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True)[:400]) + r")\b", re.I)
    for i, p in enumerate(parts):
        if p.startswith("<"):
            if re.match(r"<a\b", p):
                depth += 1
            elif p.startswith("</a"):
                depth = max(0, depth - 1)
            continue
        if depth or not p.strip():
            continue
        def rep(m):
            k = m.group(1).lower()
            if k in used:
                return m.group(0)
            used.add(k)
            return f'<abbr class="gt" tabindex="0" data-d="{e(terms.get(k, ""))}">{m.group(0)}</abbr>'
        parts[i] = rx.sub(rep, p)
    return "".join(parts)


DEF_RX = '[\"“]{t}[\"”]\\s*(?:means|includes|has the meaning)\\s+(.{{8,320}}?)(?:;|\\.\\s|$)'


def law_definitions(law, defs):
    """Pull each defined term's meaning out of the Act's interpretation section."""
    out = {}
    secs = {s["num"]: s["text"] for s in law.get("sections", [])}
    for t, num in (defs or {}).items():
        m = re.search(DEF_RX.format(t=re.escape(t)), secs.get(num, ""), re.I | re.S)
        if m:
            out[t.lower()] = re.sub(r"\s+", " ", m.group(1)).strip()[:300]
    return out


# ---- citation checks ----
ALIAS = {"constitution": "constitution-of-the-federal-republic-of-nigeria", "acja": "administration-of-criminal-justice-act-2015", "cama": "companies-and-allied-matters-act",
         "bofia": "banks-and-other-financial-institutions-act", "ndpa": "nigeria-data-protection-act", "isa": "investments-and-securities-act", "cybercrimes act": "cyber-crime",
         "evidence act": "evidence-act-2011", "police act": "nigeria-police-act-2020", "efcc act": "economic-and-financial-crimes-commission", "foi act": "freedom-of-information-act"}
CITE_SEC = re.compile(r"(?:\bss?\.|\bsections?|\barticle|\bart\.)\s*(\d{1,4}[A-Z]?)", re.I)


class Citer:
    def __init__(self, reg, laws, cases):
        self.reg, self.laws, self.cases = reg, laws, cases
        def base(t):
            return re.sub(r"\s+", " ", re.sub(r"\([^)]*\)|,|\bcap\.?\s*\w+|\blfn\b.*|\b(19|20)\d\d\b|→", " ", t.lower())).strip()
        self.titles = sorted(((base(v["title"]), k) for k, v in reg.items() if len(base(v["title"])) > 8 and not re.search(r"repeal|supersed", str(v.get("status", "")), re.I)), key=lambda x: -len(x[0]))
        self.case_index = [(re.sub(r"[^a-z ]", " ", c["title"].lower()), c) for c in cases.values()]

    def law_for(self, text):
        low = text.lower()
        for a, pref in ALIAS.items():
            if re.search(rf"\b{re.escape(a)}\b", low):
                hit = [k for k in self.reg if k.startswith(pref) and not re.search(r"repeal|supersed", str(self.reg[k].get("status", "")), re.I)]
                if hit:
                    return sorted(hit, key=lambda k: -(self.reg[k].get("year") or 0))[0]
        for t, k in self.titles:
            if t in low:
                return k
        return None

    def law_item(self, text, r):
        lid = self.law_for(text)
        if not lid:
            return f'<li>{e(text)} <span class="vchk q" title="Not matched to a law we hold">check</span></li>'
        m = CITE_SEC.search(text)
        nums = {s["num"] for s in self.laws[lid]["sections"]}
        if m and (m.group(1) in nums or f"Sch.{m.group(1)}" in nums):
            n = m.group(1) if m.group(1) in nums else f"Sch.{m.group(1)}"
            return f'<li><a href="{r}laws/{lid}/{slug_sec(n)}.html">{e(text)}</a> <span class="vchk y" title="Section found in the law we hold">✓ verified</span></li>'
        if m:
            return f'<li><a href="{r}laws/{lid}.html">{e(text)}</a> <span class="vchk q" title="Law found; section not found in the text we hold">section not found</span></li>'
        return f'<li><a href="{r}laws/{lid}.html">{e(text)}</a> <span class="vchk y" title="Law found">✓ law found</span></li>'

    def case_item(self, text, r):
        words = [w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in ("state", "federal", "republic", "nigeria", "limited", "appeal", "court", "others", "versus")]
        for t, c in self.case_index:
            if len(words) >= 2 and sum(w in t for w in words[:4]) >= 2:
                return f'<li><a href="{r}cases/{c["id"]}.html">{e(text)}</a> <span class="vchk y">✓ judgment found</span></li>'
        return f'<li>{e(text)} <span class="vchk q" title="Not found in the judgments we hold; check before relying on it">not yet verified</span></li>'


COMP_LABEL = {"any_person": "Everyone", "companies": "Companies", "banks_financial": "Banks and financial institutions", "fintech_payments": "Fintech and payments",
              "capital_market": "Capital market operators", "insurers": "Insurers", "employers": "Employers", "data_controllers": "Anyone handling personal data",
              "telecoms": "Telecoms operators", "broadcasters_media": "Broadcasters and media", "oil_gas_mining": "Oil, gas and mining", "power_utilities": "Power and utilities",
              "importers_exporters": "Importers and exporters", "manufacturers": "Manufacturers", "transport_aviation": "Transport and aviation", "health_providers": "Health providers",
              "schools_universities": "Schools and universities", "professionals": "Professionals", "ngos_charities": "NGOs and charities",
              "landlords_property": "Landlords and property owners", "public_bodies": "Public bodies", "foreign_entities": "Foreign companies and investors"}
COMP_TYPE = {"licence": "Licence", "registration": "Registration", "reporting": "Reports and returns", "record_keeping": "Record keeping", "payment": "Payments",
             "disclosure": "Disclosure", "notification": "Notification", "appointment": "Appoint an officer", "conduct": "Standards of conduct",
             "prohibition": "Prohibited conduct", "audit_inspection": "Audit and inspection", "other": "Other"}
FREQ = {"annual": 1, "semi_annual": 2, "quarterly": 4, "monthly": 12}


def burden(items):
    """A simple burden score: recurring duties count by how often they recur, plus penalty severity."""
    sc = 0.0
    for o in items:
        sc += 1 + 0.5 * FREQ.get(o.get("frequency"), 0)
        if o.get("max_prison_years"):
            sc += 1.5
        f = o.get("max_fine_naira") or 0
        sc += 0.5 if f >= 1e6 else 0
    return round(sc, 1)


def headline(f):
    rv = f.get("review") or {}
    if rv.get("headline"):
        return rv["headline"]
    return f"{f['label']}"


def excerpt(f, n=170):
    """Short excerpt of the provision around the problem words, with those words marked."""
    q = re.sub(r"\s+", " ", f.get("quote") or "").strip()
    if not q:
        return ""
    m = (f.get("match") or "").strip()
    i = q.lower().find(m.lower()) if m else -1
    if i < 0:
        out = e(q[:n]) + ("…" if len(q) > n else "")
    else:
        a = max(0, i - (n - len(m)) // 2)
        b = min(len(q), a + max(n, len(m)))
        out = ("…" if a else "") + e(q[a:i]) + f"<mark>{e(q[i:i + len(m)])}</mark>" + e(q[i + len(m):b]) + ("…" if b < len(q) else "")
    return f'<p class="snip">{out}</p>'


def item(f, r):
    u = f["scores"]["urgency"]
    lab, cls = STATUS[f["status"]]
    loc = f"{f['law_title']}" + (f", {secl(f['section'], f['law_id'])}" if f["section"] else "") + (f" and {f.get('other_law_title')}, {secl(f.get('other_section'))}" if f.get("other_law") else "")
    specific = (f.get("review") or {}).get("headline")
    title, sub = (specific, loc) if specific else (loc, f["label"])
    return f"""<div class="item"><div class="sc {urg_cls(u)}" title="Reform priority, out of 10">{u:g}</div><div>
<h3><a href="{r}findings/{f['id']}.html">{e(title)}</a></h3><div class="meta"><span class="pill {cls}">{lab}</span>{e(sub)}</div>{excerpt(f)}</div></div>"""



SAFE_LABEL = {"warrant_or_court": "Warrant or court order", "reasons": "Reasons given", "notice": "Notice", "hearing": "Hearing",
              "time_limit": "Time limit", "appeal": "Appeal or court route", "oversight": "Oversight or approval", "compensation": "Compensation"}
CAT_LABEL = {"liberty": "Arrest, detention and movement", "search_entry": "Search, entry and inspection", "property": "Seizure, freezing and forfeiture",
             "information": "Compelling information", "licensing": "Revoking or refusing licences", "sanctions": "Penalties, bans and closures",
             "rule_making": "Making regulations", "designation": "Declarations and exemptions"}


def inst_slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:80]


def safe_ticks(p):
    return " ".join(f'<span class="chk {"y" if v else ""}" title="{SAFE_LABEL[k]}">{"✓" if v else "○"} {SAFE_LABEL[k]}</span>' for k, v in p["safeguards"].items())


def power_row(p, r):
    lid = p["law_id"]
    flag = '<span class="pill st-off">Without warrant</span>' if p["without_warrant"] else ""
    return f"""<div class="item"><div class="sc {'h' if p['breadth'] >= 80 and p['safeguard_score'] < 34 else 'm' if p['breadth'] >= 60 else ''}" title="Breadth of power">{p['breadth']}</div><div>
<h3><a href="{r}institutions/{inst_slug(p['institution'])}.html">{e(p['institution'])}</a> may {e(p['action'][:120])}{'…' if len(p['action']) > 120 else ''}</h3>
<div class="meta">{flag}<span class="pill st-det">{e(CAT_LABEL[p['category']])}</span><a href="{r}laws/{lid}/{slug_sec(p['section'])}.html">{e(p['law_title'])}, {e(secl(p['section'], lid))}</a> · trigger: {e(p['trigger'])}</div>
<div class="checks" style="margin-top:8px">{safe_ticks(p)}</div></div></div>"""


def power_block(ps, r):
    if not ps:
        return ""
    return "<h2>Powers in this provision</h2>" + "".join(power_row(p, r) for p in ps)


def rel_block(lid, s, inbound, outbound_ext, uses, terms_at, defs, reg):
    out = []
    inb = inbound.get((lid, s["num"]), [])
    if inb:
        out.append("<h3 class='rule'>Referred to by</h3>" + ", ".join(f'<a href="{slug_sec(fp)}.html">{e(secl(fp, lid))}</a>' for _, fp in sorted(set(inb))[:40]))
    ext = sorted(set(outbound_ext.get((lid, s["num"]), [])))
    if ext:
        out.append("<h3 class='rule'>Other laws referred to</h3>" + ", ".join(f'<a href="../{t}.html">{e(reg[t]["title"])}</a>' for t in ext))
    dt = terms_at.get((lid, s["num"]), [])
    if dt:
        out.append("<h3 class='rule'>Terms defined here</h3>" + ", ".join(e(t) for t in sorted(dt)[:40]))
    used = sorted(set(uses.get((lid, s["num"]), [])))
    if used:
        names = [t for t, n in defs.items() if n in used]
        out.append("<h3 class='rule'>Defined terms used here</h3>" + ", ".join(f'<a href="{slug_sec(defs[t])}.html">{e(t)}</a>' for t in sorted(names)[:30]))
    return "<h2>Connections</h2>" + "".join(f"<div style='margin-bottom:14px'>{x}</div>" for x in out) if out else ""


REL = [("amended_by", "Amended by", "#5ec08d"), ("amends", "Amends", "#5ec08d"), ("replaced_by", "Replaced by", "#f2796c"),
       ("replaces", "Replaces", "#f2796c"), ("conflicts", "May conflict with", "#f0a64a"), ("cites", "Refers to", "#8fa7c4"),
       ("cited_by", "Referred to by", "#b59fd8")]


def stitle(t, n=30):
    t = re.sub(r"\s*\([^)]*\)", "", t)
    t = re.sub(r",?\s*(Cap\.?|No\.)\s*[\w.]+.*$", "", t, flags=re.I).strip(" ,")
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


def conn_map(lid, links, reg, r):
    """Radial map of the laws this one connects to. links: [(rel, other_lid, weight)]."""
    seen, nodes = set(), []
    for rel, _, _ in REL:
        for rl, o, w in sorted((x for x in links if x[0] == rel), key=lambda x: -x[2]):
            if o != lid and o in reg and o not in seen:
                seen.add(o); nodes.append((rel, o, w))
    nodes = nodes[:16]
    if not nodes:
        return '<p class="empty">No links to other laws found yet.</p>'
    W, H, cx, cy = 1040, 500, 520, 250
    rx, ry = 255, 185
    col = {k: c for k, _, c in REL}
    out = [f'<svg class="cmap" viewBox="0 0 {W} {H}" role="img" aria-label="Laws connected to this one">']
    pos = []
    for i, (rel, o, w) in enumerate(nodes):
        a = (0 if len(nodes) <= 2 else -math.pi / 2) + 2 * math.pi * i / len(nodes)
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a), rel, o, w))
    for x, y, rel, o, w in pos:
        dash = ' stroke-dasharray="5 5"' if rel in ("cites", "cited_by") else ""
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col[rel]}" stroke-opacity=".55" stroke-width="{1.2 + min(w, 10) * .25:.1f}"{dash}/>')
    out.append(f'<g class="cmid"><circle cx="{cx}" cy="{cy}" r="72"/><text x="{cx}" y="{cy - 4}" text-anchor="middle">{e(stitle(reg[lid]["title"], 22))}</text><text x="{cx}" y="{cy + 15}" text-anchor="middle" class="cy">{reg[lid].get("year") or ""}</text></g>')
    for x, y, rel, o, w in pos:
        anc = "start" if x > cx + 20 else "end" if x < cx - 20 else "middle"
        dx = 12 if anc == "start" else -12 if anc == "end" else 0
        dy = 4 if anc != "middle" else (-14 if y < cy else 22)
        out.append(f'<a href="{r}laws/{o}.html"><g class="cn"><title>{e(reg[o]["title"])}: {dict((k, l) for k, l, _ in REL)[rel].lower()}</title><circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="{col[rel]}"/>'
                   f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anc}">{e(stitle(reg[o]["title"]))}</text></g></a>')
    out.append("</svg>")
    used = [k for k, _, _ in REL if any(n[0] == k for n in nodes)]
    leg = "".join(f'<span><i style="background:{col[k]}"></i>{l}</span>' for k, l, _ in REL if k in used)
    lab = dict((k, l) for k, l, _ in REL)
    mh = 92 + 50 * len(nodes)
    m = [f'<svg class="cmap-m" viewBox="0 0 380 {mh}" role="img" aria-label="Laws connected to this one">',
         f'<g class="cmid"><rect x="20" y="10" width="340" height="50" rx="14"/><text x="190" y="34" text-anchor="middle">{e(stitle(reg[lid]["title"], 34))}</text><text x="190" y="51" text-anchor="middle" class="cy">{reg[lid].get("year") or ""}</text></g>']
    for i, (rel, o, w) in enumerate(nodes):
        y = 96 + 50 * i
        dash = ' stroke-dasharray="4 4"' if rel in ("cites", "cited_by") else ""
        m.append(f'<path d="M40 60 V{y - 10} Q40 {y} 50 {y} H58" fill="none" stroke="{col[rel]}" stroke-opacity=".6" stroke-width="1.6"{dash}/>')
        m.append(f'<a href="{r}laws/{o}.html"><g class="cn"><circle cx="64" cy="{y}" r="6" fill="{col[rel]}"/><text x="78" y="{y - 3}">{e(stitle(reg[o]["title"], 36))}</text><text x="78" y="{y + 13}" class="cy">{lab[rel]}</text></g></a>')
    m.append("</svg>")
    return f'<div class="cmapwrap panel">{"".join(out)}{"".join(m)}<div class="cleg">{leg}</div></div>'


def related_laws(lid, law_out, law_in, reg):
    rows = []
    for t, n in law_out[lid].most_common(12):
        rows.append(f'<tr><td><a href="{t}.html">{e(reg[t]["title"])}</a></td><td>This Act refers to it ({n})</td></tr>')
    for t, n in law_in[lid].most_common(12):
        rows.append(f'<tr><td><a href="{t}.html">{e(reg[t]["title"])}</a></td><td>Refers to this Act ({n})</td></tr>')
    return f"<table>{''.join(rows)}</table>" if rows else '<p class="empty">No links to other Acts found.</p>'



TL_ICON = {"commencement": "flag", "consolidation": "layers", "amendment": "edit", "amends": "arrow", "replaced": "alert", "news": "news", "case": "court"}
TL_LABEL = {"commencement": "In force", "consolidation": "Consolidated", "amendment": "Amended", "amends": "Amends another law", "replaced": "Replaced"}


def timeline(v, reg, news=None, cases=None):
    """A designed lifeline: a horizontal strip of the law's life, then the events in order."""
    ev = [x for x in v.get("events", [])]
    yrs = [x["year"] for x in ev if x.get("year")]
    news = news or []
    nyears = Counter((a.get("date") or "")[:4] for a in news if (a.get("date") or "")[:4].isdigit())
    if not ev and not nyears:
        return '<p class="empty">No dated events recorded yet.</p>'
    y0 = min(yrs + [int(y) for y in nyears] + [date.today().year - 1])
    y1 = date.today().year
    span = max(1, y1 - y0)
    pos = lambda y: 2 + 96 * (y - y0) / span
    dots = "".join(f'<a class="tl-dot t-{x["type"]}" style="left:{pos(x["year"]):.1f}%;--i:{i}" href="#ev-{i}" title="{x["year"]}: {e(x["label"])}"></a>' for i, x in enumerate(ev) if x.get("year"))
    mx = max(nyears.values()) if nyears else 1
    heat = "".join(f'<i style="left:{pos(int(y)):.1f}%;height:{6 + 26 * n / mx:.0f}px" title="{y}: {n} news report{"s" if n != 1 else ""}"></i>' for y, n in nyears.items() if int(y) >= y0)
    ticks = "".join(f'<span style="left:{pos(y):.1f}%">{y}</span>' for y in range(y0 - y0 % 10 + 10, y1 + 1, 10) if y > y0)
    strip = f'<div class="lifeline"><div class="tl-heat">{heat}</div><div class="tl-line"><i style="width:100%"></i></div>{dots}<div class="tl-ticks"><span style="left:2%">{y0}</span>{ticks}<span style="left:98%">Now</span></div></div>'
    legend = '<div class="legend tl-legend"><span><i class="t-commencement"></i>In force</span><span><i class="t-consolidation"></i>Consolidated</span><span><i class="t-amendment"></i>Amended</span><span><i class="t-replaced"></i>Replaced</span>' + ('<span><i class="t-news"></i>News volume</span>' if heat else '') + '</div>'
    rows = ""
    for i, x in enumerate(ev):
        link = f' <a href="{x["by_law"]}.html">{e(reg[x["by_law"]]["title"])}</a>' if x.get("by_law") in reg and x["type"] in ("amendment", "amends") else ""
        secs = f'<div class="meta">Sections: {", ".join(x["sections"][:20])}{" …" if len(x["sections"]) > 20 else ""}</div>' if x.get("sections") else ""
        title = (TL_LABEL.get(x["type"], x["label"]) + (" by" if x["type"] == "amendment" else "")) if link else e(x["label"])
        rows += f'<li id="ev-{i}" class="t-{x["type"]}" style="--i:{i}"><span class="tl-y">{x["year"] or "–"}</span><span class="tl-n">{ICON.get(TL_ICON.get(x["type"], "info"), ICON["info"])}</span><div class="tl-c"><h3>{title}{link}</h3>{secs}<div class="meta">{e(x["source"])}</div></div></li>'
    n = len(v.get("provisions", {}))
    return strip + legend + f'<ol class="vtl">{rows}</ol>' + (f'<p class="meta">{n} provision{"s" if n != 1 else ""} amended, repealed or inserted by later Acts held here. Each provision page lists the amending instructions.</p>' if n else "")


def impact_block(im, lid, num):
    if not im:
        return ""
    def col(t, xs, cls):
        return f'<div class="{cls}"><h4>{t}</h4>' + "".join(f"<p>{e(x)}</p>" for x in xs or []) + "</div>"
    rp, am = im.get("repeal") or {}, im.get("amend") or {}
    return f"""<h2>If this provision changed</h2><div class="repercussions"><div class="seg2"><button class="on" data-r="a">Amended</button><button data-r="r">Repealed</button></div>
<div data-rp="a"><p class="meta">{e(am.get('what', ''))}</p><div class="g g2">{col('Likely benefits', am.get('positive'), 'pos')}{col('Risks and costs', am.get('negative'), 'neg')}</div></div>
<div data-rp="r" hidden><div class="g g2">{col('Likely benefits', rp.get('positive'), 'pos')}{col('Risks and costs', rp.get('negative'), 'neg')}</div></div>
<p class="meta"><a href="../../reform/simulator.html?act={lid}&sec={e(num)}">Test your own wording in the simulator</a>.</p></div>
<script>document.querySelectorAll('[data-r]').forEach(b=>b.onclick=()=>{{document.querySelectorAll('[data-r]').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('[data-rp]').forEach(p=>p.hidden=p.dataset.rp!==b.dataset.r)}})</script>"""


def history_block(lid, s, law, v, meta, reg):
    key = re.sub(r"^Sch\.", "", s["num"]) if not s["num"].startswith("Sch.") else None
    am = v.get("provisions", {}).get(key, []) if key else []
    base = "Laws of the Federation of Nigeria 2004 (law as at 31 December 2002)" if law.get("collection") == "LFN 2004" else (law.get("collection") or "source text")
    out = f'<h2>History</h2><p class="meta">Wording shown: {e(base)}.</p>'
    for a in am:
        out += f"""<div class="item"><div class="sc m">{a.get('year') or '–'}</div><div><h3>{e(a['kind'].capitalize())} by <a href="../{a['by_law']}/{slug_sec(a['by_section'])}.html">{e(reg[a['by_law']]['title'])}, {e(secl(a['by_section']))}</a></h3>
<div class="statute" style="font-size:15px;margin-top:8px">{e(a['instruction'])}</div></div></div>"""
    return out



def case_row(c, r, snip=None):
    flag = '<span class="pill st-warn">Possible constitutional challenge</span>' if c.get("possible_challenge") else ""
    sn = f'<div class="statute" style="font-size:14.5px;margin-top:8px">…{e(snip[:240])}…</div>' if snip else ""
    return f"""<div class="item"><div class="sc">{(c.get('date') or '')[:4] or '–'}</div><div><h3><a href="{r}cases/{c['id']}.html">{e(c['title'][:160])}</a></h3>
<div class="meta">{flag}{e(c['court'])}{' · ' + e(c['citation']) if c.get('citation') else ''} · <a href="{e(c['url'])}" rel="noopener">Read judgment</a></div>{sn}</div></div>"""


def courts_block(pairs, r):
    if not pairs:
        return '<p class="empty">No judgments linked yet.</p>'
    pairs = sorted(pairs, key=lambda x: x[0].get("date") or "", reverse=True)
    return f'<p class="meta">At least {len(pairs)} published judgment{"s" if len(pairs) != 1 else ""} cite this provision. Actual use in courts is higher; most judgments are unpublished.</p>' + "".join(case_row(c, r, sn) for c, sn in pairs[:25])


def law_cases(cs, r):
    if not cs:
        return '<p class="empty">No judgments linked yet.</p>'
    cs = sorted(cs, key=lambda c: c.get("date") or "", reverse=True)
    return f'<p class="meta">At least {len(cs)} published judgment{"s" if len(cs) != 1 else ""} on NigeriaLII refer to this Act. Enforcement records are not yet linked.</p>' + "".join(case_row(c, r) for c in cs[:30])



ASSESS = {"appropriate": ("Appropriately applied", "st-ok"), "questionable": ("Questionable use", "st-warn"),
          "problematic": ("Problematic use", "st-off"), "unclear": ("Not enough to judge", "st-det")}
USE_LABEL = {"arrest": "Arrest", "charge": "Charge", "detention": "Detention", "court_ruling": "Court ruling", "conviction": "Conviction",
             "regulatory_action": "Regulator's action", "reform": "Reform", "commentary": "Commentary", "other": "Mention"}


def alert_card(a, r, reg, full=True):
    rv = a.get("review") or {}
    lid = a["law_id"]
    secs = [x for x in rv.get("sections") or [] if x]
    law = f'<a href="{r}laws/{lid}.html">{e(reg[lid]["title"])}</a>' + "".join(f', <a href="{r}laws/{lid}/{slug_sec(x)}.html">s. {e(x)}</a>' for x in secs[:3]) if lid in reg else ""
    lab, cls = ASSESS.get(rv.get("assessment"), ("Mentioned", "st-det"))
    body = ""
    if rv.get("assessment") and full:
        pts = "".join(f"<li>{e(x)}</li>" for x in (rv.get("useful_to_know") or [])[:5])
        flaws = "".join(f'<span class="chip">{e(x)}</span>' for x in (rv.get("flaws_in_play") or [])[:4])
        rights = ", ".join(e(x) for x in (rv.get("rights_at_stake") or [])[:4])
        body = f"""<p class="aw">{e(rv.get('what_happened', ''))}</p><p>{e(rv.get('why', ''))}</p>
{f'<div class="chips" style="margin:8px 0">{flaws}</div>' if flaws else ''}{f'<h4>Useful to know</h4><ul>{pts}</ul>' if pts else ''}{f'<p class="meta">Rights at stake: {rights}</p>' if rights else ''}
<p class="meta">AI assessment{', from the headline only' if rv.get('headline_only') else ''}. <button class="linkbtn" data-report="alert" data-target="{a['id']}">Report a mistake</button></p>"""
    return f"""<article class="alert a-{rv.get('assessment', 'none')}"><div class="ah"><span class="pill {cls}">{lab}</span>{f'<span class="pill st-det">{e(USE_LABEL.get(rv.get("use"), ""))}</span>' if rv.get("use") else ''}<span class="meta">{e(a.get('date') or '')} · {e(a.get('publisher') or '')}</span></div>
<h3><a href="{e(a['url'])}" rel="noopener">{e(a['headline'])}</a></h3><div class="meta">{law}</div>{body}</article>"""


def news_list(arts, r, n=20, show_law=True, reg=None):
    if not arts:
        return '<p class="empty">No reporting linked yet.</p>'
    out = ""
    for a in arts[:n]:
        rv = a.get("review") or {}
        if rv.get("assessment") and reg:
            out += alert_card(a, r, reg, full=False)
            continue
        law = f' · <a href="{r}laws/{a["law_id"]}.html">{e(reg[a["law_id"]]["title"])}</a>' if show_law and reg else ""
        out += f"""<div class="item"><div class="sc" style="font-size:13px">{e((a.get('date') or '')[:7])}</div><div><h3><a href="{e(a['url'])}" rel="noopener">{e(a['headline'])}</a></h3>
<div class="meta">{''.join(f'<span class="pill st-det">{e(k)}</span>' for k in a.get('kinds', []) if k != 'general')}{e(a.get('publisher') or '')}{law}</div></div></div>"""
    return out


SRC_NAME = {"plac_lfn": "PLAC, Laws of the Federation 2004", "plac_acts": "PLAC, Acts since 2004", "faolex": "FAOLEX"}


def inventory_block(INV):
    if not INV:
        return '<p class="empty">The cross-checked list of known laws is built on the next pipeline run.</p>'
    n = len(INV); a = sum(1 for i in INV.values() if i["acquired"])
    by_src = Counter(SRC_NAME.get(s, s) for i in INV.values() for s in i["sources"] if s != "corpus")
    missing = sorted((i for i in INV.values() if not i["acquired"]), key=lambda i: i["title"])
    rows = "".join(f'<tr><td>{e(i["title"])}</td><td>{e(i["jurisdiction"])}</td><td>{", ".join(f"<a href=\"{e(u)}\" rel=\"noopener\">{e(SRC_NAME.get(k, k))}</a>" if isinstance(u, str) and u.startswith("http") else e(SRC_NAME.get(k, k)) for k, u in i["sources"].items() if k != "corpus")}</td></tr>' for i in missing[:600])
    return f"""<p>{n:,} Acts are known from our own collection and {len(by_src)} outside listings ({", ".join(f"{k}: {v:,}" for k, v in by_src.most_common())}). <b>{a:,}</b> have their full text here; <b>{n - a:,}</b> are known to exist but not yet acquired.</p>
<details><summary>Known but not yet acquired ({n - a:,})</summary><table><tr><th>Title</th><th>Jurisdiction</th><th>Listed by</th></tr>{rows}</table></details>"""


def col_chart(pairs, h=190, w=560, links=None):
    if not pairs:
        return '<p class="empty">No data yet.</p>'
    mx = max(v for _, v in pairs) or 1
    n = len(pairs); bw = (w - 30) / n
    bars = ""
    for i, (l, v) in enumerate(pairs):
        x, bh = 30 + i * bw + bw * .2, (h - 40) * v / mx
        rect = f'<rect class="col" style="--i:{i}" x="{x:.1f}" y="{h - 22 - bh:.1f}" width="{bw * .6:.1f}" height="{bh:.1f}" rx="3"/><text class="cv" x="{x + bw * .3:.1f}" y="{h - 28 - bh:.1f}" text-anchor="middle">{v:,}</text><text x="{30 + i * bw + bw / 2:.1f}" y="{h - 6}" text-anchor="middle">{l}</text><title>{l}: {v:,}</title>'
        bars += f'<a href="{links[i]}">{rect}</a>' if links else f"<g>{rect}</g>"
    grid = "".join(f'<line class="gl" x1="30" x2="{w}" y1="{h - 22 - (h - 40) * f:.1f}" y2="{h - 22 - (h - 40) * f:.1f}"/><text x="0" y="{h - 18 - (h - 40) * f:.1f}">{int(mx * f)}</text>' for f in (0, .5, 1))
    return f'<svg class="chart cols" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Column chart">{grid}{bars}</svg>'


def donut(parts, total_label):
    parts = [p if len(p) == 4 else (*p, None) for p in parts]
    tot = sum(p[1] for p in parts) or 1
    r, c = 52, 2 * 3.14159 * 52
    off, segs = 0, ""
    for i, (lab, v, col, href) in enumerate(parts):
        L = c * v / tot
        seg = f'<circle class="seg" style="--i:{i};--L:{L:.1f};--C:{c:.1f}" r="{r}" cx="70" cy="70" fill="none" stroke="{col}" stroke-width="14" stroke-dasharray="{L:.1f} {c - L:.1f}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 70 70)"><title>{lab}: {v:,}</title></circle>'
        segs += f'<a href="{href}">{seg}</a>' if href else seg
        off += L
    leg = "".join((f'<a href="{h}">' if h else "<span>") + f'<i style="background:{col}"></i>{lab} · {v:,}' + ("</a>" if h else "</span>") for lab, v, col, h in parts)
    return f'<div class="donutwrap"><svg class="chart donut" viewBox="0 0 140 140" width="150" role="img" aria-label="Donut chart"><circle r="{r}" cx="70" cy="70" fill="none" stroke="var(--soft)" stroke-width="16"/>{segs}<text x="70" y="70" text-anchor="middle" class="dt">{tot:,}</text><text x="70" y="86" text-anchor="middle">{total_label}</text></svg><div class="legend">{leg}</div></div>'


def _find(text, phrase):
    """Locate a quoted phrase in the provision text, tolerant of line breaks, spacing and ellipses."""
    phrase = (phrase or "").strip()
    words = re.findall(r"\w+", phrase)
    if phrase.startswith("…") and len(words) > 4:
        words = words[1:]  # snippets begin and end mid-word
    if phrase.endswith("…") and len(words) > 4:
        words = words[:-1]
    if len(words) < 2 and not (words and len(words[0]) > 3):
        return None
    for n in (len(words), max(2, len(words) - 2)):
        rx = r"\W+".join(re.escape(w) for w in words[:n] if w)
        m = re.search(rx, text, re.I)
        if m:
            return m.span()
    return None


def marked(text, marks):
    """Escape provision text, highlighting each finding's problem passage (<mark>, linked to the finding)
    and underlining the exact trigger words. marks: [(passage, trigger, href, title)]."""
    spans, terms = [], []
    for passage, trig, href, title in marks:
        sp = _find(text, passage)
        if not sp:
            continue
        if any(not (sp[1] <= a or sp[0] >= b) for a, b, _, _ in spans):
            continue
        spans.append((sp[0], sp[1], href, title))
        if trig:
            t = _find(text[sp[0]:sp[1]], trig)
            if t:
                terms.append((sp[0] + t[0], sp[0] + t[1]))
    if not spans:
        return e(text)
    ev = sorted([(a, 0, f'<a class="hl" href="{h}" title="{e(t)}"><mark>') for a, b, h, t in spans] + [(b, 3, "</mark></a>") for a, b, h, t in spans]
                + [(a, 1, "<u>") for a, b in terms] + [(b, 2, "</u>") for a, b in terms], key=lambda x: (x[0], -x[1] if x[1] >= 2 else x[1]))
    out, pos = [], 0
    for at, _, tag in ev:
        out.append(e(text[pos:at])); out.append(tag); pos = at
    out.append(e(text[pos:]))
    return "".join(out)


ACTION = {"amend": "Amend the wording", "delete": "Delete words", "insert": "Insert a safeguard", "repeal": "Repeal",
          "rely_on_other_law": "Rely on another law", "no_change": "No change needed"}


def redline(text, changes, repeal=False):
    """Tracked changes against the provision: deletions struck, insertions marked."""
    if repeal:
        return f"<del>{e(text)}</del>"
    out = e(text)
    for c in changes:
        key = c.get("anchor") if c["op"] == "insert_after" else c.get("from")
        sp = _find(text, key)
        if not sp:
            continue
        seg = e(text[sp[0]:sp[1]])
        if seg not in out:
            continue
        rep = (f"{seg}<ins> {e(c.get('to', ''))}</ins>" if c["op"] == "insert_after"
               else f"<del>{seg}</del>" + (f"<ins>{e(c.get('to', ''))}</ins>" if c.get("to") else ""))
        out = out.replace(seg, rep, 1)
    return out


CITER = None
ASK_JS = r"""<script>(function(){const f=document.getElementById('askf'),q=document.getElementById('aq'),out=document.getElementById('ans');
const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'})[c]);
function md(t,src){let h=esc(t).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\[(\d+)\]/g,(m,n)=>src[n-1]?`<sup><a href="${src[n-1].url}" title="${esc(src[n-1].title)}, s. ${esc(src[n-1].num)}">${n}</a></sup>`:m);
return h.split(/\n{2,}/).map(p=>/^\s*[-•]/m.test(p)?'<ul>'+p.split(/\n/).filter(x=>x.trim()).map(x=>'<li>'+x.replace(/^\s*[-•]\s*/,'')+'</li>').join('')+'</ul>':'<p>'+p.replace(/\n/g,'<br>')+'</p>').join('')}
async function ask(text){out.innerHTML='<div class="panel"><div class="answer typing">Reading the law…</div></div>';
let r;try{r=await fetch('/api/ask',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({q:text})})}catch(e){out.innerHTML='<p class="empty">Could not reach Ask the Law.</p>';return}
if(!r.ok){const j=await r.json().catch(()=>({}));out.innerHTML='<p class="empty">'+esc(j.error||'Something went wrong.')+'</p>';return}
const rd=r.body.getReader(),dec=new TextDecoder();let buf='',src=null,txt='';const box=out.querySelector('.answer');
while(true){const {done,value}=await rd.read();if(done)break;buf+=dec.decode(value,{stream:true});
if(!src){const i=buf.indexOf('\n');if(i<0)continue;src=JSON.parse(buf.slice(0,i)).sources||[];buf=buf.slice(i+1)}
txt+=buf;buf='';box.innerHTML=md(txt,src)}
box.classList.remove('typing');
out.querySelector('.panel').insertAdjacentHTML('beforeend','<div class="srcs"><h3 class="rule">Sources</h3>'+(src||[]).map(s=>`<div class="src"><b>${s.n}</b><div><a href="${s.url}">${esc(s.title)}, s. ${esc(s.num)}</a>${/repeal|supersed/i.test(s.status||'')?' <span class="pill st-warn">'+esc(s.status)+'</span>':''}${s.issues.length?'<div class="meta">Known issues: '+s.issues.map(x=>`<a href="${x.url}">${esc(x.label)}</a>`).join('; ')+'</div>':''}</div></div>`).join('')+'</div><p><button class="linkbtn" data-report="answer" data-target="'+esc(text).slice(0,150)+'">Report a mistake in this answer</button></p>')}
f.onsubmit=e=>{e.preventDefault();const t=q.value.trim();if(t.length>7){history.replaceState(null,'','?q='+encodeURIComponent(t));ask(t)}};
document.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{q.value=b.dataset.q;f.requestSubmit()});
const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;ask(p)}})();</script>"""
OGT = {}
import seo


def ld_law(law, lid, meta, n):
    d = {"@context": "https://schema.org", "@type": "Legislation", "name": law["title"], "url": f"{seo.BASE}/laws/{lid}.html",
         "legislationJurisdiction": {"@type": "AdministrativeArea", "name": law.get("jurisdiction") or "Nigeria"},
         "legislationType": meta.get("instrument") or ("Act" if "Act" in law["title"] else "Law"), "inLanguage": "en",
         "legislationLegalForce": "https://schema.org/InForce" if not re.search(r"repeal|supersed", str(meta.get("status", "")), re.I) else "https://schema.org/NotInForce",
         "isBasedOn": [x["url"] for x in law.get("sources", [])[:2]], "numberOfPages": None}
    if law.get("year"):
        d["legislationDate"] = str(law["year"])
    if law.get("cap"):
        d["legislationIdentifier"] = f"Cap. {law['cap']} LFN 2004"
    if meta.get("regulator"):
        d["legislationPassedBy"] = {"@type": "GovernmentOrganization", "name": meta["regulator"]}
    d.pop("numberOfPages")
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Laws", "item": f"{seo.BASE}/laws/index.html"},
        {"@type": "ListItem", "position": 2, "name": law["title"], "item": f"{seo.BASE}/laws/{lid}.html"}]}
    return [d, crumbs]


def ld_prov(law, s, lid, meta):
    return {"@context": "https://schema.org", "@type": "Legislation", "name": f"{law['title']}, {secl(s['num'], lid)}",
            "url": f"{seo.BASE}/laws/{lid}/{slug_sec(s['num'])}.html", "legislationIdentifier": secl(s["num"], lid),
            "isPartOf": {"@type": "Legislation", "name": law["title"], "url": f"{seo.BASE}/laws/{lid}.html"},
            "legislationJurisdiction": law.get("jurisdiction") or "Nigeria", "text": s["text"][:2000]}


def obl_block(items, lid, r):
    by_b = Counter(o["duty_bearer"] for o in items)
    rows = "".join(f'<tr data-b="{o["duty_bearer"]}"><td><a href="{r}laws/{lid}/{slug_sec(o["section"])}.html">s. {e(o["section"])}</a></td><td>{e(o.get("what") or "")}<div class="meta">{e(COMP_LABEL.get(o["duty_bearer"], ""))}{" · " + e(o["regulator"]) if o.get("regulator") else ""}</div></td><td>{e(COMP_TYPE.get(o.get("type"), ""))}</td><td>{e((o.get("frequency") or "").replace("_", " "))}</td><td>{e(o.get("penalty") or "–")}</td></tr>' for o in items)
    return f"""<h2 id="requires">What this law requires</h2><div class="kpis k3"><div class="kpi"><div class="l"><i></i>Obligations</div><div class="v">{len(items)}</div></div><div class="kpi"><div class="l"><i></i>Recurring</div><div class="v">{sum(1 for o in items if o.get("frequency") in FREQ)}</div></div><div class="kpi"><div class="l"><i></i>Burden score</div><div class="v">{burden(items)}</div></div></div>
<div class="chips" style="margin:12px 0">{''.join(f'<a class="chip" href="{r}compliance/{b}.html">{e(COMP_LABEL.get(b, b))} · {n}</a>' for b, n in by_b.most_common())}</div>
<div class="panel" style="padding:0"><table class="sortable"><thead><tr><th>Where</th><th>What must be done</th><th>Type</th><th>How often</th><th>Penalty</th></tr></thead><tbody>{rows}</tbody></table></div>"""


def fix_block(f, sec_text):
    x = f.get("fix")
    if not x:
        rv = f.get("review") or {}
        return f'<h2>Suggested intervention</h2><p>{e(rv["suggested_fix"])}</p>' if rv.get("suggested_fix") else ""
    b = x.get("basis") or {}
    groups = [("Constitution and Nigerian law", b.get("nigerian_law"), "scale"), ("Court decisions", b.get("case_law"), "court"),
              ("Other jurisdictions", b.get("comparative"), "map"), ("International standards", b.get("standards"), "shield")]
    def li(i, kind):
        if CITER and kind == "law":
            return CITER.law_item(i, "../")
        if CITER and kind == "case":
            return CITER.case_item(i, "../")
        return f"<li>{e(i)}</li>"
    basis = "".join(f'<div class="bgrp"><h4>{ICON[ic]}{t}</h4><ul>{"".join(li(i, k) for i in items)}</ul></div>' for t, items, ic, k in [g + (k,) for g, k in zip(groups, ("law", "case", "", ""))] if items)
    cons = "".join(f'<li><b>{e(c.get("law", ""))}{(", s. " + e(c["section"])) if c.get("section") else ""}</b>: {e(c.get("change", ""))}</li>' for c in x.get("consequential") or [])
    rl = redline(sec_text or f["quote"], x.get("changes") or [], x.get("action") == "repeal") if (x.get("changes") or x.get("action") == "repeal") else ""
    draft = x.get("new_text") or ""
    return f"""<h2>Suggested change</h2><div class="fixbox"><div class="fixhead"><span class="pill st-ok">{e(ACTION.get(x.get('action'), 'Change'))}</span><span class="meta">Confidence {x.get('confidence', '–')}/10</span></div>
<p class="fixsum">{e(x.get('summary', ''))}</p>
{f'<div class="seg2"><button class="on" data-v="rl">Tracked changes</button><button data-v="nt">Clean text</button></div><div data-vp="rl" class="statute redline focus">{rl}</div><div data-vp="nt" class="statute" hidden>{e(draft)}</div>' if rl and draft else (f'<div class="statute redline focus">{rl}</div>' if rl else (f'<div class="statute">{e(draft)}</div>' if draft else ''))}
{f'<p class="actions"><button class="btn ghost" onclick="navigator.clipboard.writeText(this.dataset.t);this.lastChild.textContent=\'Copied\'" data-t="{e(draft)}">{ICON["file"]}<span>Copy proposed wording</span></button></p>' if draft else ''}
{f'<h3 class="rule">Changes needed in other laws</h3><ul class="cons">{cons}</ul>' if cons else ''}
{f'<h3 class="rule">Why this change is supported</h3><div class="basis">{basis}</div>' if basis else ''}
{f'<p class="meta"><b>Trade-offs:</b> {e(x["tradeoffs"])}</p>' if x.get('tradeoffs') else ''}
<p class="meta">AI draft. Check citations before relying on them.</p></div>
<script>document.querySelectorAll('.redline').forEach(b=>{{const h=b.querySelector('del,ins');if(h&&b.scrollHeight>b.clientHeight)b.scrollTop=h.offsetTop-90}});document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{{document.querySelectorAll('[data-v]').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('[data-vp]').forEach(p=>p.hidden=p.dataset.vp!==b.dataset.v)}})</script>"""


def link_xrefs(text, law_id, nums, r):
    """Turn 'section 12' mentions into links to provision pages in the same Act."""
    def rep(m):
        n = m.group(2) + (m.group(3) or "")
        if n in nums and not re.match(r"\s*(of|in) the (?!this)", text[m.end():m.end() + 12]):
            return f'{m.group(1)}<a href="{r}laws/{law_id}/{slug_sec(n)}.html">{n}</a>'
        return m.group(0)
    return re.sub(r"(\bsections?\s+)(\d{1,4})([A-Z]?)\b", rep, text)


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    for d in ("findings", "laws", "subjects"):
        (SITE / d).mkdir(parents=True)
    (SITE / "style.css").write_text(CSS)
    (SITE / "app.js").write_text("\n".join(re.sub(r"^\s*<script>|</script>\s*$", "", x.strip()) for x in (SEARCH_JS, TM_JS, SHELL_JS, SHELL_JS4, MOBILE_JS, INTERACT_JS)))
    shutil.copytree(SITE.parent / "assets" / "fonts", SITE / "fonts")
    reg = registry()
    for lid in reg:
        pass
    laws = {lid: load_json(LAWS / f"{lid}.json") for lid in reg}
    for law in laws.values():
        for x in law["sources"]:
            x["name"] = {"Text used (LFN dataset on GitHub)": "Laws of the Federation 2004 (public copy)"}.get(x["name"], x["name"])
    for law in laws.values():  # drop empty headings (e.g. bare schedule titles) from pages and navigation
        law["sections"] = [x for x in law["sections"] if x["text"].strip()]
    for lid, law in laws.items():
        n_sch = sum(1 for x in law["sections"] if x["num"].startswith("Sch."))
        if "code" in law["title"].lower() and n_sch > 50 and n_sch > 5 * (len(law["sections"]) - n_sch):
            CODE_LAWS.add(lid)
    STC = load_json(DATA / "status_check.json", {})
    dead = {k for k, c in STC.items() if c.get("final") in ("repealed", "replaced", "spent")}
    ALLF = [f for f in load_json(DATA / "findings.json", []) if f["status"] in LIVE and f["law_id"] in reg and f["law_id"] not in dead]
    F = [f for f in ALLF if f.get("kind", "issue") == "issue"]
    MERGED = load_json(DATA / "merged_ids.json", {})
    NEWS = []
    for a in load_json(DATA / "news.json", {"articles": {}})["articles"].values():
        a["law_id"] = MERGED.get(a.get("law_id"), a.get("law_id"))
        if a["law_id"] in reg:  # skip reports about records merged away or dropped
            NEWS.append(a)
    NEWS.sort(key=lambda a: a.get("date") or "", reverse=True)
    CASES = load_json(DATA / "cases.json", {"cases": {}})["cases"]
    attention(F, NEWS, CASES)
    feat_by_sec = defaultdict(list)
    for f in ALLF:
        if f.get("kind") == "feature" and f["section"]:
            feat_by_sec[(f["law_id"], f["section"])].append(f)
    F.sort(key=lambda f: (f["status"] not in ("cross_checked", "verified"), -f["scores"]["urgency"]))
    by_law, by_cat, by_sec = defaultdict(list), defaultdict(list), defaultdict(list)
    for f in F:
        by_law[f["law_id"]].append(f)
        if f.get("other_law") in reg:
            by_law[f["other_law"]].append(f)
            by_sec[(f["other_law"], f.get("other_section"))].append(f)
        by_cat[f["category"]].append(f)
        by_sec[(f["law_id"], f["section"])].append(f)
    checked = [f for f in F if f["status"] in ("cross_checked", "verified")]
    G = load_json(DATA / "graph.json", {"edges": [], "defs": {}})
    P = [p for p in load_json(DATA / "powers.json", []) if p["law_id"] in reg and not reg[p["law_id"]].get("regulator")
         and not re.search(r"\bpdf\b|download|\bMB\b", p.get("institution", ""), re.I)]
    inbound, outbound_ext, uses = defaultdict(list), defaultdict(list), defaultdict(list)
    law_in, law_out = defaultdict(Counter), defaultdict(Counter)
    for fl, fp, tl, tp, typ, conf in G["edges"]:
        if typ == "ref_internal":
            inbound[(tl, tp)].append((fl, fp))
        elif typ == "ref_external":
            outbound_ext[(fl, fp)].append(tl)
            law_out[fl][tl] += 1
            law_in[tl][fl] += 1
        elif typ == "uses_term":
            uses[(fl, fp)].append(tp)
    terms_at = defaultdict(list)
    for lid, d in G["defs"].items():
        for term, num in d.items():
            terms_at[(lid, num)].append(term)
    V = load_json(DATA / "versions.json", {"laws": {}})["laws"]
    IMP = load_json(DATA / "impacts.json", {"items": {}})["items"]
    cases_by_law, cases_by_sec = defaultdict(list), defaultdict(list)
    for c in CASES.values():
        for l in c["acts"]:
            if l in reg:
                cases_by_law[l].append(c)
        for k, snip in c["sections"].items():
            l, n = k.split("|", 1)
            if l in reg:
                cases_by_sec[(l, n)].append((c, snip))
    LINKS = defaultdict(list)
    for l_, vv in V.items():
        for ev in vv.get("events", []):
            if ev.get("type") == "amendment" and ev.get("by_law"):
                LINKS[l_].append(("amended_by", ev["by_law"], 5)); LINKS[ev["by_law"]].append(("amends", l_, 5))
    tnorm = {re.sub(r"[^a-z0-9]+", " ", v["title"].lower()).strip(): k for k, v in reg.items() if not v.get("regulator")}
    for k, v in reg.items():
        m_ = re.match(r"(?:repealed|superseded|replaced) by (?:the )?(.+?)(?: from .*)?$", str(v.get("status", "")), re.I)
        if m_:
            t_ = tnorm.get(re.sub(r"[^a-z0-9]+", " ", m_.group(1).lower()).strip())
            if t_ and t_ != k:
                LINKS[k].append(("replaced_by", t_, 5)); LINKS[t_].append(("replaces", k, 5))
    for f in ALLF:
        if f.get("other_law") in reg and f["category"] in ("inter_law_conflict", "clashing_authorities", "competence_conflict"):
            LINKS[f["law_id"]].append(("conflicts", f["other_law"], 3)); LINKS[f["other_law"]].append(("conflicts", f["law_id"], 3))
    news_by_law = defaultdict(list)
    for a in NEWS:
        if a["law_id"] in reg:
            news_by_law[a["law_id"]].append(a)
    p_by_sec = defaultdict(list)
    for p in P:
        p_by_sec[(p["law_id"], p["section"])].append(p)
    subj = {lid: subjects_for(v["title"]) for lid, v in reg.items()}
    by_subj = defaultdict(list)
    for lid, ss in subj.items():
        for s in ss:
            by_subj[s].append(lid)
    nsec = sum(len(l["sections"]) for l in laws.values())
    search = []
    global CITER
    CITER = Citer(reg, laws, CASES)
    PLAIN = {lid: load_json(DATA / "plain" / f"{lid}.json", None) for lid in reg}
    OBL = {lid: (load_json(DATA / "obligations" / f"{lid}.json", {"items": []}) or {"items": []})["items"] for lid in reg}
    GLOSS = load_json(DATA / "glossary.json", {"terms": {}})["terms"]
    gen_terms = {t.lower(): v.get("en", "") for t, v in GLOSS.items()}

    # ---------- law + provision pages ----------
    for lid, law in laws.items():
        meta = reg[lid]
        (SITE / "laws" / lid).mkdir()
        secs = law["sections"]
        nums = {s["num"] for s in secs}
        cite = f"{law['title']}" + (f", Cap. {law['cap']} LFN 2004" if law.get("cap") else "")
        src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a></li>' for x in law["sources"])
        fs = by_law.get(lid, [])
        ldefs = law_definitions(law, G["defs"].get(lid, {}))
        search.append({"t": law["title"], "u": f"laws/{lid}.html", "k": "Law", "s": f"{meta.get('year') or ''} {law.get('cap') or ''}"})
        for i, s in enumerate(secs):
            prev = secs[i - 1] if i else None
            nxt = secs[i + 1] if i + 1 < len(secs) else None
            sf = by_sec.get((lid, s["num"]), [])
            mk = [(x["quote"] if x["law_id"] == lid else x.get("other_quote"), x.get("match"), f"../../findings/{x['id']}.html", headline(x)) for x in sf]
            txt = gloss_html(link_xrefs(marked(s["text"], mk), lid, nums, "../../"), {**gen_terms, **ldefs})
            psec = ((PLAIN.get(lid) or {}).get("sections") or {}).get(s["num"])
            body = f"""<div class="crumbs"><a href="../../laws/index.html">Laws</a> › <a href="../{lid}.html">{e(law['title'])}</a> › {e(secl(s['num'], lid))}</div>
<p class="kick">{e(law.get('collection') or '')} · {e(meta['status'])}</p><h1>{e(law['title'])}, {e(secl(s['num'], lid))}{(': ' + e(real_heading(s))) if real_heading(s) else ''}</h1>
<p><span class="cite" id="c">{e(cite)}, {e(secl(s['num'], lid))}</span> <button class="copy" onclick="navigator.clipboard.writeText(document.getElementById('c').textContent);this.textContent='Copied'">Copy citation</button> <button class="copy" data-follow="{lid}" data-section="{e(s['num'])}" data-title="{e(law['title'])}, {e(secl(s['num'], lid))}">Follow this section</button></p>
<div id="tm" data-start="{meta.get('year') or ''}" data-base="{2004 if law.get('collection') == 'LFN 2004' else (meta.get('year') or '')}" data-amend="{','.join(str(a['year']) for a in V.get(lid, {}).get('provisions', {}).get(re.sub(r'^Sch\.', '', s['num']), []) if a.get('year'))}"></div>
{f'<div class="plain glass"><div class="ph"><span class="kick">In plain words</span></div><p class="pw">{ml(psec)}</p></div>' if psec and psec.get("en") else ''}
<h2>What the law says</h2>{amend_note(s, reg, "../../")}<div class="statute">{txt or '<span class="mut">No text captured for this provision.</span>'}</div>
{f'<details class="orig"><summary>Wording before {s.get("amended_year") or "the amendment"}</summary><div class="statute" style="font-size:15px">{e(s["text_original"])}</div></details>' if s.get("text_original") else ''}
<p class="meta">Text from: {", ".join(f'<a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a>' for x in law["sources"][:1])}</p>
<h2>Findings on this provision</h2>{''.join(item(f, '../../') for f in sf if f.get("kind", "issue") == "issue") or '<p class="empty">No issues found.</p>'}
{('<h3 class="rule">Characteristics</h3><p class="meta" style="margin-bottom:8px">Notable features of this provision. These are policy choices or common legal standards, not defects.</p><div class="chips">' + ''.join(f'<span class="chip" title="{e(x.get("detail") or "")}">{e(x["label"])}</span>' for x in feat_by_sec.get((lid, s["num"]), [])) + '</div>') if feat_by_sec.get((lid, s["num"])) else ''}
{impact_block(IMP.get(f"{lid}|{s['num']}"), lid, s["num"])}
{history_block(lid, s, law, V.get(lid, {}), meta, reg)}
{power_block(p_by_sec.get((lid, s["num"]), []), "../../")}
{rel_block(lid, s, inbound, outbound_ext, uses, terms_at, G["defs"].get(lid, {}), reg)}
{('<h2>In the news</h2>' + news_list([a for a in news_by_law.get(lid, []) if a.get("section") == s["num"] or s["num"] in ((a.get("review") or {}).get("sections") or [])], "../../", 8, False, reg)) if any(a.get("section") == s["num"] or s["num"] in ((a.get("review") or {}).get("sections") or []) for a in news_by_law.get(lid, [])) else ''}
<h2>What the courts said</h2>{courts_block(cases_by_sec.get((lid, re.sub(r"^Sch\.", "", s["num"]) if (lid in CODE_LAWS or not s["num"].startswith("Sch.")) else "_"), []), "../../")}
<p style="margin-top:20px"><button class="linkbtn" data-report="provision" data-target="{lid}|{e(s['num'])}">Report a mistake on this page</button></p>
<div class="pn"><span>{f'<a href="{slug_sec(prev["num"])}.html">← {e(secl(prev["num"], lid))}</a>' if prev else ''}</span><span>{f'<a href="{slug_sec(nxt["num"])}.html">{e(secl(nxt["num"], lid))} →</a>' if nxt else ''}</span></div>"""
            (SITE / "laws" / lid / f"{slug_sec(s['num'])}.html").write_text(page(f"{law['title']} {secl(s['num'], lid)}", body, 2, "Explore Laws",
                (psec or {}).get("en") or f"{secl(s['num'], lid)} of the {law['title']}: {s['heading'][:150]}",
                ld=ld_prov(law, s, lid, meta)))
            if s["heading"] and not s["num"].endswith(".0"):
                search.append({"t": f"{law['title']}, {secl(s['num'], lid)}", "u": f"laws/{lid}/{slug_sec(s['num'])}.html", "k": "Provision", "s": s["heading"][:140]})
        toc = "".join(f'<div><a href="{lid}/{slug_sec(s["num"])}.html">{e(secl(s["num"], lid))}</a> {e(s["heading"][:80])}</div>' for s in secs)
        pdf = next((x["url"] for x in law["sources"] if re.search(r"\.pdf($|\?)|/bitstreams/|/download/", x["url"], re.I)), None)
        ftoc = "".join(f'<a href="#s-{slug_sec(x["num"])}"><b>{e(secl(x["num"], lid))}</b> {e(real_heading(x)[:60] or x["text"][:50])}</a>' for x in secs)
        fbody = "".join(f"""<section class="fsec" id="s-{slug_sec(x['num'])}"><div class="fsh"><a class="fnum" href="{slug_sec(x['num'])}.html">{e(secl(x['num'], lid))}</a>{f'<h3>{e(real_heading(x))}</h3>' if real_heading(x) else ''}{f'<a class="fbadge" href="{slug_sec(x["num"])}.html">{len(by_sec[(lid, x["num"])])} issue{"s" if len(by_sec[(lid, x["num"])]) != 1 else ""}</a>' if by_sec.get((lid, x["num"])) else ''}</div>
{('<p class="fplain">' + ml(((PLAIN.get(lid) or {}).get("sections") or {}).get(x["num"])) + '</p>') if (((PLAIN.get(lid) or {}).get("sections") or {}).get(x["num"]) or {}).get("en") else ''}{amend_note(x, reg, "../../")}<div class="ftext">{link_xrefs(marked(x['text'], [(f["quote"] if f["law_id"] == lid else f.get("other_quote"), f.get("match"), f"../../findings/{f['id']}.html", headline(f)) for f in by_sec.get((lid, x["num"]), [])]), lid, nums, '../../')}</div></section>""" for x in secs)
        doc_tab = (f'<div class="pdfwrap"><iframe src="{e(pdf)}#view=FitH" title="Original document" loading="lazy"></iframe></div><p class="meta">If the document does not display, <a href="{e(pdf)}" rel="noopener">open the original PDF</a>.</p>'
                   if pdf else f'<p class="empty">The text here comes from {e(law["sources"][0]["name"]) if law["sources"] else "the source listed"}, which is not a PDF. <a href="{e(law["sources"][0]["url"]) if law["sources"] else "#"}" rel="noopener">Open the source</a>.</p>')
        tbody = f"""<div class="crumbs"><a href="../index.html">Laws</a> › <a href="../{lid}.html">{e(law['title'])}</a> › Full text</div>
<p class="kick">{e(law.get('jurisdiction') or 'Federal')} · {e(meta['status'])}</p><h1>{e(law['title'])}</h1>
<nav class="tabs seg"><a href="../{lid}.html">Overview</a><a class="on" href="#" data-tab="read">Full text</a><a href="#" data-tab="doc">Original document</a><button class="copy" onclick="window.print()">Print</button></nav>
<div data-pane="read" class="reader"><aside class="ftoc"><div class="ftoc-in"><input type="search" placeholder="Find a section" oninput="const q=this.value.toLowerCase();this.parentNode.querySelectorAll('a').forEach(a=>a.style.display=a.textContent.toLowerCase().includes(q)?'':'none')">{ftoc}</div></aside><article class="ftextwrap">{fbody}</article></div>
<div data-pane="doc" hidden>{doc_tab}</div>
<script>document.querySelectorAll('[data-tab]').forEach(t=>t.onclick=ev=>{{ev.preventDefault();document.querySelectorAll('[data-tab]').forEach(x=>x.classList.toggle('on',x===t));document.querySelectorAll('[data-pane]').forEach(p=>p.hidden=p.dataset.pane!==t.dataset.tab)}});
if(location.hash==='#document')document.querySelector('[data-tab=doc]').click();</script>"""
        (SITE / "laws" / lid / "text.html").write_text(page(f"{law['title']}: full text", tbody, 2, "Explore Laws"))
        cats = Counter(f["category"] for f in fs)
        overview = " · ".join(f"{n} {CATS[c][0].lower()}" for c, n in cats.most_common(4))
        lb = f"""<div class="crumbs"><a href="index.html">Laws</a> › {e(law['title'])}</div>
<p class="kick">{e(law.get('jurisdiction') or 'Federal')} · {e(law.get('collection') or '')}{f' · c. {law["year"]}' if law.get('year') else ''}</p><h1>{e(law['title'])}</h1>
<p><span class="pill st-det">{e(meta['status'])}</span> <span class="cite">{e(cite)}</span></p>
<p class="meta">Subjects: {", ".join(f'<a href="../subjects/{s}.html">{e(SUBJ_LABEL[s])}</a>' for s in subj[lid])} · {len(secs)} provisions · Last checked {TODAY}</p>
{plain_law_block((PLAIN.get(lid) or {}).get("law")) or purpose_block(secs)}
<div class="kpis glance"><div class="kpi"><div class="l"><i></i>Issues</div><div class="v">{len(fs)}</div><div class="d">{sum(1 for f in fs if f["scores"]["urgency"] >= 7)} high priority</div></div><div class="kpi"><div class="l"><i></i>In the news</div><div class="v">{len(news_by_law.get(lid, []))}</div><div class="d">reports linked</div></div><div class="kpi"><div class="l"><i></i>Court cases</div><div class="v">{len(cases_by_law.get(lid, []))}</div></div><div class="kpi"><div class="l"><i></i>Duties imposed</div><div class="v">{len(OBL.get(lid) or [])}</div></div></div>
<div class="actions"><a class="btn" href="{lid}/text.html">{ICON['book']}Read the full text</a>{f'<a class="btn ghost" href="{lid}/text.html#document">{ICON["file"]}Original document</a>' if pdf else ''}<a class="btn ghost" href="../reform/simulator.html?act={lid}">{ICON['edit']}Simulate a change</a><button class="btn ghost" data-follow="{lid}" data-title="{e(law['title'])}">{ICON['news']}Follow</button></div>
<nav class="tabs"><a href="#connections">Connections</a><a href="#findings">Findings ({len(fs)})</a>{f'<a href="#requires">What it requires ({len(OBL[lid])})</a>' if OBL.get(lid) else ''}<a href="#cases">Cases &amp; Enforcement</a><a href="#news">News</a><a href="#history">History</a><a href="#text">Contents</a><a href="#sources">Sources</a></nav>
<h2 id="connections">How it connects</h2>{conn_map(lid, LINKS[lid] + [("cites", t, n) for t, n in law_out[lid].most_common(8)] + [("cited_by", t, n) for t, n in law_in[lid].most_common(8)], reg, "../")}
<h2 id="findings">Findings</h2>{f'<p class="meta">{e(overview)}</p>' if overview else ''}{''.join(item(f, '../') for f in fs[:40]) or '<p class="empty">None detected.</p>'}
{obl_block(OBL.get(lid), lid, "../") if OBL.get(lid) else ''}
<h2 id="cases">Cases &amp; Enforcement</h2>{law_cases(cases_by_law.get(lid, []), "../")}
<h2 id="news">Law in the news</h2>{news_list(news_by_law.get(lid, []), "../", 20, False, reg)}
<h2 id="history">History</h2>{timeline(V.get(lid, {}), reg, news_by_law.get(lid, []))}
<h2 id="text">Contents</h2><details class="orig"><summary>All {len(secs)} provisions</summary><div class="toc" style="margin-top:10px">{toc}</div></details>
<h2 id="sources">Sources</h2><ul>{src}</ul>"""
        pl_en = ((PLAIN.get(lid) or {}).get("law") or {}).get("en") or {}
        (SITE / "laws" / f"{lid}.html").write_text(page(law["title"], lb, 1, "Explore Laws",
            (pl_en.get("what", "") + " " + pl_en.get("who", "")).strip() or f"Full text of the {law['title']} ({len(secs)} provisions), with {len(fs)} issues found, suggested changes and history.",
            ld=ld_law(law, lid, meta, len(secs))))
        OGT[f"og/laws/{lid}.jpg"] = (law["title"], f"{meta.get('regulator') + ' ' + meta.get('instrument', '') if meta.get('regulator') else (law.get('jurisdiction') or 'Federal') + ' law'}{' · ' + str(law['year']) if law.get('year') else ''}",
                                     f"{len(secs):,} provisions · {len(fs)} issue{'s' if len(fs) != 1 else ''} found" + (" · plain summaries in 5 languages" if (PLAIN.get(lid) or {}).get("law") else ""))

    # ---------- explore laws ----------
    tiles = "".join(f'<div class="card"><h3><a href="../subjects/{s}.html">{e(l)}</a></h3><div class="meta">{len(by_subj.get(s, []))} laws</div></div>'
                    for s, l in [(a, b) for a, b, _ in SUBJECTS] + [("other", "Other")] if by_subj.get(s))
    (SITE / "jurisdictions").mkdir(exist_ok=True)
    by_jur = defaultdict(list)
    for lid, v in reg.items():
        by_jur[v.get("jurisdiction", "Federal")].append(lid)
    jur_tiles = "".join(f'<div class="card"><h3><a href="../jurisdictions/{slugify_j(j)}.html">{e(j)}</a></h3><div class="meta">{len(ids)} laws</div></div>' for j, ids in sorted(by_jur.items(), key=lambda kv: (kv[0] != "Federal", kv[0])))
    for j, ids in by_jur.items():
        lst = "".join(f'<div class="item"><div class="sc">{len(by_law.get(i, []))}</div><div><h3><a href="../laws/{i}.html">{e(reg[i]["title"])}</a></h3><div class="meta">{reg[i].get("year") or ""} · {e(reg[i]["status"])} · {reg[i]["sections"]} provisions</div></div></div>' for i in sorted(ids, key=lambda i: reg[i]["title"]))
        (SITE / "jurisdictions" / f"{slugify_j(j)}.html").write_text(page(j, f'<div class="crumbs"><a href="../laws/index.html">Laws</a> › Jurisdiction</div><h1>{e(j)}</h1><p class="meta">{len(ids)} laws · number shows issues found</p>{lst}', 1, "Explore Laws"))
    rows = "".join(f"<tr data-y='{v.get('year') or ''}' data-t='{e(v['title'].lower())}'><td><a href='{lid}.html'>{e(v['title'])}</a></td><td>{v.get('year') or ''}</td><td class='cite'>{e(v.get('cap') or '')}</td><td class='n'>{len(by_law.get(lid, []))}</td></tr>"
                   for lid, v in sorted(reg.items(), key=lambda kv: kv[1]["title"]))
    (SITE / "laws" / "index.html").write_text(page("Explore laws", f"""<p class="kick">Explore laws</p><h1>Nigerian legislation</h1>
<p class="lede">{len(reg)} laws, {nsec:,} provisions: {", ".join(f"{n} {j}" for j, n in Counter(v.get("jurisdiction", "Federal") for v in reg.values()).most_common())}. See <a href="../coverage.html">coverage</a>.</p>
<form class="search left" role="search">{ICON['search']}<input id="q" type="search" placeholder="Search laws and provisions" aria-label="Search"><button aria-label="Search">{ICON['arrow']}</button></form><div class="res" id="res"></div>
<h2>By jurisdiction</h2><div class="grid4">{jur_tiles}</div><h2>By subject</h2><div class="grid4">{tiles}</div><h2 id="all">All laws <span class="meta" id="lfilt"></span></h2><div class="panel" style="padding:0"><div class="tfilter">{ICON['search']}<input id="lq" type="search" placeholder="Filter by title"></div><table class="sortable"><thead><tr><th>Law</th><th>Year</th><th>Cap.</th><th class="n">Issues</th></tr></thead><tbody id="lrows">{rows}</tbody></table></div>
<script>(function(){{const p=new URLSearchParams(location.search),d=+p.get('decade')||0,rows=[...document.querySelectorAll('#lrows tr')],q=document.getElementById('lq'),lab=document.getElementById('lfilt');
function f(){{const t=(q.value||'').toLowerCase();let n=0;rows.forEach(r=>{{const y=+r.dataset.y||0;const ok=(!d||(y>=d&&y<d+10))&&r.dataset.t.includes(t);r.style.display=ok?'':'none';n+=ok}});lab.innerHTML=d?`· made in the ${{d}}s (${{n}}) <a href="index.html#all">clear</a>`:''}}
if(p.get('q'))q.value=p.get('q');q.oninput=f;f();if(d||p.get('q'))document.getElementById('all').scrollIntoView()}})();</script>""", 1, "Explore Laws"))
    for s, ids in by_subj.items():
        lst = "".join(f'<div class="item"><div class="sc">{len(by_law.get(i, []))}</div><div><h3><a href="../laws/{i}.html">{e(reg[i]["title"])}</a></h3><div class="meta">{reg[i].get("year") or ""} · {reg[i]["sections"]} provisions</div></div></div>'
                      for i in sorted(ids, key=lambda i: -len(by_law.get(i, []))))
        (SITE / "subjects" / f"{s}.html").write_text(page(SUBJ_LABEL[s], f'<div class="crumbs"><a href="../laws/index.html">Laws</a> › Subject</div><h1>{e(SUBJ_LABEL[s])}</h1><p class="meta">{len(ids)} federal laws · number shows findings detected</p>{lst}', 1, "Explore Laws"))

    # ---------- findings ----------
    def prov_html(f):
        sec = next((x for x in laws[f["law_id"]]["sections"] if x["num"] == f["section"]), None)
        if not sec or not _find(sec["text"], f["quote"]):
            body = marked(f["quote"], [(f["quote"], f.get("match"), "#", "")])
            return body.replace('<a class="hl" href="#" title="">', '<span class="hl">').replace("</mark></a>", "</mark></span>")
        html = marked(sec["text"], [(f["quote"], f.get("match"), "#", "")]).replace('<a class="hl" href="#" title="">', '<span class="hl" id="hl">').replace("</mark></a>", "</mark></span>")
        return html

    def detected(f):
        """Plain account of a machine finding before any reading: what triggered it and why that matters."""
        out = []
        if f.get("match"):
            out.append(f'Flagged for the words “{e(f["match"].strip())}”, highlighted in the provision below.')
        if f.get("detail") and f["detail"] != f.get("label"):
            out.append(e(f["detail"].rstrip(".") + "."))
        why = ISSUE_DESC.get(f["category"])
        if why:
            out.append(e(why))
        if f.get("offence"):
            out.append("Breaching it is a criminal offence, so the wording matters more.")
        if not f.get("review"):
            out.append("A full reading of this finding is queued.")
        return " ".join(out)

    def fpage(f):
        law = laws[f["law_id"]]
        rv, r2 = f.get("review") or {}, f.get("second_reader") or {}
        s = f["scores"]
        lab, cls = STATUS[f["status"]]
        sec_link = f'<a href="../laws/{law["id"]}/{slug_sec(f["section"])}.html">{e(secl(f["section"], f["law_id"]))}</a>' if f["section"] else ""
        chk = [("Machine-detected", True), ("First reading", bool(rv)), ("Second reading (adversarial)", bool(f["checks"].get("second_reader"))),
               ("Checked against official text", bool(f["checks"].get("official_text"))), ("Human legal review", False)]
        chks = "".join(f'<span class="chk {"y" if v else ""}">{"✓" if v else "○"} {n}</span>' for n, v in chk)
        dims = [("Reform priority", s["urgency"]), ("Abuse potential", s["abuse_risk"]), ("Practical impact", s["consequence"]), ("Vagueness", s["vagueness"]), ("Obsolescence", s["obsolescence"]), ("Public attention", s.get("attention", 0))]
        same = [x for x in by_law[f["law_id"]] if x["id"] != f["id"]][:5]
        body = f"""<div class="crumbs"><a href="index.html">Findings</a> › <a href="../laws/{law['id']}.html">{e(law['title'])}</a></div>
<p class="kick">{e(f['label'])}{' · Heightened review' if f.get('escalated') else ''}</p><h1>{e(headline(f))}</h1>
<p><span class="pill {cls}">{lab}</span>{'<span class="pill st-off">Creates an offence</span>' if f['offence'] else ''}<span class="cite">{e(law['title'])}{', ' if sec_link else ''}</span>{sec_link}</p>
<div class="grid2"><div>
{f'<h2>What is wrong</h2><p>{e(rv["what_is_wrong"])}</p>' if rv.get('what_is_wrong') else f'<h2>What was detected</h2><p>{detected(f)}</p>'}
{f'<h2>Why it matters</h2><p>{e(rv["why_it_matters"])}</p>' if rv.get('why_it_matters') else ''}
{f'<p><b>Constitutional tension:</b> {e(rv["constitutional_tension"])}</p>' if rv.get('constitutional_tension') else ''}
<h2>What the law says</h2>{f'<p class="meta">{e(law["title"])}, {sec_link}</p>' if f.get("other_law") else ''}<div class="statute focus" id="prov">{prov_html(f)}</div><p class="meta"><a href="../laws/{law['id']}/{slug_sec(f['section'] or '')}.html">Open the provision</a></p>
<script>(function(){{const b=document.getElementById('prov'),h=document.getElementById('hl');if(b&&h&&b.scrollHeight>b.clientHeight)b.scrollTop=h.offsetTop-90}})()</script>
{f'<p class="meta" style="margin-top:14px"><a href="../laws/{f["other_law"]}.html">{e(f.get("other_law_title") or "")}</a>, <a href="../laws/{f["other_law"]}/{slug_sec(f["other_section"])}.html">{e(secl(f["other_section"]))}</a></p><div class="statute">{e(f.get("other_quote", ""))}</div>' if f.get("other_law") else ''}
{f'<h2>Which is likely to prevail</h2><p>{e(rv["which_prevails"])}</p>' if rv.get('which_prevails') else ''}
{fix_block(f, next((x["text"] for x in law["sections"] if x["num"] == f["section"]), ""))}
{f'<h2>Counter-view</h2><p>{e(r2.get("reason",""))}</p>' if r2 and f["status"] == "disputed" else ''}
<h2>How it has been used</h2>{courts_block(cases_by_sec.get((law["id"], re.sub(r"^Sch\.", "", f["section"] or "_")), []), "../")}
</div><aside><h3 class="rule">Assessment</h3>{''.join(f'<div style="display:flex;justify-content:space-between;border-bottom:1px solid var(--line);padding:7px 0;font-size:14px"><span>{n}</span><b>{v:g}/10</b></div>' for n, v in dims)}
<p class="meta" style="margin-top:8px">Attention: {s.get("news", 0)} news report{"s" if s.get("news", 0) != 1 else ""} on this law in six years, {s.get("news_misuse", 0)} about arrests, charges, misuse or court action; {s.get("judgments", 0)} published judgment{"s" if s.get("judgments", 0) != 1 else ""} citing the provision.</p>
<h3 class="rule">How sure we are</h3><div class="checks">{chks}</div>
<h3 class="rule">Check the source</h3><ul>{"".join(f'<li><a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a></li>' for x in law["sources"])}</ul>
<p><button class="linkbtn" data-report="finding" data-target="{f['id']}">Report a mistake in this finding</button></p>
<h3 class="rule">More in this law</h3>{''.join(item(x, '../') for x in same) or '<p class="empty">None.</p>'}</aside></div>"""
        return page(headline(f), body, 1, "Findings", f"{law['title']}{', ' + secl(f['section'], f['law_id']) if f['section'] else ''}: {rv.get('what_is_wrong') or f.get('detail') or f['label']}",
                    ld={"@context": "https://schema.org", "@type": "Article", "headline": headline(f)[:110], "about": {"@type": "Legislation", "name": law["title"]},
                        "author": {"@type": "Organization", "name": NAME}, "dateModified": date.today().isoformat(), "description": (rv.get("what_is_wrong") or f.get("detail") or "")[:300]})

    for f in F:
        (SITE / "findings" / f"{f['id']}.html").write_text(fpage(f))
        search.append({"t": headline(f) + f" — {f['law_title']}", "u": f"findings/{f['id']}.html", "k": "Finding", "s": f["quote"][:50]})
    # ---------- issues: every law that suffers from each issue ----------
    (SITE / "issues").mkdir()
    law_count = {c: len({x["law_id"] for x in v} | {x["other_law"] for x in v if x.get("other_law")}) for c, v in by_cat.items()}

    def issue_card(c, r, big=False):
        v = by_cat[c]
        hi = sum(1 for x in v if x["scores"]["urgency"] >= 7)
        mx_l = max(law_count.values()) if law_count else 1
        return f"""<a class="card icard" href="{r}issues/{c}.html"><div class="ihead"><span class="ic">{ICON.get(ISSUE_ICON.get(theme_of(c), 'alert'), ICON['alert'])}</span><span class="meta">{e(theme_of(c))}</span></div>
<h3>{e(CATS[c][0])}</h3><div class="inum"><b data-count="{law_count[c]}">{law_count[c]:,}</b> law{'s' if law_count[c] != 1 else ''}<span>{len(v):,} provision{'s' if len(v) != 1 else ''}{f' · {hi} high priority' if hi else ''}</span></div>
<div class="meter"><i style="--w:{100 * law_count[c] / mx_l:.0f}%"></i></div>{f'<p>{e(ISSUE_DESC.get(c, ""))}</p>' if big else ''}</a>"""

    for c, v in by_cat.items():
        laws_c = defaultdict(list)
        for x in v:
            laws_c[x["law_id"]].append(x)
            if x.get("other_law") in reg:
                laws_c[x["other_law"]].append(x)
        rows = ""
        for lid, fs in sorted(laws_c.items(), key=lambda kv: (-max(x["scores"]["urgency"] for x in kv[1]), -len(kv[1]))):
            top = max(x["scores"]["urgency"] for x in fs)
            secs = ", ".join(f'<a href="../findings/{x["id"]}.html">{e(secl(x["section"] if x["law_id"] == lid else x.get("other_section"), lid)) if (x["section"] if x["law_id"] == lid else x.get("other_section")) else "whole Act"}</a>' for x in fs[:10]) + (f" +{len(fs) - 10}" if len(fs) > 10 else "")
            att = max(x["scores"].get("attention", 0) for x in fs)
            rows += f'<tr data-t="{e(reg[lid]["title"].lower())}"><td><a href="../laws/{lid}.html">{e(reg[lid]["title"])}</a><div class="meta">{e(reg[lid].get("jurisdiction", "Federal"))}{" · " + str(reg[lid]["year"]) if reg[lid].get("year") else ""}</div></td><td>{secs}</td><td class="n">{len(fs)}</td><td class="n">{sum(1 for x in fs if x.get("fix")) or "–"}</td><td class="n">{"<span class=\"att\" title=\"Public attention\">" + format(att, "g") + "</span>" if att else "–"}</td><td class="n"><span class="sc {urg_cls(top)}">{top:g}</span></td></tr>'
        others = "".join(issue_card(x, "../") for x in sorted(by_cat, key=lambda x: -law_count[x]) if x != c and theme_of(x) == theme_of(c))[:20000]
        body = f"""<div class="crumbs"><a href="index.html">Issues</a> › {e(theme_of(c))}</div><div class="phead"><div><p class="kick">{e(theme_of(c))}</p><h1>{e(CATS[c][0])}</h1>
<p class="lede">{e(ISSUE_DESC.get(c, ""))}</p></div></div>
<div class="kpis k3"><div class="kpi"><div class="l"><i></i>Laws affected</div><div class="v" data-count="{len(laws_c)}">{len(laws_c):,}</div></div>
<div class="kpi"><div class="l"><i></i>Provisions</div><div class="v" data-count="{len(v)}">{len(v):,}</div></div>
<div class="kpi"><div class="l"><i></i>High priority</div><div class="v" data-count="{sum(1 for x in v if x['scores']['urgency'] >= 7)}">{sum(1 for x in v if x['scores']['urgency'] >= 7):,}</div></div></div>
<div class="panel" style="margin-top:14px;padding:0"><div class="tfilter">{ICON['search']}<input type="search" placeholder="Filter these laws" oninput="const q=this.value.toLowerCase();this.closest('.panel').querySelectorAll('tr[data-t]').forEach(r=>r.style.display=r.dataset.t.includes(q)?'':'none')"></div>
<table class="sortable"><thead><tr><th>Law</th><th>Where</th><th class="n">Provisions</th><th class="n">Fix drafted</th><th class="n">Attention</th><th class="n">Priority</th></tr></thead><tbody>{rows}</tbody></table></div>
{f'<h2>Related issues</h2><div class="grid3">{others}</div>' if others else ''}"""
        (SITE / "issues" / f"{c}.html").write_text(page(CATS[c][0], body, 1, "Issues", f"{ISSUE_DESC.get(c, '')} {len(laws_c)} Nigerian laws affected, {len(v)} provisions."))
        OGT[f"og/issues/{c}.jpg"] = (CATS[c][0], theme_of(c), f"{len(laws_c):,} laws affected · {len(v):,} provisions")
        search.append({"t": CATS[c][0], "u": f"issues/{c}.html", "k": "Issue", "s": f"{len(laws_c)} laws"})
    themes_html = ""
    for t, cs in THEMES:
        present = [c for c in cs if c in by_cat] + ([c for c in by_cat if theme_of(c) == t and c not in cs] if t == "Drafting" else [])
        if present:
            themes_html += f'<h2>{e(t)}</h2><div class="grid3">{"".join(issue_card(c, "../", True) for c in sorted(present, key=lambda c: -law_count[c]))}</div>'
    tot_laws = len({x["law_id"] for x in F})
    (SITE / "issues" / "index.html").write_text(page("Issues", f"""<div class="phead"><div><p class="kick">Issues</p><h1>What is wrong, across the law</h1>
<p class="lede">Every kind of defect we look for, and how many laws have it.</p></div></div>
<div class="kpis k3"><div class="kpi"><div class="l"><i></i>Issue types found</div><div class="v" data-count="{len(by_cat)}">{len(by_cat)}</div></div><div class="kpi"><div class="l"><i></i>Laws with at least one issue</div><div class="v" data-count="{tot_laws}">{tot_laws:,}</div></div><div class="kpi"><div class="l"><i></i>Provisions flagged</div><div class="v" data-count="{len(F)}">{len(F):,}</div></div></div>
{themes_html}""", 1, "Issues"))

    # clusters: category x law
    clusters = defaultdict(list)
    for f in F:
        clusters[(f["category"], f["law_id"])].append(f)
    cl = sorted(clusters.items(), key=lambda kv: -(max(x["scores"]["urgency"] for x in kv[1]) + 0.15 * min(len(kv[1]), 10)))

    PHRASE = {"vague_offence": "{n} offence{s} rest on undefined words", "warrantless_power": "{n} power{s} to act without a warrant",
              "unfettered_discretion": "{n} provision{s} give open-ended discretion", "eroded_penalty": "{n} fine{s} too low to deter today",
              "reverse_burden": "{n} provision{s} shift the burden of proof to the accused", "immunity": "{n} provision{s} shield officials from suit",
              "ouster": "Courts shut out of review", "death_penalty": "{n} offence{s} carry the death penalty", "corporal_punishment": "{n} provision{s} allow whipping or caning",
              "military_era": "Still refers to military-era bodies", "colonial_era": "Still refers to colonial institutions", "obsolete_currency": "Sums still stated in pounds and shillings",
              "spent_deadline": "{n} deadline{s} that have already passed", "fine_excessive": "{n} fine{s} that may be disproportionate", "broken_xref": "{n} reference{s} to sections that do not exist", "unused_definition": "{n} defined term{s} never used",
              "unresolved_law": "Refers to laws we do not yet hold", "old_instrument": "Cites Decrees and Ordinances by their old form", "hard_labour": "Still provides for hard labour", "text_slip": "Drafting slips"}

    SHORT = {"unfettered_discretion": "Open-ended discretion", "eroded_penalty": "Fines too low today", "unresolved_law": "Refs to missing laws",
             "reverse_burden": "Reversed burden of proof", "warrantless_power": "Without a warrant", "immunity": "Immunity from suit",
             "spent_deadline": "Deadlines passed", "broken_xref": "Broken cross-references", "vague_offence": "Vague offences",
             "unused_definition": "Unused definitions", "death_penalty": "Death penalty", "old_instrument": "Old Decree references",
             "military_era": "Military-era bodies", "fine_excessive": "Possibly excessive fines", "corporal_punishment": "Whipping or caning", "colonial_era": "Colonial institutions"}

    def cluster_card(key, fs, r):
        cat, lid = key
        fs = sorted(fs, key=lambda x: -x["scores"]["urgency"])
        top = fs[0]["scores"]["urgency"]
        n = len(fs)
        secs = ", ".join(f'<a href="{r}findings/{x["id"]}.html">{e(secl(x["section"], lid))}</a>' for x in fs[:6] if x["section"]) + (f" +{n - 6}" if n > 6 else "")
        return f"""<div class="item"><div class="sc {urg_cls(top)}" title="Reform priority, out of 10">{top:g}</div><div><h3><a href="{r}findings/{fs[0]['id']}.html">{e(reg[lid]['title'])}: {e(PHRASE.get(cat, CATS[cat][0]).format(n=n, s='' if n == 1 else 's'))}</a></h3>
<div class="meta"><a class="pill" href="{r}issues/{cat}.html">{e(SHORT.get(cat, CATS[cat][0]))}</a>{secs}</div>{excerpt(fs[0])}</div></div>"""

    def ckey(kv):
        fs = kv[1]
        return (-max(x["scores"]["urgency"] for x in fs), -max(x["scores"].get("attention", 0) for x in fs), -len(fs))

    cat_rows = "".join(f'<div><a href="#{c}">{e(CATS[c][0])}</a><span class="b" style="width:{min(100, 100 * len(v) / max(len(x) for x in by_cat.values())):.0f}%"></span><span>{len(v)}</span></div>'
                       for c, v in sorted(by_cat.items(), key=lambda kv: -len(kv[1])))
    bands = (("high", "High", lambda u: u >= 7, 30), ("medium", "Medium", lambda u: 5 <= u < 7, 25), ("low", "Low", lambda u: u < 5, 15))
    band_html, chips = "", ""
    for k, lab, ok, lim in bands:
        cs = sorted(((key, fs) for key, fs in clusters.items() if ok(max(x["scores"]["urgency"] for x in fs))), key=ckey)
        if not cs:
            continue
        nprov = sum(len(fs) for _, fs in cs)
        chips += f'<a class="chip" href="#{k}">{lab} <b>{nprov:,}</b></a>'
        band_html += (f'<h2 id="{k}">{lab} priority <span class="meta">{nprov:,} provisions in {len({key[1] for key, _ in cs}):,} laws</span></h2>'
                      + "".join(cluster_card(key, fs, "../") for key, fs in cs[:lim])
                      + (f'<p class="meta" style="margin-top:10px">{len(cs) - lim:,} more groups. Browse by issue below.</p>' if len(cs) > lim else ""))
    (SITE / "findings" / "index.html").write_text(page("Findings", f"""<p class="kick">Findings</p><h1>What needs fixing</h1>
<p class="lede">{len(checked)} have been machine cross-checked; the rest are machine-detected and awaiting review. Grouped by law and issue.</p>
<div class="chips" style="justify-content:flex-start">{chips}<a class="chip" href="#issues">By issue</a></div>
{band_html}
<h2 id="issues">By issue</h2><div class="grid3">{''.join(issue_card(c, '../') for c in sorted(by_cat, key=lambda c: -law_count[c]))}</div>""", 1, "Findings"))

    # ---------- home ----------
    hist = Counter((reg[f["law_id"]].get("year") or 0) // 10 * 10 for f in F if reg[f["law_id"]].get("year"))
    decades = sorted(d for d in hist if d >= 1900)
    mx = max(hist.values()) if hist else 1
    dec_bars = "".join(f'<div><span>{d}s</span><span class="b" style="width:{100 * hist[d] / mx:.0f}%"></span><span>{hist[d]}</span></div>' for d in decades)
    colonial = sum(1 for v in reg.values() if (v.get("year") or 9999) < 1960)
    tools = [("Legal Time Machine", "See what a law said on any date and how it changed.", "intelligence/time-machine.html"),
             ("Discretion &amp; Safeguards Index", "Every statutory power, who holds it and what checks it.", "intelligence/powers.html"),
             ("Law in Practice", "How often a law is used in court and enforcement, and how cases end.", "cases.html"),
             ("Legislative Impact Simulator", "Change a provision and see what else breaks.", "reform/simulator.html"),
             ("One Country, Different Laws", "Compare how the 36 states and the FCT treat the same issue.", "intelligence.html#states")]
    seen_c, home_cl = set(), []
    for k, v in cl:
        if k[0] not in seen_c and k[0] not in ("unresolved_law", "text_slip", "unused_definition"):
            seen_c.add(k[0]); home_cl.append((k, v))
        if len(home_cl) == 6:
            break
    tools = [("clock", "Legal Time Machine", "Read a law as it stood on any date.", "intelligence/time-machine.html"),
             ("shield", "Powers &amp; safeguards", "Who holds which powers, and what checks them.", "intelligence/powers.html"),
             ("court", "Law in practice", "How often laws are used in court, and how cases end.", "cases.html"),
             ("edit", "Impact simulator", "Change a section and see what else breaks.", "reform/simulator.html"),
             ("map", "One country, different laws", "How the states treat the same issue.", "intelligence.html#states"),
             ("news", "Law in the news", "Reporting linked to the laws it is about.", "news.html")]
    pri = Counter("High" if f["scores"]["urgency"] >= 7 else "Medium" if f["scores"]["urgency"] >= 5 else "Low" for f in F)
    INVh = load_json(DATA / "inventory.json", {"items": {}})["items"]
    n_reg = sum(1 for v in reg.values() if v.get("regulator"))
    n_laws = len(reg) - n_reg
    top_laws = sorted(by_law.items(), key=lambda kv: (-max(x["scores"]["urgency"] for x in kv[1]), -len(kv[1])))[:10]
    dec_pairs = [(f"{d}s", hist[d]) for d in decades]
    cat_top = sorted(by_cat.items(), key=lambda kv: -len(kv[1]))[:8]
    mxc = max((len(v) for _, v in cat_top), default=1)
    jur = Counter(v.get("jurisdiction", "Federal") for v in reg.values())
    news_top = Counter(a["law_id"] for a in NEWS if a["law_id"] in reg and (a.get("date") or "0")[:4] >= str(date.today().year - 6)).most_common(8)
    home = f"""<div class="phead"><div><p class="kick">Overview</p><h1>The state of Nigerian law</h1><p class="lede">An analysis of all Nigerian laws.</p></div>
<div class="chips"><a class="chip" href="intelligence/time-machine.html">Set a research date</a><a class="chip" href="coverage.html">Coverage</a></div></div>
<div class="kpis">
<div class="kpi"><div class="l"><i></i>Laws</div><div class="v">{n_laws:,}</div><div class="d">{f'plus {n_reg:,} regulators\' rules and circulars' if n_reg else ', '.join(f'{n} {j}' for j, n in jur.most_common(2))}</div></div>
<div class="kpi"><div class="l"><i></i>Provisions</div><div class="v">{nsec:,}</div></div>
<div class="kpi"><div class="l"><i></i>Issues detected</div><div class="v">{len(F):,}</div><div class="d">{pri.get('High', 0):,} high priority</div></div>
<div class="kpi"><div class="l"><i></i>Cross-checked</div><div class="v">{len(checked):,}</div><div class="d">two AI readings agree</div></div>
<div class="kpi"><div class="l"><i></i>Judgments linked</div><div class="v">{len(CASES):,}</div><div class="d">Supreme Court, Appeal and more</div></div>
<div class="kpi"><div class="l"><i></i>Powers mapped</div><div class="v">{len(P):,}</div><div class="d">across {len(set(p['institution'] for p in P))} institutions</div></div></div>
<div class="g g21" style="margin-top:12px"><div class="panel"><h2>Issues by decade the law was made</h2>{col_chart(dec_pairs, links=[f"laws/index.html?decade={d}" for d in decades])}</div>
<div class="panel"><h2>Issues by priority</h2><div class="sub">Out of 10</div>{donut([("High (7+)", pri.get('High', 0), "var(--c1)", "findings/index.html#high"), ("Medium (5–7)", pri.get('Medium', 0), "var(--c2)", "findings/index.html#medium"), ("Low", pri.get('Low', 0), "var(--c3)", "findings/index.html#low")], "issues")}</div></div>
<div class="sechead"><h2>Issues across the law</h2><a href="issues/index.html">All {len(by_cat)} issue types →</a></div>
<div class="grid3">{''.join(issue_card(c, '') for c in sorted((c for c in by_cat if c not in ("unused_definition", "text_slip")), key=lambda c: (-sum(x["scores"]["urgency"] >= 7 for x in by_cat[c]), -law_count[c]))[:9])}</div>
<div class="g g2" style="margin-top:12px"><div class="panel"><h2>Laws affected, by issue</h2><div class="bars">{''.join(f'<a class="brow" href="issues/{c}.html" title="{e(CATS[c][0])}"><span>{e(SHORT.get(c, CATS[c][0]))}</span><span class="b" style="--w:{100 * law_count[c] / max(law_count.values()):.0f}%"></span><span>{law_count[c]:,}</span></a>' for c in sorted(by_cat, key=lambda c: -law_count[c])[:10])}</div></div>
<div class="panel" style="padding:0"><div style="padding:18px 18px 4px"><h2>Laws with the most serious issues</h2></div>
<table><tr><th>Law</th><th class="n">Issues</th><th class="n">Top priority</th></tr>{''.join(f'<tr class="rowlink" onclick="location.href=this.querySelector(\'a\').href"><td><a href="laws/{l}.html">{e(reg[l]["title"])}</a></td><td class="n">{len(fs)}</td><td class="n"><span class="sc {urg_cls(max(x["scores"]["urgency"] for x in fs))}">{max(x["scores"]["urgency"] for x in fs):g}</span></td></tr>' for l, fs in top_laws)}</table></div></div>
<div class="g g2" style="margin-top:12px"><div class="panel"><h2>Coverage</h2><div class="sub">Laws held, by jurisdiction</div>{donut([(j, n, c, f"jurisdictions/{slugify_j(j)}.html") for (j, n), c in zip(jur.most_common(4), ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)"])], "laws")}
<p class="meta" style="margin-top:14px"><a href="coverage.html">Full coverage</a></p></div>
<div class="panel"><h2>Most in the news</h2><div class="sub">Laws named in reporting over the last six years</div><div class="bars">{''.join(f'<a class="brow" href="laws/{l}.html#news"><span>{e(reg[l]["title"][:44])}</span><span class="b" style="--w:{100 * n / max(1, news_top[0][1]):.0f}%"></span><span>{n:,}</span></a>' for l, n in news_top) or '<p class="empty">None yet.</p>'}</div></div></div>
<h2>Tools</h2><div class="grid3">{''.join(f'<a class="card" href="{u}"><div class="ic">{ICON[i]}</div><h3>{n}</h3><p>{d}</p></a>' for i, n, d, u in tools)}</div>
{f'<div class="sechead"><h2>News &amp; alerts</h2><a href="news.html">All alerts →</a></div><div class="panel">{news_list([a for a in NEWS if (a.get("review") or {}).get("assessment") in ("problematic", "questionable")][:4] + [a for a in NEWS if (a.get("review") or {}).get("assessment") not in ("problematic", "questionable")][:2], "", 6, True, reg)}</div>' if NEWS else ''}
<h2>Browse by subject</h2><div class="chips">{''.join(f'<a class="chip" href="subjects/{s}.html">{e(SUBJ_LABEL[s])} · {len(by_subj[s])}</a>' for s in sorted(by_subj, key=lambda s: -len(by_subj[s])) if s != "other")}</div>"""
    (SITE / "index.html").write_text(page("Understand Nigerian law", home, 0, None, None, ld=[
        {"@context": "https://schema.org", "@type": "Organization", "name": NAME, "url": seo.BASE + "/", "logo": seo.BASE + "/icon-512.png",
         "description": "Analysis of Nigerian legislation: issues, suggested amendments, use in practice and compliance duties."},
        {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": seo.BASE + "/",
         "potentialAction": {"@type": "SearchAction", "target": seo.BASE + "/laws/index.html?q={search_term_string}", "query-input": "required name=search_term_string"}},
        {"@context": "https://schema.org", "@type": "Dataset", "name": "Nigerian legislation, issues and suggested amendments", "url": seo.BASE + "/",
         "description": f"{len(reg):,} Nigerian laws and regulators' instruments, {nsec:,} provisions and {len(F):,} issues found, with suggested amendments.",
         "creator": {"@type": "Organization", "name": NAME}, "spatialCoverage": "Nigeria", "inLanguage": ["en", "pcm", "ha", "yo", "ig"]}]))


    # ---------- Discretion & Safeguards Index ----------
    (SITE / "institutions").mkdir()
    (SITE / "intelligence").mkdir()
    by_inst = defaultdict(list)
    for p in P:
        by_inst[p["institution"]].append(p)
    bands = [("Very broad (80–100)", 80, 101), ("Broad (60–79)", 60, 80), ("Narrower (below 60)", 0, 60)]
    cols = [("None found", 0, 1), ("Weak (1–33)", 1, 34), ("Some (34–66)", 34, 67), ("Strong (67–100)", 67, 101)]
    cells = [[sum(1 for p in P if blo <= p["breadth"] < bhi and clo <= p["safeguard_score"] < chi) for _, clo, chi in cols] for _, blo, bhi in bands]
    mx = max((n for r_ in cells for n in r_), default=1) or 1
    grid = '<div class="heat"><div class="hx">Breadth ↓ · Safeguards →</div>' + "".join(f'<div class="hc">{c.split(" (")[0]}</div>' for c, _, _ in cols)
    for (bl, _, _), r_ in zip(bands, cells):
        grid += f'<div class="hr">{bl.split(" (")[0]}</div>' + "".join(f'<div class="hv" style="--a:{0.06 + 0.5 * n / mx:.2f}">{n:,}</div>' for n in r_)
    grid += "</div>"
    no_court = [p for p in P if p["category"] in ("liberty", "search_entry", "property") and not p["safeguards"].get("warrant_or_court")]
    cat_secs = ""
    for c, lab in CAT_LABEL.items():
        ps = [p for p in P if p["category"] == c]
        if ps:
            cat_secs += f'<h2 id="{c}">{e(lab)} <span class="meta">({len(ps)})</span></h2>' + "".join(power_row(p, "../") for p in ps[:60])
    inst_rows = "".join(f'<tr><td><a href="../institutions/{inst_slug(i)}.html">{e(i)}</a></td><td>{len(ps)}</td><td>{sum(1 for p in ps if p["category"] in ("liberty","search_entry","property"))}</td><td>{sum(1 for p in ps if p["without_warrant"])}</td></tr>'
                        for i, ps in sorted(by_inst.items(), key=lambda kv: -len(kv[1])))
    idx = f"""<div class="crumbs"><a href="../intelligence.html">Intelligence</a> › Discretion &amp; Safeguards Index</div><p class="kick">Discretion &amp; Safeguards Index</p>
<h1>Who can do what, and what checks it</h1><p class="lede">{len(P)} statutory powers found so far in federal Acts, each with the exact wording and the safeguards written into the same provision: warrant or court order, reasons, notice, hearing, time limit, appeal and oversight.</p>
<p class="meta">Extraction is rule-based and incomplete. A broad power is not evidence of misuse; documented use is shown separately under Cases &amp; Enforcement. Safeguards elsewhere in an Act or in other laws are not yet counted.</p>
<h2>Breadth against safeguards</h2>{grid}
<h2>Search, seizure and arrest without prior court approval <span class="meta">({len(no_court)})</span></h2>{''.join(power_row(p, '../') for p in no_court[:40])}
<h2>By institution</h2><table><tr><th>Institution</th><th>Powers</th><th>Liberty, search or property</th><th>Without warrant</th></tr>{inst_rows}</table>
<h2>By type of power</h2><div class="bars">{''.join(f'<div><a href="#{c}">{e(l)}</a><span class="b" style="width:{100*sum(1 for p in P if p["category"]==c)/max(1,max(Counter(p["category"] for p in P).values()) if P else 1):.0f}%"></span><span>{sum(1 for p in P if p["category"]==c)}</span></div>' for c, l in CAT_LABEL.items())}</div>
{cat_secs}"""
    (SITE / "intelligence" / "powers.html").write_text(page("Discretion & Safeguards Index", idx, 1, "Intelligence"))
    for i, ps in by_inst.items():
        laws_i = Counter(p["law_title"] for p in ps)
        body = f"""<div class="crumbs"><a href="../intelligence/powers.html">Discretion &amp; Safeguards Index</a> › Institution</div><p class="kick">Institution profile</p><h1>{e(i)}</h1>
<p class="lede">{len(ps)} statutory powers found in {len(laws_i)} federal Act{'s' if len(laws_i) != 1 else ''}.</p>
<div class="bars">{''.join(f'<div><span>{e(CAT_LABEL[c])}</span><span class="b" style="width:{100*n/len(ps):.0f}%"></span><span>{n}</span></div>' for c, n in Counter(p["category"] for p in ps).most_common())}</div>
<h2>Powers</h2>{''.join(power_row(p, '../') for p in ps)}<h2>How these powers have been used</h2><p class="empty">No enforcement records linked yet.</p>"""
        (SITE / "institutions" / f"{inst_slug(i)}.html").write_text(page(i, body, 1, "Intelligence"))
        search.append({"t": i, "u": f"institutions/{inst_slug(i)}.html", "k": "Institution", "s": f"{len(ps)} statutory powers"})


    # ---------- Legal Time Machine ----------
    tmdata = []
    for lid, v in reg.items():
        vv = V.get(lid, {})
        if v.get("regulator"):
            continue  # circulars are not Acts; they would swamp the Acts view
        am = sorted({a.get("year") for lst in vv.get("provisions", {}).values() for a in lst if a.get("year")}
                    | {ev["year"] for ev in vv.get("events", []) if ev.get("type") == "amendment" and ev.get("year")})
        stt = str(v.get("status", ""))
        gone = stt.lower().startswith(("superseded", "repealed"))
        yrs = re.findall(r"(?:19|20)\d\d", stt)
        fm = re.search(r"from[^0-9]*(?:\d{1,2} \w+ )?((?:19|20)\d\d)", stt)
        x = int(fm.group(1)) if fm else (int(yrs[-1]) if yrs else None)
        tmdata.append({"t": v["title"], "u": f"laws/{lid}.html", "s": v.get("year"), "b": 2004 if v.get("collection") == "LFN 2004" else v.get("year"), "a": am, "r": gone and not x, "x": x if gone else None})
    (SITE / "time.json").write_text(json.dumps(tmdata, ensure_ascii=False, separators=(",", ":")))
    made = Counter(x["s"] for x in tmdata if x["s"])
    amyrs = Counter(y for x in tmdata for y in x["a"])
    y0, y1 = 1900, date.today().year
    mxm = max(made.values()) if made else 1
    hist = "".join(f'<i data-y="{y}" style="height:{4 + 60 * made.get(y, 0) / mxm:.0f}px;left:{100 * (y - y0) / (y1 - y0):.2f}%" title="{y}: {made.get(y, 0)} Acts in force from this year{", " + str(amyrs[y]) + " amended" if amyrs.get(y) else ""}"></i>' for y in range(y0, y1 + 1) if made.get(y) or amyrs.get(y))
    tmb = f"""<div class="crumbs"><a href="../intelligence.html">Intelligence</a> › Legal Time Machine</div>
<div class="tm-hero glass"><div class="tm-top"><div><p class="kick">Legal Time Machine</p><h1 class="tm-h">The law as it stood in <span id="ybig">{y1}</span></h1>
<p class="lede">Which laws were in force, made or amended in any year since 1900.</p></div>
<div class="tm-ctl"><button class="btn ghost" id="play">{ICON['play']}<span>Play</span></button><button class="btn" id="apply">{ICON['clock']}<span>Apply to every page</span></button></div></div>
<div class="tm-scale"><div class="tm-hist" id="hist">{hist}</div><input type="range" id="yr" min="{y0}" max="{y1}" value="{y1}" aria-label="Year"><div class="tl-ticks">{''.join(f'<span style="left:{100 * (y - y0) / (y1 - y0):.1f}%">{y}</span>' for y in range(y0, y1 + 1, 20))}</div></div>
<p class="meta" id="cur"></p></div>
<div class="kpis k4" id="tmk" style="margin-top:14px"></div>
<nav class="tabs seg" style="margin-top:18px"><a href="#" class="on" data-l="made">Made that year</a><a href="#" data-l="changed">Amended or repealed that year</a><a href="#" data-l="inforce">In force</a><a href="#" data-l="later">Wording from later only</a></nav>
<div class="panel" style="padding:0"><div class="tfilter">{ICON['search']}<input id="tq2" type="search" placeholder="Filter"></div><div id="tmres" class="tmlist"></div></div>
<h2>What this can and cannot tell you yet</h2><p class="meta">Dates come from each Act's commencement line, the 2004 consolidation and amending Acts we hold. Wording before 2004, and consolidated wording after an amendment, are not yet held; where that matters, pages say so instead of guessing.</p>
<script>
(async function(){{const d=await (await fetch('../time.json')).json();const R=document.getElementById('yr'),Y=document.getElementById('ybig'),K=document.getElementById('tmk'),L=document.getElementById('tmres'),Q=document.getElementById('tq2'),cur=document.getElementById('cur');let list='made',timer=null,saved=null;try{{saved=localStorage.getItem('nlc_year')}}catch(e){{}}
if(saved)R.value=saved;
function sets(y){{const inforce=d.filter(x=>x.s&&x.s<=y&&!x.r&&!(x.x&&x.x<=y)),made=d.filter(x=>x.s===y),changed=d.filter(x=>x.a.includes(y)||x.x===y),later=inforce.filter(x=>x.b>y),unknown=d.filter(x=>!x.s);return{{inforce,made,changed,later,unknown}}}}
function kpi(l,v,sub){{return `<div class="kpi"><div class="l"><i></i>${{l}}</div><div class="v">${{v.toLocaleString()}}</div><div class="d">${{sub}}</div></div>`}}
function render(){{const y=+R.value;Y.textContent=y;const S=sets(y);K.innerHTML=kpi('In force',S.inforce.length,'Acts we hold')+kpi('Made',S.made.length,'came into force in '+y)+kpi('Amended or repealed',S.changed.length,'in '+y)+kpi('Later wording only',S.later.length,'earlier text not held');
document.querySelectorAll('#hist i').forEach(i=>i.classList.toggle('on',+i.dataset.y===y));R.style.setProperty('--p',(100*(y-R.min)/(R.max-R.min))+'%');
const q=(Q.value||'').toLowerCase();const items=S[list].filter(x=>x.t.toLowerCase().includes(q));L.innerHTML=items.slice(0,300).map(x=>`<a class="tmrow" href="../${{x.u}}#history"><span>${{x.t}}</span><span class="meta">${{x.s||'date unknown'}}${{x.a.length?' · amended '+x.a.join(', '):''}}</span></a>`).join('')||'<p class="empty" style="margin:14px">Nothing recorded for '+y+'.</p>';
cur.innerHTML=saved?`Every law and provision page is set to <b>${{saved}}</b>. <a href="#" id="clr">Clear</a>`:'Set a year and apply it to see each page as it stood then.';const c=document.getElementById('clr');if(c)c.onclick=e=>{{e.preventDefault();try{{localStorage.removeItem('nlc_year')}}catch(_){{}};saved=null;render()}}}}
R.oninput=render;Q.oninput=render;document.querySelectorAll('[data-l]').forEach(t=>t.onclick=e=>{{e.preventDefault();list=t.dataset.l;document.querySelectorAll('[data-l]').forEach(x=>x.classList.toggle('on',x===t));render()}});
document.getElementById('hist').onclick=e=>{{const i=e.target.closest('i');if(i){{R.value=i.dataset.y;render()}}}};
document.getElementById('apply').onclick=()=>{{try{{localStorage.setItem('nlc_year',R.value)}}catch(e){{}};saved=R.value;render()}};
document.getElementById('play').onclick=function(){{if(timer){{clearInterval(timer);timer=null;this.querySelector('span').textContent='Play';return}}if(+R.value>=+R.max)R.value=1960;this.querySelector('span').textContent='Pause';timer=setInterval(()=>{{if(+R.value>=+R.max){{clearInterval(timer);timer=null;document.querySelector('#play span').textContent='Play';return}}R.value=+R.value+1;render()}},140)}};
render()}})();
</script>"""
    (SITE / "intelligence" / "time-machine.html").write_text(page("Legal Time Machine", tmb, 1, "Intelligence"))
    # ---------- honest feature pages ----------
    def feature(title, kick, intro, sections, on):
        return page(title, f'<p class="kick">{kick}</p><h1>{title}</h1><p class="lede">{intro}</p>' + "".join(f'<h2 id="{i}">{h}</h2><p>{p}</p><p class="empty">{st}</p>' for i, h, p, st in sections), 0, on)
    (SITE / "intelligence.html").write_text(feature("Intelligence", "Intelligence", "Tools that read across every law we hold.", [
        ("time", '<a href="intelligence/time-machine.html">Legal Time Machine</a>', "Pick a date and read the law as it stood then, with commencement, consolidation, amendments and replacement on a timeline.", "Older and later wording is added as amending Acts are acquired."),
        ("powers", '<a href="intelligence/powers.html">Discretion &amp; Safeguards Index</a>', f"A catalogue of statutory powers: who holds them, what triggers them, and whether notice, warrants, reasons, appeal or oversight apply. {len(P)} powers across {len(by_inst)} institutions so far.", "Coverage grows as extraction improves."),
        ("states", "One Country, Different Laws", "Side-by-side comparison of state laws on the same issue, with a map of Nigeria. Planned topics: " + ", ".join(load_json(DATA / "states.json", {"topics": []})["topics"]) + ".", 'Coming soon. All 37 jurisdictions are listed on the <a href="coverage.html">coverage page</a> as not yet verified until their laws are acquired.')], "Intelligence"))
    (SITE / "cases.html").write_text(feature("Cases &amp; Enforcement", "Law in Practice", "How laws are used: judgments, charges, arrests and outcomes, each count traceable to its records.", [
        ("cases", "Judgments", "Supreme Court and Court of Appeal decisions linked to the provisions they interpret or apply.", "No judgments linked yet."),
        ("enforcement", "Enforcement records", "Reported arrests, charges and regulatory actions, deduplicated and shown as observed minimum counts.", "No enforcement records linked yet.")], "Cases & Enforcement"))
    (SITE / "reform.html").write_text(feature("Bills &amp; Reform", "Bills &amp; Reform", "Bills before the National Assembly, reform priorities and a simulator for testing amendments.", [
        ("bills", "Bills tracker", "Bills with sponsor, stage and what they would change in existing law.", "No bills tracked yet."),
        ("simulator", '<a href="reform/simulator.html">Legislative Impact Simulator</a>', "Edit a provision, change a penalty or repeal a section, and see which references, definitions and powers are affected.", "First version live.")], "Bills & Reform"))
    examples = ["Can the police search my phone without a warrant?", "How long can I be detained before I am charged?", "What does a fintech need to register with the CBN?",
                "Can my employer sack me for being pregnant?", "Wetin law talk about landlord wey lock my shop?", "What are the penalties for cyberstalking?"]
    (SITE / "ask.html").write_text(page("Ask the Law", f"""<div class="phead"><div><p class="kick">Ask the Law</p><h1>Ask a question about Nigerian law</h1>
<p class="lede">Answers come only from the laws we hold, with each point linked to the section it rests on. English, Pidgin, Hausa, Yorùbá or Igbo.</p></div></div>
<form id="askf" class="askbox"><textarea id="aq" name="q" maxlength="600" placeholder="Can the police search my phone without a warrant?" required></textarea>
<p class="actions"><button class="btn" type="submit">{ICON['search']}Ask</button></p><div class="chips">{''.join(f'<button type="button" class="chip" data-q="{e(x)}">{e(x)}</button>' for x in examples)}</div></form>
<div id="ans" class="askbox"></div>
{ASK_JS}""", 0, None, "Ask a question about Nigerian law and get an answer that cites the exact sections it relies on."))


    # ---------- Cases & Enforcement ----------
    (SITE / "cases").mkdir()
    for c in CASES.values():
        refs = "".join(f'<li><a href="../laws/{l}.html">{e(reg[l]["title"])}</a> ({n} mention{"s" if n != 1 else ""})</li>' for l, n in sorted(c["acts"].items(), key=lambda kv: -kv[1]) if l in reg)
        secs = "".join(f'<div class="item"><div class="sc">s. {e(k.split("|")[1])}</div><div><h3><a href="../laws/{k.split("|")[0]}.html">{e(reg[k.split("|")[0]]["title"])}</a></h3><div class="statute" style="font-size:14.5px">…{e(v[:240])}…</div></div></div>'
                       for k, v in c["sections"].items() if k.split("|")[0] in reg)
        body = f"""<div class="crumbs"><a href="../cases.html">Cases &amp; Enforcement</a> › Judgment</div><p class="kick">{e(c['court'])}{' · ' + e(c['date']) if c.get('date') else ''}</p>
<h1>{e(c['title'])}</h1><p><span class="cite">{e(c.get('citation') or '')}</span> · <a href="{e(c['url'])}" rel="noopener">Read the full judgment on NigeriaLII</a></p>
<h2>Laws referred to</h2><ul>{refs or '<li class="empty">None matched.</li>'}</ul><h2>Provisions cited</h2>{secs or '<p class="empty">No section-level references matched.</p>'}
<p class="meta">References are matched by text. Whether the court interpreted, applied or set aside a provision is not yet classified.</p>"""
        (SITE / "cases" / f"{c['id']}.html").write_text(page(c["title"][:80], body, 1, "Cases & Enforcement"))
        search.append({"t": c["title"][:150], "u": f"cases/{c['id']}.html", "k": "Judgment", "s": f"{c['court']} {c.get('citation','')} {c.get('date','')}"})
    if CASES:
        top = sorted(cases_by_law.items(), key=lambda kv: -len(kv[1]))[:25]
        mx = len(top[0][1]) if top else 1
        yrs = Counter((c.get("date") or "")[:4] for c in CASES.values() if c.get("date"))
        my = max(yrs.values()) if yrs else 1
        chal = [c for c in CASES.values() if c.get("possible_challenge")]
        cbody = f"""<p class="kick">Law in Practice</p><h1>How the law is used in court</h1>
<p class="lede">{len(CASES):,} published judgments from the Supreme Court and Court of Appeal, matched to the federal Acts and sections they cite. Counts are observed minimums: most proceedings are never published.</p>
<h2>Acts cited in the most judgments</h2><div class="bars">{''.join(f'<div><a href="laws/{l}.html">{e(reg[l]["title"][:40])}</a><span class="b" style="width:{100*len(cs)/mx:.0f}%"></span><span>{len(cs)}</span></div>' for l, cs in top)}</div>
<h2>Judgments by year</h2><div class="bars">{''.join(f'<div><span>{y}</span><span class="b" style="width:{100*n/my:.0f}%"></span><span>{n}</span></div>' for y, n in sorted(yrs.items()) if y >= "1960")}</div>
<h2>Judgments that may involve a constitutional challenge <span class="meta">({len(chal)})</span></h2><p class="meta">Flagged where the judgment uses words such as "unconstitutional" or "null and void" next to an Act. A flag is not a finding that the law was struck down.</p>{''.join(case_row(c, '') for c in sorted(chal, key=lambda c: c.get('date') or '', reverse=True)[:30])}
<h2>Enforcement records</h2><p class="empty">Arrests, charges and regulatory actions are not yet linked.</p>"""
        (SITE / "cases.html").write_text(page("Cases & Enforcement", cbody, 0, "Cases & Enforcement"))

    # ---------- Legislative Impact Simulator ----------
    (SITE / "sim").mkdir()
    (SITE / "reform").mkdir()
    ext_in = defaultdict(list)
    for fl, fp, tl, tp, typ, conf in G["edges"]:
        if typ == "ref_external":
            ext_in[tl].append([fl, fp])
    for lid, law in laws.items():
        inb = defaultdict(list)
        for (tl, tp), lst in inbound.items():
            if tl == lid:
                inb[tp] = sorted({fp for _, fp in lst})
        usesm = defaultdict(list)
        for (fl, fp), tps in uses.items():
            if fl == lid:
                for tp in tps:
                    usesm[tp].append(fp)
        data = {"id": lid, "title": law["title"], "secs": [[x["num"], secl(x["num"], lid), x["heading"][:120], x["text"]] for x in law["sections"]],
                "inbound": inb, "external_in": [[fl, reg[fl]["title"], fp] for fl, fp in ext_in.get(lid, []) if fl in reg],
                "defs": G["defs"].get(lid, {}), "uses": usesm,
                "powers": {p["section"]: [p["institution"], CAT_LABEL[p["category"]]] for p in P if p["law_id"] == lid},
                "findings": {f["section"]: [f["label"], f["id"]] for f in by_law.get(lid, []) if f["section"]},
                "amended": {k: len(v) for k, v in V.get(lid, {}).get("provisions", {}).items()},
                "impact": {k.split("|", 1)[1]: {kk: vv for kk, vv in v.items() if kk != "h"} for k, v in IMP.items() if k.startswith(lid + "|")}}
        (SITE / "sim" / f"{lid}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    simlaws = json.dumps([[lid, v["title"], v.get("year") or ""] for lid, v in sorted(reg.items(), key=lambda kv: kv[1]["title"]) if lid in laws], ensure_ascii=False).replace("</", "<\\/")
    simb = f"""<div class="crumbs"><a href="../reform.html">Bills &amp; Reform</a> › Legislative Impact Simulator</div><p class="kick">Legislative Impact Simulator</p>
<h1>Change a provision. See what follows.</h1><p class="lede">Repeal, renumber or rewrite any section and see the legal repercussions, good and bad, and what else breaks.</p>
<div class="grid2"><div><label class="kick" for="act">Act</label><input type="hidden" id="act"><div class="simsearch"><input id="actq" type="search" autocomplete="off" placeholder="Search for a law, e.g. Cybercrimes" style="width:100%;padding:11px 12px;font-size:15px"><div id="actres" class="simres"></div></div>
<label class="kick" for="sec" style="display:block;margin-top:14px">Section</label><input id="secq" type="search" autocomplete="off" placeholder="Filter by number or words" style="width:100%;padding:10px 12px;font-size:14.5px;margin-bottom:6px"><select id="sec" style="width:100%;padding:10px;font-size:15px"></select>
<label class="kick" style="display:block;margin-top:14px">Change</label><div style="font-size:15px"><label><input type="radio" name="op" value="edit" checked> Rewrite</label> &nbsp; <label><input type="radio" name="op" value="repeal"> Repeal</label> &nbsp; <label><input type="radio" name="op" value="renumber"> Renumber</label></div>
<textarea id="txt" rows="12" style="width:100%;margin-top:10px;font:15.5px/1.65 var(--serif);padding:14px 16px"></textarea>
<p class="actions"><button id="run" class="btn">{ICON['play']}Run analysis</button> <button id="exp" class="btn ghost">{ICON['file']}Download report</button></p></div>
<div id="out"><p class="empty">Results appear here.</p></div></div>
<p class="meta" style="margin-top:30px">Legal repercussions are an AI reading, not a prediction of how courts will respond. Links from laws we do not yet hold (the Constitution, state laws, regulations) are not counted.</p>
<script>
(function(){{const A=document.getElementById('act'),S=document.getElementById('sec'),T=document.getElementById('txt'),O=document.getElementById('out');let D=null,report='';
const P=[["Offence turns on an undefined, subjective word",/\\b(annoyance|annoy|insult|indecent|immoral|obscene|public morality|disaffection|ill[- ]will|hatred or contempt|prejudicial to|likely to cause a breach of the peace|false news|disrepute|ridicule)\\b/i],
["Power without a warrant",/without (a )?warrant/i],["Ouster of the courts",/shall not be (called in question|questioned|inquired into) in any court/i],["Reversed burden of proof",/unless the contrary is proved|burden of proving[^.]{{0,80}}(on|upon) the (accused|person charged)/i],
["Open-ended discretion",/absolute discretion|as (he|it) (may )?(thinks?|deems?) fit/i],["Immunity from suit",/no (suit|action|proceedings?)[^.]{{0,40}}shall (lie|be (instituted|commenced|brought))/i],["Military or colonial-era reference",/Military Govern|Supreme Military Council|Governor-General|Her Majesty|Region\\b/i],["Sum in pounds or shillings",/£|shillings?|pence/i]];
function scan(t){{return P.filter(([n,r])=>r.test(t)).map(x=>x[0])}}
const esc=s=>s.replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]);
const LAWS={simlaws},AQ=document.getElementById('actq'),AR=document.getElementById('actres'),SQ=document.getElementById('secq');
const fill=()=>{{const w=SQ.value.toLowerCase().split(/\\s+/).filter(Boolean);const keep=D.secs.map((x,i)=>[x,i]).filter(([x])=>w.every(t=>(x[1]+' '+x[2]+' '+x[3].slice(0,400)).toLowerCase().includes(t)));S.innerHTML=keep.map(([x,i])=>`<option value="${{i}}">${{x[1]}} ${{esc(x[2].slice(0,70))}}</option>`).join('')||'<option value="">No section matches</option>';if(keep.length)S.onchange();}};
SQ.oninput=()=>{{if(D)fill()}};
AQ.oninput=()=>{{const w=AQ.value.toLowerCase().split(/\\s+/).filter(Boolean);if(!w.length){{AR.innerHTML='';return}}const m=LAWS.filter(l=>w.every(t=>(l[1]+' '+l[2]).toLowerCase().includes(t))).slice(0,12);AR.innerHTML=m.map(l=>`<button type="button" data-lid="${{l[0]}}">${{esc(l[1])}}</button>`).join('')||'<p class="empty">No law matches.</p>';AR.querySelectorAll('button').forEach(b=>b.onclick=()=>{{A.value=b.dataset.lid;AQ.value=b.textContent;AR.innerHTML='';A.onchange()}})}};
A.onchange=async()=>{{if(!A.value)return;D=await (await fetch('../sim/'+A.value+'.json')).json();SQ.value='';fill();}};
S.onchange=()=>{{T.value=D.secs[+S.value][3]}};
document.getElementById('run').onclick=()=>{{if(!D)return;const s=D.secs[+S.value],num=s[0],op=document.querySelector('input[name=op]:checked').value;const L=[];
const inb=D.inbound[num]||[],uses=Object.entries(D.defs).filter(([t,n])=>n===num),pw=D.powers[num],fd=D.findings[num],am=D.amended[num.replace(/^Sch\\./,'')];
const direct=[],indirect=[],conf=[],interp=[];
if(op!=='edit'&&inb.length)direct.push(`${{inb.length}} cross-reference${{inb.length>1?'s':''}} in this Act would point to a ${{op==='repeal'?'repealed':'renumbered'}} section: ${{inb.map(n=>D.secs.find(x=>x[0]===n)?.[1]||n).join(', ')}}. Consequential amendments needed.`);
if(op==='edit'&&inb.length)indirect.push(`${{inb.length}} section${{inb.length>1?'s':''}} in this Act refer to this one and read differently if its wording changes: ${{inb.map(n=>D.secs.find(x=>x[0]===n)?.[1]||n).join(', ')}}.`);
if(uses.length){{const users=[...new Set(uses.flatMap(([t])=>(D.uses[num]||[])))];direct.push(`Defines ${{uses.map(u=>'“'+u[0]+'”').join(', ')}}. ${{op==='repeal'?'Repeal leaves these terms undefined in':'Changing the definition changes the meaning of'}} ${{users.length}} other section${{users.length!==1?'s':''}}${{users.length?': '+users.map(n=>D.secs.find(x=>x[0]===n)?.[1]||n).join(', '):''}}.`)}}
const ex=D.external_in.length;if(ex)indirect.push(`${{ex}} reference${{ex>1?'s':''}} from other Acts point to this Act (${{[...new Set(D.external_in.map(x=>x[1]))].slice(0,6).join('; ')}}). Check whether they rely on this section.`);
if(pw)direct.push(`This section grants a power to ${{pw[0]}} (${{pw[1]}}). ${{op==='repeal'?'Repeal removes it.':'Changes alter its scope.'}}`);
if(am)indirect.push(`This section has already been amended ${{am}} time${{am>1?'s':''}} by later Acts; draft against the amended wording.`);
if(op==='edit'){{const before=scan(s[3]),after=scan(T.value);const added=after.filter(x=>!before.includes(x)),removed=before.filter(x=>!after.includes(x));
if(added.length)conf.push('New wording introduces: '+added.join('; ')+'.');if(removed.length)direct.push('New wording removes: '+removed.join('; ')+'.');
const ns=[...T.value.matchAll(/sections?\\s+(\\d{{1,4}}[A-Z]?)/gi)].map(m=>m[1]).filter(n=>!D.secs.some(x=>x[0]===n||x[0]==='Sch.'+n));if(ns.length)conf.push('New wording refers to section(s) that do not exist in this Act: '+[...new Set(ns)].join(', ')+'.');
if(/\\bshall\\b/.test(T.value)&&!/\\bshall\\b/.test(s[3]))interp.push('New wording adds a duty (“shall”); check who must perform it and whether they have the power to.');
if(/commits an offence|guilty of an offence|liable on conviction/i.test(T.value)&&!/commits an offence|guilty of an offence|liable on conviction/i.test(s[3]))conf.push('New wording creates criminal liability.')}}
if(op==='repeal')interp.push('No transitional provision is included. Consider savings for pending proceedings, licences and appointments made under this section.');
if(fd)interp.push(`An existing finding concerns this section: ${{fd[0]}}.`);
const blk=(h,a,ic)=>`<div class="simblk"><h3 class="rule">${{h}}</h3>`+(a.length?a.map(x=>`<p>${{esc(x)}}</p>`).join(''):'<p class="empty">None found.</p>')+'</div>';
const im=D.impact[num];let rep='';const R=im?(op==='repeal'?im.repeal:op==='edit'?im.amend:null):null;
if(R){{rep=`<div class="repercussions"><div class="rh"><h3>Legal repercussions</h3><span class="meta">${{op==='repeal'?'If this section is repealed':'If this section is amended'+(R.what?': '+esc(R.what):'')}}</span></div>
<div class="g g2"><div class="pos"><h4>Likely benefits</h4>${{(R.positive||[]).map(x=>`<p>${{esc(x)}}</p>`).join('')||'<p class="empty">None identified.</p>'}}</div><div class="neg"><h4>Risks and costs</h4>${{(R.negative||[]).map(x=>`<p>${{esc(x)}}</p>`).join('')||'<p class="empty">None identified.</p>'}}</div></div>
${{im.affected&&im.affected.length?`<p class="meta"><b>Who is affected:</b> ${{im.affected.map(esc).join('; ')}}</p>`:''}}${{im.transition?`<p class="meta"><b>Transition:</b> ${{esc(im.transition)}}</p>`:''}}${{im.constitutional?`<p class="meta"><b>Constitution:</b> ${{esc(im.constitutional)}}</p>`:''}}
<p class="meta">AI reading. Not legal advice.</p></div>`}}
else rep='<div class="repercussions" id="live"><div class="rh"><h3>Legal repercussions</h3></div><p class="meta">Analysing the change…</p></div>';
O.innerHTML=rep+'<div class="g g2">'+blk('Direct consequences',direct)+blk('Indirect dependencies',indirect)+blk('Potential conflicts',conf)+blk('Matters needing interpretation',interp)+'</div>';O.classList.remove('fadein');void O.offsetWidth;O.classList.add('fadein');
report=`# Impact assessment\\n\\n${{D.title}}, ${{s[1]}}: ${{op}}\\n\\n${{R?'## Legal repercussions\\n### Benefits\\n'+(R.positive||[]).map(x=>'- '+x).join('\\n')+'\\n### Risks\\n'+(R.negative||[]).map(x=>'- '+x).join('\\n')+'\\n\\n':''}}## Direct consequences\\n${{direct.map(x=>'- '+x).join('\\n')||'- None found'}}\\n\\n## Indirect dependencies\\n${{indirect.map(x=>'- '+x).join('\\n')||'- None found'}}\\n\\n## Potential conflicts\\n${{conf.map(x=>'- '+x).join('\\n')||'- None found'}}\\n\\n## Matters needing interpretation\\n${{interp.map(x=>'- '+x).join('\\n')||'- None'}}\\n\\n## Proposed wording\\n${{op==='edit'?T.value:'('+op+')'}}\\n\\nGenerated by Nigeria Law Check. Not legal advice.\\n`;
if(!R){{const ctx=[...direct,...indirect,...conf,...interp].join('\\n');fetch('/api/simulate',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify({{law:D.title,section:s[1],op,original:s[3],proposed:T.value,context:ctx}})}}).then(r=>r.json()).then(j=>{{const el=document.getElementById('live');if(!el)return;if(j.error){{el.innerHTML='<div class="rh"><h3>Legal repercussions</h3></div><p class="empty">'+esc(j.error)+'</p>';return}}
const li=a=>(a||[]).map(x=>`<p>${{esc(x)}}</p>`).join('')||'<p class="empty">None identified.</p>';
el.innerHTML=`<div class="rh"><h3>Legal repercussions</h3><span class="meta">${{esc(j.summary||'')}}</span></div><div class="g g2"><div class="pos"><h4>Likely benefits</h4>${{li(j.positive)}}</div><div class="neg"><h4>Risks and costs</h4>${{li(j.negative)}}</div></div>`+
(j.affected&&j.affected.length?`<p class="meta"><b>Who is affected:</b> ${{j.affected.map(esc).join('; ')}}</p>`:'')+(j.breaks&&j.breaks.length?`<p class="meta"><b>Needs consequential changes:</b> ${{j.breaks.map(esc).join('; ')}}</p>`:'')+(j.transition&&j.transition.length?`<p class="meta"><b>Transition:</b> ${{j.transition.map(esc).join('; ')}}</p>`:'')+(j.constitutional?`<p class="meta"><b>Constitution:</b> ${{esc(j.constitutional)}}</p>`:'')+'<p class="meta">AI reading. Not legal advice.</p>';
report+='\\n\\n## Legal repercussions\\n'+(j.summary||'')+'\\n### Benefits\\n'+(j.positive||[]).map(x=>'- '+x).join('\\n')+'\\n### Risks\\n'+(j.negative||[]).map(x=>'- '+x).join('\\n')}}).catch(()=>{{const el=document.getElementById('live');if(el)el.innerHTML='<p class="empty">Could not reach the analysis service.</p>'}})}}}};
document.getElementById('exp').onclick=()=>{{if(!report)return;const b=new Blob([report],{{type:'text/markdown'}});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='impact-assessment.md';a.click()}};
const q=new URLSearchParams(location.search);if(q.get('act')){{A.value=q.get('act');const L0=LAWS.find(l=>l[0]===q.get('act'));if(L0)AQ.value=L0[1];A.onchange().then(()=>{{const i=D.secs.findIndex(x=>x[0]===q.get('sec'));if(i>=0){{S.value=String(i);S.onchange()}}}})}}}})();
</script>"""
    (SITE / "reform" / "simulator.html").write_text(page("Legislative Impact Simulator", simb, 1, "Bills & Reform"))
    # ---------- compliance burden ----------
    (SITE / "compliance").mkdir()
    ALLO = [dict(o, law_id=l) for l, items in OBL.items() for o in items]
    by_bearer = defaultdict(list)
    for o in ALLO:
        by_bearer[o["duty_bearer"]].append(o)
    law_burden = sorted(((l, burden(items), len(items)) for l, items in OBL.items() if items), key=lambda x: -x[1])

    def comp_row(o, r):
        l = o["law_id"]
        fine = o.get("max_fine_naira")
        dl = f'<div class="meta">Deadline: {e(o["deadline"])}</div>' if o.get("deadline") else ""
        src = f'{e(reg[l]["regulator"])} {e(reg[l].get("instrument", "").lower())} · ' if reg[l].get("regulator") else "Act · "
        return (f'<tr data-t="{o.get("type", "")}" data-f="{o.get("frequency", "")}"><td><a href="{r}laws/{l}.html">{e(reg[l]["title"])}</a><div class="meta">{src}<a href="{r}laws/{l}/{slug_sec(o["section"])}.html">{"para. " if reg[l].get("regulator") else "s. "}{e(o["section"])}</a></div></td>'
                f'<td>{e(o.get("what") or "")}{dl}</td><td>{e(COMP_TYPE.get(o.get("type"), ""))}</td>'
                f'<td>{e((o.get("frequency") or "").replace("_", " "))}</td><td>{e(o.get("penalty") or "–")}</td><td class="n">{("₦" + format(int(fine), ",")) if fine else "–"}</td><td>{e(o.get("regulator") or "")}</td></tr>')

    for b, items in by_bearer.items():
        tc = Counter(o.get("type") for o in items)
        fc = Counter(o.get("frequency") for o in items)
        rc = Counter((o.get("regulator") or "Not stated").strip() for o in items).most_common(10)
        nl = len({o["law_id"] for o in items})
        yearly = sum(FREQ.get(o.get("frequency"), 0) for o in items)
        mxt = max(tc.values())
        body = f"""<div class="crumbs"><a href="index.html">Compliance burden</a> › {e(COMP_LABEL.get(b, b))}</div><div class="phead"><div><p class="kick">Compliance burden</p><h1>{e(COMP_LABEL.get(b, b))}</h1>
<p class="lede">What federal law requires of {e(COMP_LABEL.get(b, b).lower())}: every licence, return, record, payment and prohibition we found, with how often it recurs, the penalty and who enforces it.</p></div>
<div class="chips"><button class="chip" id="csv">{ICON['file']} Download CSV</button></div></div>
<div class="kpis k4"><div class="kpi"><div class="l"><i></i>Obligations</div><div class="v">{len(items):,}</div></div><div class="kpi"><div class="l"><i></i>Laws</div><div class="v">{nl}</div></div>
<div class="kpi"><div class="l"><i></i>Recurring filings a year</div><div class="v">{yearly:,}</div><div class="d">annual, quarterly and monthly duties</div></div><div class="kpi"><div class="l"><i></i>Burden score</div><div class="v">{burden(items):,.0f}</div></div></div>
<div class="g g3" style="margin-top:12px"><div class="panel"><h2>By type</h2><div class="bars">{''.join(f'<a class="brow" href="#" data-ft="{t}"><span>{e(COMP_TYPE.get(t, t or "Other"))}</span><span class="b" style="--w:{100 * n / mxt:.0f}%"></span><span>{n}</span></a>' for t, n in tc.most_common())}</div></div>
<div class="panel"><h2>How often</h2><div class="sub">Recurring duties in a year</div><div class="cal">{''.join(f'<a href="#" data-ff="{k}" class="calc"><b>{fc.get(k, 0)}</b><span>{lab}</span></a>' for k, lab in (("monthly", "Monthly"), ("quarterly", "Quarterly"), ("semi_annual", "Twice a year"), ("annual", "Annual"), ("per_event", "When it happens"), ("one_off", "Once"), ("ongoing", "Ongoing")))}</div></div>
<div class="panel"><h2>Who enforces</h2><div class="sub">Regulators named</div><div class="bars">{''.join(f'<div><span>{e(rg[:40])}</span><span class="b" style="--w:{100 * n / rc[0][1]:.0f}%"></span><span>{n}</span></div>' for rg, n in rc)}</div></div></div>
<h2>Every obligation <span class="meta" id="cnt"></span></h2><div class="panel" style="padding:0"><div class="tfilter">{ICON['search']}<input id="cq" type="search" placeholder="Filter by law, duty or regulator"></div>
<table class="sortable" id="ct"><thead><tr><th>Law</th><th>What must be done</th><th>Type</th><th>How often</th><th>Penalty</th><th class="n">Max fine</th><th>Regulator</th></tr></thead><tbody>{''.join(comp_row(o, "../") for o in sorted(items, key=lambda o: (-FREQ.get(o.get("frequency"), 0), reg[o["law_id"]]["title"])))}</tbody></table></div>
<p class="meta">State laws add further duties not shown here.</p>
<script>(function(){{const rows=[...document.querySelectorAll('#ct tbody tr')],q=document.getElementById('cq'),c=document.getElementById('cnt');let ft='',ff='';
function f(){{const t=q.value.toLowerCase();let n=0;rows.forEach(r=>{{const ok=(!ft||r.dataset.t===ft)&&(!ff||r.dataset.f===ff)&&r.innerText.toLowerCase().includes(t);r.style.display=ok?'':'none';n+=ok}});c.textContent='('+n+')'}}
q.oninput=f;document.querySelectorAll('[data-ft]').forEach(a=>a.onclick=ev=>{{ev.preventDefault();ft=ft===a.dataset.ft?'':a.dataset.ft;document.querySelectorAll('[data-ft]').forEach(x=>x.classList.toggle('on',x.dataset.ft===ft));f()}});
document.querySelectorAll('[data-ff]').forEach(a=>a.onclick=ev=>{{ev.preventDefault();ff=ff===a.dataset.ff?'':a.dataset.ff;document.querySelectorAll('[data-ff]').forEach(x=>x.classList.toggle('on',x.dataset.ff===ff));f()}});
document.getElementById('csv').onclick=()=>{{const out=[[...document.querySelectorAll('#ct th')].map(x=>x.innerText)].concat(rows.filter(r=>r.style.display!=='none').map(r=>[...r.cells].map(x=>x.innerText.replace(/\n/g,' '))));const b=new Blob([out.map(r=>r.map(x=>'"'+x.replace(/"/g,'""')+'"').join(',')).join('\n')],{{type:'text/csv'}});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='{b}-obligations.csv';a.click()}};f()}})();</script>"""
        (SITE / "compliance" / f"{b}.html").write_text(page(f"Compliance: {COMP_LABEL.get(b, b)}", body, 1, "Compliance",
            f"What Nigerian law requires of {COMP_LABEL.get(b, b).lower()}: {len(items):,} obligations across {nl} laws, with penalties, deadlines and regulators."))
        OGT[f"og/compliance/{b}.jpg"] = (f"What the law requires of {COMP_LABEL.get(b, b).lower()}", "Compliance burden", f"{len(items):,} obligations · {nl} laws · {yearly:,} recurring filings a year")
    cards = "".join(f"""<a class="card icard" href="{b}.html"><div class="ihead"><span class="ic">{ICON['layers']}</span><span class="meta">{len({o['law_id'] for o in v})} laws</span></div><h3>{e(COMP_LABEL.get(b, b))}</h3>
<div class="inum"><b>{len(v):,}</b> obligations<span>{sum(FREQ.get(o.get('frequency'), 0) for o in v):,} filings a year</span></div><div class="meter"><i style="--w:{100 * burden(v) / max(burden(x) for x in by_bearer.values()):.0f}%"></i></div></a>"""
                    for b, v in sorted(by_bearer.items(), key=lambda kv: -burden(kv[1])) if b != "any_person")
    tcount = Counter(o.get("type") for o in ALLO)
    comp = f"""<div class="phead"><div><p class="kick">Compliance burden</p><h1>What the law asks of you</h1>
<p class="lede">Every obligation federal law places on businesses, employers, professionals and organisations: licences, returns, records, payments, disclosures and prohibitions, how often they recur and what failing them costs.</p></div></div>
<div class="kpis k4"><div class="kpi"><div class="l"><i></i>Obligations mapped</div><div class="v">{len(ALLO):,}</div></div><div class="kpi"><div class="l"><i></i>Laws that impose them</div><div class="v">{len(law_burden):,}</div></div>
<div class="kpi"><div class="l"><i></i>Recurring filings a year</div><div class="v">{sum(FREQ.get(o.get('frequency'), 0) for o in ALLO):,}</div></div><div class="kpi"><div class="l"><i></i>Regulators</div><div class="v">{len({(o.get('regulator') or '').strip().lower() for o in ALLO if o.get('regulator')}):,}</div></div></div>
<h2>Who it applies to</h2><div class="grid3">{cards or '<p class="empty">None yet.</p>'}</div>
<div class="g g2" style="margin-top:14px"><div class="panel" style="padding:0"><div style="padding:18px 18px 4px"><h2>Heaviest laws</h2></div>
<table><tr><th>Law</th><th class="n">Obligations</th><th class="n">Burden</th></tr>{''.join(f'<tr class="rowlink" onclick="location.href=this.querySelector(\'a\').href"><td><a href="../laws/{l}.html#requires">{e(reg[l]["title"])}</a></td><td class="n">{n}</td><td class="n">{sc:g}</td></tr>' for l, sc, n in law_burden[:15])}</table></div>
<div class="panel"><h2>Kinds of obligation</h2><div class="sub">Across all laws</div><div class="bars">{''.join(f'<div><span>{e(COMP_TYPE.get(t, t or "Other"))}</span><span class="b" style="--w:{100 * n / max(tcount.values()):.0f}%"></span><span>{n:,}</span></div>' for t, n in tcount.most_common()) if tcount else ''}</div></div></div>
{f'<p style="margin-top:14px"><a href="any_person.html">Duties and prohibitions that apply to everyone ({len(by_bearer["any_person"]):,}) →</a></p>' if by_bearer.get("any_person") else ''}"""
    (SITE / "compliance" / "index.html").write_text(page("Compliance burden", comp, 1, "Compliance"))

    # ---------- regulators' rules ----------
    (SITE / "regulators").mkdir()
    RNAME = {"CBN": "Central Bank of Nigeria", "SEC": "Securities and Exchange Commission", "NDPC": "Nigeria Data Protection Commission",
             "NCC": "Nigerian Communications Commission", "PenCom": "National Pension Commission", "NAICOM": "National Insurance Commission",
             "NRS": "Nigeria Revenue Service", "FCCPC": "Federal Competition and Consumer Protection Commission", "NITDA": "National Information Technology Development Agency"}
    by_reg = defaultdict(list)
    for lid, v in reg.items():
        if v.get("regulator"):
            by_reg[v["regulator"]].append(lid)
    def reg_rows(ids, r):
        return "".join(f'<tr data-t="{e(reg[i]["title"].lower())}" data-k="{e(reg[i].get("instrument", ""))}"><td><a href="{r}laws/{i}.html">{e(reg[i]["title"])}</a></td><td>{e(reg[i].get("instrument", ""))}</td><td class="n">{reg[i].get("year") or "–"}</td><td class="n">{len(OBL.get(i, [])) or "–"}</td><td class="n">{len(by_law.get(i, [])) or "–"}</td></tr>'
                       for i in sorted(ids, key=lambda i: -(reg[i].get("year") or 0)))
    for code, ids in by_reg.items():
        kc = Counter(reg[i].get("instrument", "") for i in ids)
        body = f"""<div class="crumbs"><a href="index.html">Regulators' rules</a> › {e(code)}</div><div class="phead"><div><p class="kick">Regulators' rules</p><h1>{e(RNAME.get(code, code))}</h1>
<p class="lede">Circulars, regulations, guidelines and notices issued by the {e(RNAME.get(code, code))}, read for what they require and whether they stay within the powers of their Act.</p></div></div>
<div class="kpis k4"><div class="kpi"><div class="l"><i></i>Instruments</div><div class="v">{len(ids):,}</div></div><div class="kpi"><div class="l"><i></i>Obligations</div><div class="v">{sum(len(OBL.get(i, [])) for i in ids):,}</div></div>
<div class="kpi"><div class="l"><i></i>Issues found</div><div class="v">{sum(len(by_law.get(i, [])) for i in ids):,}</div></div><div class="kpi"><div class="l"><i></i>Beyond the Act</div><div class="v">{sum(1 for i in ids for f in by_law.get(i, []) if f["category"] == "ultra_vires"):,}</div></div></div>
<nav class="tabs seg" style="margin-top:16px"><a href="#" class="on" data-k="">All</a>{''.join(f'<a href="#" data-k="{e(k)}">{e(k)} · {n}</a>' for k, n in kc.most_common())}</nav>
<div class="panel" style="padding:0"><div class="tfilter">{ICON['search']}<input id="rq" type="search" placeholder="Filter by title"></div><table class="sortable" id="rt"><thead><tr><th>Instrument</th><th>Type</th><th class="n">Year</th><th class="n">Obligations</th><th class="n">Issues</th></tr></thead><tbody>{reg_rows(ids, "../")}</tbody></table></div>
<script>(function(){{let k='';const q=document.getElementById('rq'),rows=[...document.querySelectorAll('#rt tbody tr')];function f(){{const t=q.value.toLowerCase();rows.forEach(r=>r.style.display=(!k||r.dataset.k===k)&&r.dataset.t.includes(t)?'':'none')}}
q.oninput=f;document.querySelectorAll('[data-k]').forEach(a=>{{if(a.tagName!=='A')return;a.onclick=ev=>{{ev.preventDefault();k=a.dataset.k;document.querySelectorAll('a[data-k]').forEach(x=>x.classList.toggle('on',x===a));f()}}}})}})();</script>"""
        (SITE / "regulators" / f"{code}.html").write_text(page(RNAME.get(code, code), body, 1, "Regulators", f"Circulars, regulations and guidelines of the {RNAME.get(code, code)}: {len(ids):,} instruments, what they require and whether they stay within their Act."))
        OGT[f"og/regulators/{code}.jpg"] = (RNAME.get(code, code), "Regulators' rules", f"{len(ids):,} instruments · {sum(len(OBL.get(i, [])) for i in ids):,} obligations")
    rcards = "".join(f'<a class="card icard" href="{c}.html"><div class="ihead"><span class="ic">{ICON["court"]}</span><span class="meta">{e(c)}</span></div><h3>{e(RNAME.get(c, c))}</h3><div class="inum"><b>{len(ids):,}</b> instruments<span>{sum(len(OBL.get(i, [])) for i in ids):,} obligations</span></div></a>'
                     for c, ids in sorted(by_reg.items(), key=lambda kv: -len(kv[1])))
    (SITE / "regulators" / "index.html").write_text(page("Regulators' rules", f"""<div class="phead"><div><p class="kick">Regulators' rules</p><h1>Circulars, regulations and guidelines</h1>
<p class="lede">Most day-to-day duties come from regulators, not Acts: what each circular, regulation and guideline requires, and whether it stays within its Act.</p></div></div>
<div class="grid3">{rcards or '<p class="empty">None yet.</p>'}</div>
<h2>Latest</h2><div class="panel" style="padding:0"><table class="sortable"><thead><tr><th>Instrument</th><th>Type</th><th class="n">Year</th><th class="n">Obligations</th><th class="n">Issues</th></tr></thead><tbody>{reg_rows(sorted((i for ids in by_reg.values() for i in ids), key=lambda i: -(reg[i].get("year") or 0))[:60], "../")}</tbody></table></div>""", 1, "Regulators"))

    # ---------- glossary ----------
    alldefs = defaultdict(list)
    for lid, law in laws.items():
        for t, d in law_definitions(law, G["defs"].get(lid, {})).items():
            alldefs[t].append((lid, d))
    gl_rows = "".join(f'<div class="gterm" id="g-{slug_sec(t)}" data-t="{e(t.lower())}"><h3>{e(t)}</h3><p>{ml(v)}</p></div>' for t, v in sorted(GLOSS.items(), key=lambda kv: kv[0].lower()))
    def def_row(t, v):
        uses = "".join(f'<div><a href="laws/{l}.html">{e(reg[l]["title"])}</a>: {e(d[:220])}</div>' for l, d in v[:3])
        more = f'<div class="meta">and {len(v) - 3} more laws</div>' if len(v) > 3 else ""
        return f'<tr data-t="{e(t)}"><td><b>{e(t)}</b></td><td>{uses}{more}</td></tr>'
    def_rows = "".join(def_row(t, v) for t, v in sorted(alldefs.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:2500])
    (SITE / "glossary.html").write_text(page("Glossary", f"""<div class="phead"><div><p class="kick">Glossary</p><h1>What the words mean</h1>
<p class="lede">Legal terms explained plainly, and every term the Acts define for themselves.</p></div></div>
<div class="panel" style="padding:0;margin-bottom:14px"><div class="tfilter">{ICON['search']}<input id="gq" type="search" placeholder="Find a term"></div></div>
<h2>Legal terms</h2><div class="glist">{gl_rows or '<p class="empty">None yet.</p>'}</div>
<h2>Terms defined in the Acts <span class="meta">({len(alldefs):,})</span></h2><div class="panel" style="padding:0"><table id="dt"><thead><tr><th>Term</th><th>How the law defines it</th></tr></thead><tbody>{def_rows}</tbody></table></div>
<script>document.getElementById('gq').oninput=function(){{const q=this.value.toLowerCase();document.querySelectorAll('.gterm,#dt tr[data-t]').forEach(x=>x.style.display=x.dataset.t.includes(q)?'':'none')}}</script>""", 0, "Glossary"))

    # ---------- Law in the news ----------
    kinds = Counter(k for a in NEWS for k in a.get("kinds", []))
    ALERTS = [a for a in NEWS if a["law_id"] in reg and (a.get("review") or {}).get("assessment") and (a["review"].get("relevant", True))]
    acount = Counter(a["review"]["assessment"] for a in ALERTS)
    alerts_html = "".join(f'<div class="alertrow" data-a="{a["review"]["assessment"]}" data-u="{a["review"].get("use", "")}">{alert_card(a, "", reg)}</div>' for a in ALERTS[:400])
    filt = "".join(f'<a href="#" data-f="{k}">{ASSESS[k][0]} · {acount.get(k, 0)}</a>' for k in ("problematic", "questionable", "appropriate", "unclear") if acount.get(k))
    nb = f"""<div class="phead"><div><p class="kick">News &amp; alerts</p><h1>When the law is used</h1>
<p class="lede">Reports of arrests, charges, rulings and regulators' actions that rely on a law, with an assessment of whether the law was appropriately applied, the known flaws in play and what someone affected should know.</p></div>
<div class="chips"><a class="chip" href="alerts.xml">{ICON['news']} Subscribe (RSS)</a></div></div>
<div class="kpis k4"><div class="kpi"><div class="l"><i></i>Reports linked to laws</div><div class="v">{len(NEWS):,}</div></div><div class="kpi"><div class="l"><i></i>Assessed</div><div class="v">{len(ALERTS):,}</div></div>
<div class="kpi"><div class="l"><i style="background:var(--red)"></i>Problematic use</div><div class="v">{acount.get('problematic', 0):,}</div></div><div class="kpi"><div class="l"><i style="background:var(--amb)"></i>Questionable use</div><div class="v">{acount.get('questionable', 0):,}</div></div></div>
<h2>Alerts</h2>{f'<nav class="tabs seg"><a href="#" class="on" data-f="">All · {len(ALERTS)}</a>{filt}</nav>' if ALERTS else ''}
<div id="alerts">{alerts_html or '<p class="empty">No alerts yet.</p>'}</div>
<h2>All reporting</h2><p class="meta">{len(NEWS):,} reports · {' · '.join(f'{k}: {n}' for k, n in kinds.most_common() if k != 'general')}</p>{news_list([a for a in NEWS if not (a.get("review") or {}).get("assessment")], '', 150, True, reg)}
<script>document.querySelectorAll('[data-f]').forEach(t=>t.onclick=ev=>{{ev.preventDefault();document.querySelectorAll('[data-f]').forEach(x=>x.classList.toggle('on',x===t));document.querySelectorAll('.alertrow').forEach(r=>r.style.display=!t.dataset.f||r.dataset.a===t.dataset.f?'':'none')}})</script>"""
    from email.utils import format_datetime
    from datetime import datetime, timezone
    def rfc(d):
        try:
            return format_datetime(datetime.fromisoformat(d).replace(tzinfo=timezone.utc))
        except Exception:
            return ""
    items = "".join(f"""<item><title>{e(ASSESS.get(a['review']['assessment'], ('',))[0] + ': ' + a['headline'])}</title><link>{e(a['url'])}</link><guid isPermaLink="false">{a['id']}</guid><pubDate>{rfc(a.get('date') or '')}</pubDate>
<description>{e(reg[a['law_id']]['title'] + '. ' + a['review'].get('what_happened', '') + ' ' + a['review'].get('why', ''))}</description></item>""" for a in ALERTS[:100])
    (SITE / "alerts.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}: news and alerts</title><link>{seo.BASE}/news.html</link><description>When Nigerian laws are used, and whether they were applied appropriately.</description>{items}</channel></rss>')
    (SITE / "news.html").write_text(page("News & alerts", nb, 0, None))

    # ---------- coverage ----------
    ST = load_json(DATA / "states.json", {"jurisdictions": [], "topics": []})
    INV = load_json(DATA / "inventory.json", {"items": {}})["items"]
    jur_count = Counter(v.get("jurisdiction", "Federal") for v in reg.values())
    for j in ST["jurisdictions"]:
        n = jur_count.get(j["name"], 0)
        j["laws_found"] = n
        if n:
            j["status"] = "Partly acquired"
    origins = Counter(v.get("origin", "seed") for v in reg.values())
    status_c = Counter(f["status"] for f in load_json(DATA / "findings.json", []))
    cov = f"""<p class="kick">Coverage</p><h1>What we hold, and what we do not</h1>
<p class="lede">What we hold, by jurisdiction and source.</p>
<table><tr><th>Layer</th><th>Status</th><th>Count</th></tr>
<tr><td>Federal Acts (LFN 2004 and annual volumes to 2017)</td><td>Parsed</td><td>{origins.get('seed', 0)}</td></tr>
<tr><td>Federal Acts since 2002 from official PDFs</td><td>{'Parsed' if origins.get('plac') else 'Not yet acquired'}</td><td>{origins.get('plac', 0)}</td></tr>
<tr><td>Provisions</td><td>Parsed, one page each</td><td>{nsec:,}</td></tr>
<tr><td>Constitution of 1999 (as altered)</td><td>{'Parsed' if any(v["title"].lower().startswith("constitution of the federal republic") for v in reg.values()) else 'Not yet acquired'}</td><td>–</td></tr>
<tr><td>Subsidiary legislation</td><td>Not yet acquired</td><td>–</td></tr>
<tr><td>State laws (36 states + FCT)</td><td>Not yet verified</td><td>{sum(1 for j in ST["jurisdictions"] if j["laws_found"])} of 37</td></tr>
<tr><td>Judgments (Supreme Court, Court of Appeal via NigeriaLII)</td><td>{'Linked to Acts by citation' if CASES else 'Not yet acquired'}</td><td>{len(CASES):,}</td></tr>
<tr><td>News reports (headline-matched)</td><td>{'Linked to Acts' if NEWS else 'Not yet acquired'}</td><td>{len(NEWS):,}</td></tr>
<tr><td>Issues machine-detected</td><td>Awaiting review</td><td>{status_c.get('candidate', 0):,}</td></tr>
<tr><td>Issues machine cross-checked</td><td>Two AI readings agree</td><td>{status_c.get('cross_checked', 0) + status_c.get('verified', 0):,}</td></tr>
<tr><td>Issues rejected as noise</td><td>Not published</td><td>{status_c.get('rejected', 0):,}</td></tr>
<tr><td>Human legal review</td><td>Not started</td><td>0</td></tr></table>
<h2>Master inventory</h2>{inventory_block(INV)}
<h2>State and FCT coverage</h2><table><tr><th>Jurisdiction</th><th>Status</th><th>Laws</th></tr>{"".join(f"<tr><td>{e(j['name'])}</td><td>{e(j['status'])}</td><td>{j['laws_found']}</td></tr>" for j in ST["jurisdictions"])}<tr><td>State laws, state not identified from title</td><td>Acquired</td><td>{jur_count.get("State (not identified)", 0)}</td></tr></table><p class="meta">A low count means few laws have been found online for that state so far, not that the state has few laws.</p>
<h2>Known gaps</h2><ul><li>Federal text comes mainly from a reproduction of the Laws of the Federation 2004; later amendments are not yet applied.</li>
<li>The revised Laws of the Federation 2025 has not been published.</li><li>Many state laws are not online.</li></ul>"""
    (SITE / "coverage.html").write_text(page("Coverage", cov, 0, "Coverage"))
    (SITE / "method.html").write_text(page("Methodology", """<p class="kick">Methodology</p><h1>How findings are made</h1>
<p><b>Collect.</b> Federal Acts from the Laws of the Federation of Nigeria 2004 and Acts passed since, from official PDFs where available. Each page links the text used.</p>
<p><b>Detect.</b> Rules check every provision for dead cross-references, military and colonial-era institutions, obsolete currency, fines eroded by inflation, deadlines already passed, offences built on undefined words, open-ended discretion, warrantless powers, reversed burdens of proof, immunity and ouster clauses.</p>
<p><b>Judge.</b> Not every notable provision is a defect. The death penalty, good-faith immunity for officials and arrest on reasonable suspicion are policy choices shared by many countries, so they are shown as characteristics, not issues. Whipping, hard labour, immunity without good faith, very short deadlines to sue public bodies and offences built on undefined words are treated as issues.</p>
<p><b>Read.</b> A first AI reading checks each detected issue against the full provision, rejects noise and writes up what remains.</p>
<p><b>Full reading.</b> Rules miss what only a careful reader sees, such as an offence drawn so widely it catches ordinary speech. The laws that most affect liberty, property and business are also read whole, section by section, by an AI reader briefed like a constitutional lawyer. Every issue it raises must quote the words it rests on; anything it cannot anchor in the text is discarded.</p>
<p><b>News.</b> Reporting is gathered from open news feeds and Nigerian publishers' own search feeds, under the names people use for each law. An article counts when the law is named anywhere in it; where the publisher's page can be read we check the text ourselves. We keep the headline, publisher, date and link, never the article.</p>
<p><b>Challenge.</b> A second, separate AI reading tries to disprove it. Only issues that survive are marked machine cross-checked. Serious rights issues get a stronger model and are marked for heightened review.</p>
<p><b>Human review.</b> No finding is marked human-reviewed until a qualified Nigerian lawyer has approved it. AI checks are never described as legal review.</p>
<p><b>Priority.</b> Provisional reform priority = 35% practical impact + 35% abuse potential + 15% vagueness + 15% obsolescence, raised by up to 2.5 points for public attention (out of 10). Public attention measures how often the law has been in the news in the last six years, with extra weight for reports of arrests, charges, misuse or court action, for reports naming the section, and for published judgments citing it. A defect in a law that is being used against people ranks above the same defect in a dormant law.</p>
<p class="meta">Not legal advice. The linked source is authoritative.</p>""", 0, None))
    core = [x for x in search if x["k"] != "Provision"]
    prov = [{"t": x["t"], "u": x["u"], "k": x["k"], "s": x["s"][:70]} for x in search if x["k"] == "Provision"]
    (SITE / "search.json").write_text(json.dumps(core, ensure_ascii=False, separators=(",", ":")))
    (SITE / "search-prov.json").write_text(json.dumps(prov, ensure_ascii=False, separators=(",", ":")))
    n_urls = seo.finish(SITE, OGT)
    top = [l for l, _ in sorted(by_law.items(), key=lambda kv: -max(x["scores"]["urgency"] for x in kv[1]))[:25]]
    seo.llms_txt(SITE, reg, len(reg), nsec, len(F), top, [(c, CATS[c][0]) for c in sorted(by_cat, key=lambda c: -len(by_cat[c]))])
    print(f"site: {len(reg)} laws, {nsec} provisions, {len(F)} findings ({len(checked)} cross-checked), {len(search)} search entries, {n_urls} pages in sitemaps, {len(OGT)} preview images")


if __name__ == "__main__":
    main()
