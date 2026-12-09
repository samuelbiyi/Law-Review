"""Design system v2: clean, quiet, search-first. See DESIGN_SYSTEM.md."""

MARK_PATH = "M37.55 3.83 L26.15 31.39 L15.48 12.00 L13.20 12.00 L11.20 12.00 L11.20 36.00 L15.20 36.00 L15.20 19.79 L24.12 36.00 L28.56 36.00 L41.25 5.37Z"
LOGO = """<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="10" fill="#007345"/><g transform="translate(-1.6 3.2) scale(.95)"><path d="%s" fill="#fff"/></g></svg>""" % MARK_PATH
ICON_APP = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="#007345"/><g transform="translate(-1.6 3.2) scale(.95)"><path d="%s" fill="#fff"/></g></svg>""" % MARK_PATH

ICON = {
    "globe": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle class="f" cx="12" cy="12" r="9" fill="currentColor" fill-opacity=".14" stroke="none"/><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.7 3.9 5.7 3.9 9s-1.3 6.3-3.9 9c-2.6-2.7-3.9-5.7-3.9-9s1.3-6.3 3.9-9z"/></svg>',
    "search": '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    "alert": '<svg viewBox="0 0 24 24"><path d="M12 3l9 16H3z"/><path d="M12 10v4M12 17v.5"/></svg>',
    "clock": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "shield": '<svg viewBox="0 0 24 24"><path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/></svg>',
    "scale": '<svg viewBox="0 0 24 24"><path d="M12 4v16M5 20h14M6 8h12M6 8l-3 6h6zM18 8l-3 6h6z"/></svg>',
    "map": '<svg viewBox="0 0 24 24"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/></svg>',
    "edit": '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>',
    "book": '<svg viewBox="0 0 24 24"><path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2z"/><path d="M4 21V5"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "news": '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h10M7 12h10M7 16h6"/></svg>',
}

CSS = """
@font-face{font-family:Inter;src:url(/fonts/inter.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Source Serif";src:url(/fonts/serif.woff2) format("woff2");font-weight:200 900;font-display:swap}
:root{--bg:#fff;--soft:#f6f7f8;--ink:#0b0c0e;--ink2:#3c4147;--mut:#6b7178;--line:#e7e9ec;--line2:#d7dade;--acc:#1b5e3b;--acc2:#e9f2ec;--amb:#b54708;--amb2:#fdf3e7;--red:#b42318;--red2:#fdeceb;
--sans:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;--serif:"Source Serif",Georgia,serif;--mono:ui-monospace,SFMono-Regular,Menlo,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#0c0d0f;--soft:#15171a;--ink:#f2f3f4;--ink2:#c6cacf;--mut:#8f969d;--line:#23262a;--line2:#30343a;--acc:#5ec08d;--acc2:#132219;--amb:#f0a64a;--amb2:#261b0e;--red:#f2796c;--red2:#2a1513}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans);font-feature-settings:"cv11","ss01";-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}main a:not(.card):not(.btn):not(.chip){color:var(--acc)}main a:not(.card):not(.btn):not(.chip):hover{text-decoration:underline;text-underline-offset:3px}
:focus-visible{outline:2px solid var(--acc);outline-offset:3px;border-radius:6px}
.skip{position:absolute;left:-9999px}.skip:focus{left:16px;top:12px;background:var(--bg);padding:8px 12px;z-index:9}
header.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:saturate(180%) blur(12px);border-bottom:1px solid var(--line)}
.bar{max-width:1180px;margin:auto;padding:0 24px;height:64px;display:flex;align-items:center;gap:32px}
.wm{display:flex;align-items:center;gap:10px;font:600 17px/1 var(--sans);letter-spacing:-.02em;white-space:nowrap}.mark{width:26px;height:26px;flex:none}
.nav{display:flex;gap:26px;font-size:14.5px;color:var(--ink2);flex:1}.nav a:hover,.nav a.on{color:var(--ink)}
.btn{display:inline-flex;align-items:center;gap:8px;font:500 14.5px var(--sans);background:var(--ink);color:var(--bg);padding:9px 16px;border-radius:999px;white-space:nowrap;border:0;cursor:pointer}.btn:hover{opacity:.88}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line2)}
main{max-width:1180px;margin:auto;padding:56px 24px 120px}
h1,h2,h3{font-family:var(--sans);color:var(--ink);letter-spacing:-.025em;font-weight:600;margin:0}
h1{font-size:clamp(34px,5.2vw,56px);line-height:1.05;letter-spacing:-.035em;margin:0 0 16px}
h2{font-size:clamp(22px,2.4vw,28px);line-height:1.2;margin:80px 0 20px}h3{font-size:17px;line-height:1.35;letter-spacing:-.01em;font-weight:550}
.kick{font-size:14px;color:var(--mut);margin:0 0 10px}
.lede{font-size:clamp(17px,1.6vw,20px);line-height:1.5;color:var(--ink2);max-width:680px;margin:0}
.meta,.small{font-size:13.5px;color:var(--mut)}
.hero{text-align:center;padding:72px 0 24px}.hero h1{font-size:clamp(40px,7vw,76px);letter-spacing:-.045em;line-height:1}.hero .lede{margin:0 auto}
.search{position:relative;display:flex;align-items:center;max-width:720px;margin:36px auto 0;background:var(--bg);border:1px solid var(--line2);border-radius:18px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 8px 28px rgba(0,0,0,.06);transition:border-color .15s}
.search:focus-within{border-color:var(--ink)}.search svg{width:20px;height:20px;margin-left:20px;flex:none;fill:none;stroke:var(--mut);stroke-width:1.8}
.search input{flex:1;border:0;background:transparent;font:17px var(--sans);color:var(--ink);padding:20px 14px;min-width:0}.search input:focus{outline:none}.search input::placeholder{color:var(--mut)}
.search button{margin-right:8px;width:44px;height:44px;border-radius:12px;border:0;background:var(--ink);cursor:pointer;display:grid;place-items:center}.search button svg{margin:0;stroke:var(--bg);stroke-width:2}
.search.left{margin-left:0}
.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:18px}.chip{font-size:13.5px;color:var(--ink2);background:var(--soft);border:1px solid var(--line);padding:6px 12px;border-radius:999px}.chip:hover{border-color:var(--line2);color:var(--ink)}
.res{max-width:720px;margin:8px auto 0;text-align:left}.res a{display:block;padding:14px 4px;border-bottom:1px solid var(--line);color:var(--ink)!important}.res a:hover{text-decoration:none!important;background:var(--soft)}.res small{display:block;color:var(--mut);font-size:13px;margin-top:2px}
.grid2{display:grid;grid-template-columns:1.55fr 1fr;gap:56px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
@media(max-width:900px){.grid2,.grid3{grid-template-columns:1fr}.grid4{grid-template-columns:1fr 1fr}.nav{display:none}.bar{gap:14px}main{padding-top:32px}.hero{padding-top:32px}}
.card{display:block;border:1px solid var(--line);border-radius:16px;padding:22px;background:var(--bg);transition:border-color .15s,transform .15s}a.card:hover{border-color:var(--line2);transform:translateY(-1px)}
.card .ic{width:36px;height:36px;border-radius:10px;background:var(--acc2);display:grid;place-items:center;margin-bottom:16px}.card .ic svg{width:19px;height:19px;fill:none;stroke:var(--acc);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.card p{color:var(--ink2);font-size:14.5px;margin:6px 0 0}.card h3 a{color:var(--ink)!important}
.tool{border:0;padding:0}.tool p{color:var(--ink2);font-size:14.5px;margin:6px 0 0}
.figs{display:flex;gap:40px;flex-wrap:wrap;justify-content:center;margin-top:40px;color:var(--mut);font-size:14px}.figs b{display:block;color:var(--ink);font-size:26px;letter-spacing:-.03em;font-weight:600}
.stat{border-top:1px solid var(--line);padding-top:14px}.fig{font-size:30px;font-weight:600;letter-spacing:-.03em}.figl{font-size:13.5px;color:var(--mut);margin-top:4px}
.item{display:grid;grid-template-columns:1fr auto;gap:18px;align-items:start;padding:18px 0;border-bottom:1px solid var(--line)}
.item>div:first-child{order:2}.item h3 a{color:var(--ink)!important}.item h3 a:hover{text-decoration:none!important;opacity:.75}
.sc{order:2;font:500 13px var(--sans);color:var(--mut);background:var(--soft);border-radius:8px;padding:5px 9px;white-space:nowrap;font-variant-numeric:tabular-nums}
.sc.h{color:var(--red);background:var(--red2)}.sc.m{color:var(--amb);background:var(--amb2)}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--ink2);margin-right:12px}.pill::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--mut)}
.st-ok::before{background:var(--acc)}.st-warn::before{background:var(--amb)}.st-off::before{background:var(--red)}.st-det::before{background:var(--line2)}
.cite{font:13px var(--mono);color:var(--ink2);background:var(--soft);padding:3px 7px;border-radius:6px}
.statute{font:18px/1.75 var(--serif);color:var(--ink);background:var(--soft);border-radius:14px;padding:26px 30px;white-space:pre-wrap;max-width:760px}
.statute a{color:var(--acc)!important;border-bottom:1px solid color-mix(in srgb,var(--acc) 35%,transparent)}.statute a:hover{text-decoration:none!important}
.toc{font-size:14.5px;line-height:2;columns:2;column-gap:40px}@media(max-width:900px){.toc{columns:1}}
.tabs{display:flex;gap:6px;margin:28px 0 8px;overflow-x:auto;scrollbar-width:none}.tabs a{color:var(--ink2)!important;font-size:14px;padding:7px 13px;border-radius:999px;background:var(--soft);white-space:nowrap}.tabs a:hover{color:var(--ink)!important;text-decoration:none!important}
table{width:100%;border-collapse:collapse;font-size:14.5px}th{font-weight:500;font-size:13px;color:var(--mut);text-align:left;border-bottom:1px solid var(--line2);padding:10px 8px}td{border-bottom:1px solid var(--line);padding:12px 8px;vertical-align:top}
.bars div{display:grid;grid-template-columns:200px 1fr 48px;gap:14px;align-items:center;font-size:14px;margin:9px 0}.bars span.b{height:6px;background:var(--acc);display:block;border-radius:6px;opacity:.85}
@media(max-width:600px){.bars div{grid-template-columns:120px 1fr 40px}}
.empty{color:var(--mut);font-size:14.5px;background:var(--soft);border-radius:12px;padding:14px 16px;margin:0}
.crumbs{font-size:13.5px;color:var(--mut);margin-bottom:20px}.crumbs a{color:var(--mut)!important}
.pn{display:flex;justify-content:space-between;font-size:14.5px;margin-top:32px;max-width:760px}
.checks{display:flex;flex-wrap:wrap;gap:6px}.chk{font-size:13px;background:var(--soft);padding:5px 10px;border-radius:999px;color:var(--mut)}.chk.y{background:var(--acc2);color:var(--acc)}
button.copy{font:13px var(--sans);border:1px solid var(--line2);background:var(--bg);color:var(--ink2);padding:5px 11px;border-radius:999px;cursor:pointer}
.rule{margin-top:36px;padding-top:0}aside h3.rule{font-size:15px;margin-bottom:10px}
details{border:1px solid var(--line);border-radius:12px;margin:8px 0}summary{cursor:pointer;padding:10px 14px;font-size:14.5px}details pre{white-space:pre-wrap;padding:0 16px 14px;font:15px/1.6 var(--serif);margin:0}
select,textarea{font-family:var(--sans);border:1px solid var(--line2);border-radius:12px;background:var(--bg);color:var(--ink)}
.mnav{display:none;margin-left:auto}.mnav summary{list-style:none;border:0;padding:6px 2px;font-size:14.5px}.mnav summary::-webkit-details-marker{display:none}
.mnav div{position:absolute;left:0;right:0;top:64px;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 24px 18px;display:flex;flex-direction:column}.mnav div a{padding:12px 0;border-bottom:1px solid var(--line)}
@media(max-width:900px){.mnav{display:block;border:0}.bar .btn{display:none}}
footer{border-top:1px solid var(--line);font-size:13.5px;color:var(--mut)}footer div{max-width:1180px;margin:auto;padding:32px 24px;display:flex;gap:24px;flex-wrap:wrap;justify-content:space-between;align-items:center}footer a:hover{color:var(--ink)}
"""


def icon(name):
    return ICON[name]


# ---------------- v3: premium dashboard shell ----------------
ICON.update({
    "grid": '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></svg>',
    "layers": '<svg viewBox="0 0 24 24"><path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/></svg>',
    "info": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.5"/></svg>',
    "sun": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "court": '<svg viewBox="0 0 24 24"><path d="M3 10l9-6 9 6M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18"/></svg>',
})

CSS3 = """
@font-face{font-family:Geist;src:url(/fonts/geist.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Instrument Serif";src:url(/fonts/display.woff2) format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Instrument Serif";src:url(/fonts/display-italic.woff2) format("woff2");font-weight:400;font-style:italic;font-display:swap}
@font-face{font-family:"NLC Logo";src:url(/fonts/logo.woff2) format("woff2");font-weight:600;font-display:block}
@font-face{font-family:Newsreader;src:url(/fonts/reading.woff2) format("woff2");font-weight:200 800;font-display:swap}
@font-face{font-family:Inter;src:url(/fonts/inter.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Source Serif";src:url(/fonts/serif.woff2) format("woff2");font-weight:200 900;font-display:swap}
:root{--bg:#f7f6f3;--panel:#ffffff;--panel2:#fbfaf8;--soft:#f1efeb;--ink:#15181b;--ink2:#41464c;--mut:#737980;--line:#e6e3dd;--line2:#d5d1c9;
--c1:#007345;--c2:#4f9b7b;--c3:#9ac8b4;--c4:#d7eadf;--acc:#007345;--acc-ink:#ffffff;--acc2:#e4f1ea;--amb:#8a5a12;--amb2:#f5eee2;--red:#8f2a2a;--red2:#f6e9e7;--blue:#4f9b7b;--vio:#6b7a70;--sage:#9ac8b4;
--sans:Geist,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;--display:"Instrument Serif",Georgia,serif;--serif:Newsreader,Georgia,serif;--mono:ui-monospace,SFMono-Regular,Menlo,monospace;--r:10px}
:root.dark{--bg:#111315;--panel:#171a1d;--panel2:#1b1e22;--soft:#1f2327;--ink:#ebe8e2;--ink2:#bdbab3;--mut:#8b8e92;--line:#262a2f;--line2:#33383e;
--c1:#8fd3b3;--c2:#5fbf94;--c3:#3c8a68;--c4:#255c45;--acc:#5fbf94;--acc-ink:#111315;--acc2:#16291f;--amb:#cfa560;--amb2:#2a2419;--red:#d28a82;--red2:#2c1f1e;--blue:#8a9fb8;--vio:#a596ab;--sage:#93ab9e}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:14.5px/1.55 var(--sans);font-feature-settings:"tnum";letter-spacing:-.003em;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
main a:not(.card):not(.btn):not(.chip):not(.nl){color:var(--acc)}main a:not(.card):not(.btn):not(.chip):not(.nl):hover{text-decoration:underline;text-underline-offset:3px}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px;border-radius:6px}
.skip{position:absolute;left:-9999px}.skip:focus{left:16px;top:12px;background:var(--panel);padding:8px 12px;z-index:20}
/* shell */
.app{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:100vh}.app>div{min-width:0}
.side{position:sticky;top:0;height:100vh;background:var(--panel);border-right:1px solid var(--line);padding:18px 14px;display:flex;flex-direction:column;gap:4px;overflow-y:auto}
.wm{display:flex;align-items:center;gap:11px;font:650 19px/1 var(--sans);letter-spacing:-.045em;padding:6px 8px 22px;color:var(--ink);white-space:nowrap}.wm b,.mbar .mt b{font-weight:650;color:var(--acc)}
.wm .wt{display:inline}.wm .wt small{font:500 9.5px var(--sans);letter-spacing:.14em;color:var(--mut)}.mark{width:38px;height:38px;flex:none}
.grp{font-size:11.5px;color:var(--mut);padding:16px 10px 6px;letter-spacing:.02em}
.nl{display:flex;align-items:center;gap:11px;padding:8px 10px;border-radius:9px;color:var(--ink2);font-size:14px}
.nl svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none;opacity:.85}
.nl:hover{background:var(--soft);color:var(--ink)}.nl.on{background:var(--soft);color:var(--ink);font-weight:500}
.side .foot{margin-top:auto;padding:12px 10px 4px;font-size:12px;color:var(--mut);border-top:1px solid var(--line)}
.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;padding:12px 28px;background:color-mix(in srgb,var(--bg) 85%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.tsearch{flex:1;min-width:0;max-width:560px;display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:11px;padding:0 12px;height:40px}
.tsearch svg{width:16px;height:16px;fill:none;stroke:var(--mut);stroke-width:2}.tsearch input{flex:1;border:0;background:transparent;color:var(--ink);font:14px var(--sans);min-width:0}.tsearch input:focus{outline:none}
.kbd{font:11.5px var(--mono);color:var(--mut);border:1px solid var(--line2);border-radius:6px;padding:1px 6px}
.tright{margin-left:auto;display:flex;gap:8px;align-items:center}
.iconbtn{width:38px;height:38px;border-radius:10px;border:1px solid var(--line2);background:var(--panel);display:grid;place-items:center;cursor:pointer;color:var(--ink2)}.iconbtn svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.8}
.btn{display:inline-flex;align-items:center;gap:8px;font:500 13.5px var(--sans);background:var(--ink);color:var(--bg);padding:0 14px;height:38px;border-radius:10px;border:0;cursor:pointer;white-space:nowrap}.btn:hover{opacity:.9}
.btn svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2}
.tres{position:absolute;top:56px;left:28px;right:28px;max-width:640px;background:var(--panel);border:1px solid var(--line2);border-radius:10px;box-shadow:0 12px 32px rgba(20,22,25,.12);max-height:70vh;overflow:auto;display:none}
.tres.on{display:block}.tres a{display:block;padding:11px 14px;border-bottom:1px solid var(--line);color:var(--ink)!important}.tres a:hover{background:var(--soft);text-decoration:none!important}.tres small{display:block;color:var(--mut);font-size:12.5px}
main{padding:28px 28px 80px;max-width:1440px}
.mtop{display:none}
@media(max-width:980px){.app{grid-template-columns:minmax(0,1fr)}.side{display:none}.side.open{display:flex;position:fixed;inset:0;z-index:30;width:auto;height:auto}.mtop{display:grid}.top{padding:10px 14px}main{padding:20px 14px 70px}.btn .lbl{display:none}.kbd{display:none}}
/* type */
h1,h2,h3{margin:0;font-weight:600;letter-spacing:-.022em;color:var(--ink)}
h1{font:400 clamp(34px,3.6vw,46px)/1.04 var(--display);letter-spacing:-.012em;margin:6px 0 10px}h2{font:400 26px/1.15 var(--display);letter-spacing:-.005em;margin:40px 0 14px}.panel h2,aside h2{font:500 15px var(--sans)}h3{font-size:15px;line-height:1.35;font-weight:550}
.kick{font-size:12.5px;color:var(--mut);margin:0}.lede{font-size:15px;color:var(--ink2);max-width:760px;margin:0}
.meta,.small{font-size:12.5px;color:var(--mut)}
.phead{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:22px}
/* panels */
.panel,.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:18px}
.panel h2{margin:0 0 4px;font:500 15px var(--sans);letter-spacing:-.01em}.panel .sub{font-size:12.5px;color:var(--mut);margin-bottom:14px}
a.card{display:block;transition:border-color .15s,background .15s}a.card:hover{border-color:var(--line2);background:var(--panel2)}
.card .ic{width:34px;height:34px;border-radius:8px;background:var(--soft);border:1px solid var(--line);display:grid;place-items:center;margin-bottom:14px}.card .ic svg{width:18px;height:18px;fill:none;stroke:var(--ink2);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.card p{color:var(--ink2);font-size:13.5px;margin:4px 0 0}
.kpis{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:16px;position:relative;overflow:hidden}

.kpi .l{font-size:12.5px;color:var(--mut);display:flex;align-items:center;gap:7px}.kpi .l i{width:7px;height:7px;border-radius:50%;background:var(--acc);display:inline-block}
.kpi .v{font:400 38px/1 var(--display);letter-spacing:-.01em;margin-top:12px}.kpi .d{font-size:12px;color:var(--mut);margin-top:2px}
.g{display:grid;gap:12px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:repeat(3,1fr)}.g21{grid-template-columns:2fr 1fr}.g12{grid-template-columns:1fr 2fr}
.grid2{display:grid;grid-template-columns:1.6fr 1fr;gap:24px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
@media(max-width:1200px){.kpis{grid-template-columns:repeat(3,1fr)}}
@media(max-width:980px){.g2,.g3,.g21,.g12,.grid2,.grid3{grid-template-columns:1fr}.grid4{grid-template-columns:1fr 1fr}.kpis{grid-template-columns:1fr 1fr}}
/* rows and tables */
.item{display:grid;grid-template-columns:1fr auto;gap:14px;align-items:start;padding:13px 2px;border-bottom:1px solid var(--line)}.item:last-child{border-bottom:0}
.item>div:first-child{order:2}.item h3{font-size:14px;font-weight:500}.item h3 a{color:var(--ink)!important}.item h3 a:hover{text-decoration:none!important;color:var(--acc)!important}
.sc{order:2;font:600 12px var(--sans);color:var(--ink2);background:var(--soft);border:1px solid var(--line2);border-radius:7px;padding:3px 8px;white-space:nowrap}
.sc.h{color:var(--red);background:var(--red2);border-color:transparent}.sc.m{color:var(--amb);background:var(--amb2);border-color:transparent}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--ink2);background:var(--soft);border-radius:999px;padding:2px 9px 2px 8px;margin-right:8px}.pill::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--mut)}
.st-ok{color:var(--acc);background:var(--acc2)}.st-ok::before{background:var(--acc)}.st-warn{color:var(--amb);background:var(--amb2)}.st-warn::before{background:var(--amb)}.st-off{color:var(--red);background:var(--red2)}.st-off::before{background:var(--red)}
table{width:100%;border-collapse:collapse;font-size:13.5px}th{font-weight:500;font-size:12px;color:var(--mut);text-align:left;border-bottom:1px solid var(--line2);padding:9px 10px;white-space:nowrap}
td{border-bottom:1px solid var(--line);padding:10px;vertical-align:top}tr:hover td{background:var(--panel2)}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.tablewrap{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);overflow:auto}
.bars div{display:grid;grid-template-columns:minmax(0,190px) 1fr 46px;gap:12px;align-items:center;font-size:13px;margin:8px 0;color:var(--ink2)}.bars span.b{height:6px;background:var(--acc);display:block;border-radius:2px}
.bars div>:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bars div span:last-child{text-align:right;color:var(--ink);font-variant-numeric:tabular-nums}
@media(max-width:600px){.bars div{grid-template-columns:110px 1fr 38px}}
.cite{font:12.5px var(--mono);color:var(--ink2);background:var(--soft);padding:2px 7px;border-radius:6px}
.statute{font:18px/1.72 var(--serif);font-optical-sizing:auto;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:24px 28px;white-space:pre-wrap;max-width:820px}
.statute a{color:var(--acc)!important;border-bottom:1px dotted var(--acc)}.statute a:hover{text-decoration:none!important}
.toc{font-size:13.5px;line-height:2.1;columns:2;column-gap:36px}@media(max-width:980px){.toc{columns:1}}
.tabs{display:flex;gap:4px;margin:20px 0 6px;overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:11px;padding:4px;width:max-content;max-width:100%}.tabs a{color:var(--ink2)!important;font-size:13px;padding:6px 12px;border-radius:8px;white-space:nowrap}.tabs a:hover{background:var(--soft);text-decoration:none!important}
.empty{color:var(--mut);font-size:13.5px;background:var(--panel);border:1px dashed var(--line2);border-radius:12px;padding:14px 16px;margin:0}
.crumbs{font-size:12.5px;color:var(--mut);margin-bottom:8px}.crumbs a{color:var(--mut)!important}
.pn{display:flex;justify-content:space-between;font-size:13.5px;margin-top:24px;max-width:820px}
.checks{display:flex;flex-wrap:wrap;gap:6px}.chk{font-size:12px;background:var(--soft);padding:4px 10px;border-radius:999px;color:var(--mut)}.chk.y{background:var(--acc2);color:var(--acc)}
button.copy{font:12.5px var(--sans);border:1px solid var(--line2);background:var(--panel);color:var(--ink2);padding:4px 10px;border-radius:8px;cursor:pointer}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{font-size:12.5px;color:var(--ink2);background:var(--panel);border:1px solid var(--line2);padding:5px 11px;border-radius:999px}.chip:hover{color:var(--ink);border-color:var(--mut)}
.rule{margin-top:22px}aside h3.rule{font-size:13.5px;margin-bottom:8px;color:var(--ink2)}
details{background:var(--panel);border:1px solid var(--line);border-radius:12px;margin:8px 0}summary{cursor:pointer;padding:10px 14px;font-size:13.5px}details pre{white-space:pre-wrap;padding:0 16px 14px;font:15px/1.6 var(--serif);margin:0}
select,textarea{font-family:var(--sans);border:1px solid var(--line2);border-radius:10px;background:var(--panel);color:var(--ink)}
.search{display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line2);border-radius:12px;padding:0 6px 0 14px;max-width:760px}.search svg{width:18px;height:18px;fill:none;stroke:var(--mut);stroke-width:1.8}
.search input{flex:1;border:0;background:transparent;color:var(--ink);font:15px var(--sans);padding:14px 4px;min-width:0}.search input:focus{outline:none}
.search button{width:38px;height:38px;border-radius:8px;border:0;background:var(--ink);display:grid;place-items:center;cursor:pointer}.search button svg{stroke:var(--bg);stroke-width:2}
.res{max-width:760px;margin-top:8px}.res a{display:block;padding:11px 4px;border-bottom:1px solid var(--line);color:var(--ink)!important}.res small{display:block;color:var(--mut);font-size:12.5px}
.figs,.hero{all:unset}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:16px}.fig{font:400 34px/1 var(--display)}.figl{font-size:12.5px;color:var(--mut);margin-top:2px}
svg.chart text{fill:var(--mut);font:11px var(--sans)}svg.chart .gl{stroke:var(--line);stroke-width:1}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--ink2);margin-top:10px}.legend i{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:6px}
footer{display:none}
"""

SHELL_JS = """<script>
(function(){
const t=document.getElementById('theme');if(t)t.onclick=()=>{const d=document.documentElement.classList.toggle('dark');try{localStorage.setItem('nlc_theme',d?'dark':'light')}catch(e){}};
const m=document.getElementById('menu'),s=document.querySelector('.side');if(m)m.onclick=()=>s.classList.toggle('open');
document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key==='k'){e.preventDefault();document.getElementById('tq').focus()}if(e.key==='Escape'){document.getElementById('tres').classList.remove('on')}});
let idx=null;const q=document.getElementById('tq'),res=document.getElementById('tres'),root=document.body.dataset.root;
const norm=s=>s.toLowerCase().replace(/[^a-z0-9 ]/g,' ');
async function load(){if(!idx){idx=await (await fetch(root+'search.json')).json();fetch(root+'search-prov.json').then(r=>r.json()).then(p=>{idx=idx.concat(p);run()})}return idx}
async function run(){const v=norm(q.value).trim();if(v.length<2){res.classList.remove('on');return}const d=await load();const ws=v.split(/\\s+/);const hits=[];
for(const x of d){const h=x.n||(x.n=norm(x.t+' '+(x.s||'')));let ok=true,sc=0;for(const w of ws){const i=h.indexOf(w);if(i<0){ok=false;break}sc+=i<40?2:1}if(ok){hits.push([sc+(x.k==='Law'?3:0),x]);if(hits.length>400)break}}
hits.sort((a,b)=>b[0]-a[0]);res.innerHTML=hits.slice(0,14).map(([_,x])=>`<a href="${root+x.u}">${x.t}<small>${x.k}${x.s?' · '+x.s.slice(0,100):''}</small></a>`).join('')||'<a>No match yet</a>';res.classList.add('on')}
if(q){q.addEventListener('input',run);q.addEventListener('focus',run);document.addEventListener('click',e=>{if(!e.target.closest('.top'))res.classList.remove('on')})}})();
</script>"""


def sidebar(r, on):
    groups = [("", [("Overview", "index.html", "grid")]),
              ("Law", [("Explore laws", "laws/index.html", "book"), ("Issues", "issues/index.html", "issues"), ("Findings", "findings/index.html", "alert"), ("Ask the Law", "ask.html", "search")]),
              ("Intelligence", [("Time Machine", "intelligence/time-machine.html", "clock"), ("Powers & safeguards", "intelligence/powers.html", "shield"),
                                ("Cases & enforcement", "cases.html", "court"), ("News & alerts", "news.html", "news"), ("States", "intelligence.html#states", "map")]),
              ("Business", [("Compliance burden", "compliance/index.html", "layers"), ("Regulators' rules", "regulators/index.html", "court")]),
              ("Reform", [("Impact simulator", "reform/simulator.html", "edit"), ("Bills & reform", "reform.html", "layers")]),
              ("About", [("Glossary", "glossary.html", "book"), ("Coverage", "coverage.html", "info"), ("Methodology", "method.html", "info")])]
    out = ""
    for g, items in groups:
        if g:
            out += f'<div class="grp">{g}</div>'
        for n, u, i in items:
            out += f'<a class="nl{" on" if on == n else ""}" href="{r}{u}">{ICON[i]}{n}</a>'
    return out


# ---------------- mobile app experience ----------------
CSS_MOBILE = """
.mbar,.tabbar,.msheet,.mclose{display:none}
@media(max-width:980px){
 body{background:var(--bg);padding-bottom:calc(74px + env(safe-area-inset-bottom))}
 .side,.mtop{display:none!important}
 .mbar{display:flex;position:sticky;top:0;z-index:15;align-items:center;gap:10px;padding:12px 16px;padding-top:calc(12px + env(safe-area-inset-top));background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
 .mbar .mark{width:34px;height:34px}.mbar .mt{font:650 18px/1 var(--sans);letter-spacing:-.045em}
 .mbar button{margin-left:auto;width:40px;height:40px;border-radius:12px;border:1px solid var(--line2);background:var(--panel);display:grid;place-items:center;color:var(--ink)}
 .mbar button svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.9}
 .top{display:none}
 body.searching{overflow:hidden}
 body.searching .top{display:flex;position:fixed;inset:0;z-index:40;flex-wrap:wrap;align-content:flex-start;gap:10px;padding:14px 16px;padding-top:calc(14px + env(safe-area-inset-top));background:var(--bg);border:0}
 body.searching .tsearch{max-width:none;height:48px;border-radius:14px;flex:1}
 body.searching .tsearch input{font-size:16px}
 body.searching .tright{display:none}
 body.searching .mclose{display:block;border:0;background:none;color:var(--acc);font:500 15px var(--sans);padding:0 2px}
 body.searching .tres{display:block;position:static;flex-basis:100%;max-width:none;max-height:none;border:0;box-shadow:none;background:transparent;overflow:visible}
 body.searching .tres a{padding:14px 2px;font-size:15px}
 .tabbar{display:grid;grid-template-columns:repeat(5,1fr);position:fixed;left:0;right:0;bottom:0;z-index:20;background:color-mix(in srgb,var(--panel) 94%,transparent);backdrop-filter:blur(16px);border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom))}
 .tabbar a,.tabbar button{display:flex;flex-direction:column;align-items:center;gap:3px;font:500 10.5px var(--sans);color:var(--mut);padding:6px 0;background:none;border:0}
 .tabbar svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
 .tabbar .on{color:var(--acc)}
 .msheet{position:fixed;inset:0;z-index:30;background:rgba(10,12,14,.35);display:none}
 .msheet.on{display:block}
 .msheet>div{position:absolute;left:0;right:0;bottom:0;background:var(--panel);border-radius:20px 20px 0 0;padding:10px 16px calc(90px + env(safe-area-inset-bottom));max-height:82vh;overflow:auto;box-shadow:0 -10px 40px rgba(0,0,0,.15)}
 .msheet .grab{width:40px;height:4px;border-radius:4px;background:var(--line2);margin:6px auto 14px}
 .msheet .grp{padding:14px 4px 6px}.msheet .nl{padding:13px 6px;font-size:15.5px;border-radius:12px}.msheet .nl svg{width:20px;height:20px}
 main{padding:20px 16px 40px}
 h1{font-size:34px;line-height:1.05}
 h2{font-size:24px;margin:30px 0 12px}
 .lede{font-size:15px}
 .phead{margin-bottom:16px}.phead .chips{display:none}
 .kpis{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px;margin:0 -16px;padding:2px 16px 6px;scrollbar-width:none}.kpis::-webkit-scrollbar{display:none}
 .kpi{flex:0 0 46%;scroll-snap-align:start;padding:14px}.kpi .v{font-size:34px}
 .panel{padding:16px;border-radius:16px}.g{gap:10px}
 .grid3{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px;margin:0 -16px;padding:2px 16px 6px;scrollbar-width:none}.grid3::-webkit-scrollbar{display:none}
 .grid3 .card{flex:0 0 72%;scroll-snap-align:start}
 .item{padding:14px 0;gap:10px}.item h3{font-size:15px;line-height:1.35}
 .item .meta{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
 .statute{font-size:18px;line-height:1.75;padding:20px 18px;border-radius:16px;margin:0 -4px}
 .tabs{width:auto;margin-left:-16px;margin-right:-16px;border-radius:0;border-left:0;border-right:0;padding:6px 12px}
 .pn{position:sticky;bottom:calc(70px + env(safe-area-inset-bottom));background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 16px;box-shadow:0 6px 20px rgba(0,0,0,.08);margin-top:28px}
 table{font-size:14px}td,th{padding:10px 8px}
 .bars div{grid-template-columns:minmax(0,1fr) 70px 36px}
 .chips{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px;padding:0 16px 4px;scrollbar-width:none}.chips::-webkit-scrollbar{display:none}.chip{white-space:nowrap}
 .crumbs{display:none}
 .search{border-radius:14px}.search input{font-size:16px}
}
"""

MOBILE_JS = """<script>
(function(){const b=document.body;const s=document.getElementById('msearch'),c=document.getElementById('mclose'),m=document.getElementById('mmore'),sh=document.getElementById('msheet');
if(s)s.onclick=()=>{b.classList.add('searching');setTimeout(()=>document.getElementById('tq').focus(),50)};
if(c)c.onclick=()=>{b.classList.remove('searching');document.getElementById('tres').classList.remove('on')};
if(m)m.onclick=()=>sh.classList.toggle('on');if(sh)sh.onclick=e=>{if(e.target===sh)sh.classList.remove('on')};
const t2=document.getElementById('mtheme');if(t2)t2.onclick=()=>{const d=document.documentElement.classList.toggle('dark');try{localStorage.setItem('nlc_theme',d?'dark':'light')}catch(e){}};})();
</script>"""


def tabbar(r, on):
    tabs = [("Overview", "index.html", "grid"), ("Laws", "laws/index.html", "book"), ("Issues", "issues/index.html", "issues"), ("Ask", "ask.html", "search")]
    active = {"Overview": "Overview", "Explore laws": "Laws", "Issues": "Issues", "Findings": "Issues", "Ask the Law": "Ask"}.get(on, "More")
    out = "".join(f'<a href="{r}{u}" class="{"on" if active == n else ""}">{ICON[i]}{n}</a>' for n, u, i in tabs)
    return out + f'<button id="mmore" class="{"on" if active == "More" else ""}" aria-label="More">{ICON["layers"]}More</button>'


# ---------------- v4: elevated (default dark, glass, depth, motion) ----------------
# Custom duotone icon set: a soft filled shape (class "f") under a fine stroke.
ICON.update({
    "grid": '<svg viewBox="0 0 24 24"><rect class="f" x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect class="f" x="13.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg>',
    "book": '<svg viewBox="0 0 24 24"><path class="f" d="M12 6.5c-2-1.6-4.8-2-8-1.6v13c3.2-.4 6 0 8 1.6z"/><path d="M12 6.5c-2-1.6-4.8-2-8-1.6v13c3.2-.4 6 0 8 1.6M12 6.5c2-1.6 4.8-2 8-1.6v13c-3.2-.4-6 0-8 1.6M12 6.5v13"/></svg>',
    "alert": '<svg viewBox="0 0 24 24"><path class="f" d="M12 3.5 21 19.5H3z"/><path d="M12 3.5 21 19.5H3z"/><path d="M12 10v4.2M12 16.8v.2"/></svg>',
    "issues": '<svg viewBox="0 0 24 24"><rect class="f" x="4" y="4" width="16" height="5" rx="1.5"/><rect x="4" y="4" width="16" height="5" rx="1.5"/><rect x="4" y="11.5" width="11" height="3.5" rx="1.2"/><rect x="4" y="17" width="7" height="3" rx="1"/></svg>',
    "search": '<svg viewBox="0 0 24 24"><circle class="f" cx="10.5" cy="10.5" r="6.5"/><circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.6-4.6"/></svg>',
    "clock": '<svg viewBox="0 0 24 24"><circle class="f" cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.2 2"/><path d="M3 5.5 5.5 3M21 5.5 18.5 3"/></svg>',
    "shield": '<svg viewBox="0 0 24 24"><path class="f" d="M12 3.2 19.5 6v5.6c0 4.4-3.1 8-7.5 9.2-4.4-1.2-7.5-4.8-7.5-9.2V6z"/><path d="M12 3.2 19.5 6v5.6c0 4.4-3.1 8-7.5 9.2-4.4-1.2-7.5-4.8-7.5-9.2V6z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/></svg>',
    "scale": '<svg viewBox="0 0 24 24"><path d="M12 4v16M7 20h10M5 7h14"/><path class="f" d="M2.5 14a3 3 0 0 0 6 0L5.5 8z"/><path d="M2.5 14a3 3 0 0 0 6 0L5.5 8zM15.5 14a3 3 0 0 0 6 0l-3-6z"/></svg>',
    "court": '<svg viewBox="0 0 24 24"><path class="f" d="M3 9.5 12 4l9 5.5z"/><path d="M3 9.5 12 4l9 5.5zM5.5 10v7.5M9.8 10v7.5M14.2 10v7.5M18.5 10v7.5M3.5 20h17"/></svg>',
    "news": '<svg viewBox="0 0 24 24"><rect class="f" x="7" y="7" width="5" height="5" rx="1"/><path d="M4 5.5h13v13a1.5 1.5 0 0 0 3 0V9h-3"/><path d="M4 5.5v12A1.5 1.5 0 0 0 5.5 19h13M7 7h5v5H7zM14.5 8h0M7 15h7.5M14.5 11.5h0"/></svg>',
    "map": '<svg viewBox="0 0 24 24"><path class="f" d="M9 4.5v14l6 2v-14z"/><path d="M3.5 6.5 9 4.5l6 2 5.5-2v13L15 19.5l-6-2-5.5 2z"/><path d="M9 4.5v13M15 6.5v13"/></svg>',
    "edit": '<svg viewBox="0 0 24 24"><path class="f" d="m15 5.5 3.5 3.5L9 18.5H5.5V15z"/><path d="m15 5.5 3.5 3.5L9 18.5H5.5V15zM13 7.5l3.5 3.5M4 21h16"/></svg>',
    "layers": '<svg viewBox="0 0 24 24"><path class="f" d="m12 3.5 8.5 4.5-8.5 4.5L3.5 8z"/><path d="m12 3.5 8.5 4.5-8.5 4.5L3.5 8zM3.5 12l8.5 4.5 8.5-4.5M3.5 16l8.5 4.5 8.5-4.5"/></svg>',
    "info": '<svg viewBox="0 0 24 24"><circle class="f" cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8v.2"/></svg>',
    "sun": '<svg viewBox="0 0 24 24"><path class="f" d="M12 3.5a8.5 8.5 0 1 0 8.5 8.5A6.5 6.5 0 0 1 12 3.5z"/><path d="M12 3.5a8.5 8.5 0 1 0 8.5 8.5A6.5 6.5 0 0 1 12 3.5z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "file": '<svg viewBox="0 0 24 24"><path class="f" d="M6 3.5h8l4.5 4.5v12.5H6z"/><path d="M6 3.5h8l4.5 4.5v12.5H6zM14 3.5V8h4.5M9 12.5h6M9 16h6"/></svg>',
    "conflict": '<svg viewBox="0 0 24 24"><rect class="f" x="3.5" y="5" width="7" height="14" rx="1.5"/><rect x="3.5" y="5" width="7" height="14" rx="1.5"/><rect x="13.5" y="5" width="7" height="14" rx="1.5"/><path d="m10.5 10 3 4M13.5 10l-3 4"/></svg>',
    "coin": '<svg viewBox="0 0 24 24"><ellipse class="f" cx="12" cy="7" rx="7.5" ry="3"/><ellipse cx="12" cy="7" rx="7.5" ry="3"/><path d="M4.5 7v5c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3V7M4.5 12v5c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-5"/></svg>',
    "flag": '<svg viewBox="0 0 24 24"><path class="f" d="M5.5 4.5h12l-2.5 4 2.5 4h-12z"/><path d="M5.5 21V4.5h12l-2.5 4 2.5 4h-12"/></svg>',
    "play": '<svg viewBox="0 0 24 24"><path class="f" d="M7.5 5v14l11-7z"/><path d="M7.5 5v14l11-7z"/></svg>',
})

CSS4 = """
:root{--glass:rgba(255,255,255,.62);--glass2:rgba(255,255,255,.8);--edge:rgba(20,24,22,.07);--edge2:rgba(20,24,22,.12);--hi:rgba(255,255,255,.9);
--sh1:0 1px 2px rgba(16,24,20,.05),0 8px 24px -12px rgba(16,24,20,.14);--sh2:0 2px 4px rgba(16,24,20,.06),0 22px 44px -18px rgba(16,24,20,.22);--ease:cubic-bezier(.2,.7,.2,1)}
:root.dark{--bg:#0a0d0c;--panel:#111614;--panel2:#151b18;--soft:#18201c;--ink:#ecefe9;--ink2:#b9c1bb;--mut:#7f8a84;--line:rgba(255,255,255,.06);--line2:rgba(255,255,255,.1);
--glass:rgba(20,27,24,.55);--glass2:rgba(26,34,30,.75);--edge:rgba(255,255,255,.065);--edge2:rgba(255,255,255,.11);--hi:rgba(255,255,255,.05);
--sh1:0 1px 0 rgba(255,255,255,.03) inset,0 12px 30px -16px rgba(0,0,0,.7);--sh2:0 1px 0 rgba(255,255,255,.05) inset,0 26px 50px -20px rgba(0,0,0,.85);
--acc:#3fbf87;--acc2:rgba(63,191,135,.12);--c1:#3fbf87;--c2:#2a8f63;--c3:#7dd3ad;--c4:#1d5c42;--red:#e8877c;--red2:rgba(232,135,124,.12);--amb:#d9ad62;--amb2:rgba(217,173,98,.12)}
body{background:var(--bg)}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
background:radial-gradient(900px 500px at 12% -8%,color-mix(in srgb,var(--acc) 10%,transparent),transparent 70%),radial-gradient(700px 500px at 100% 0%,color-mix(in srgb,var(--acc) 5%,transparent),transparent 70%),
radial-gradient(circle at 1px 1px,var(--edge) 1px,transparent 1.4px) 0 0/22px 22px}
/* glass surfaces */
.panel,.card,.kpi,.stat,.tablewrap,.statute,.glass,details,.repercussions,.tmlist,.ftoc-in{background:var(--glass);border:1px solid var(--edge);box-shadow:var(--sh1);-webkit-backdrop-filter:blur(18px) saturate(140%);backdrop-filter:blur(18px) saturate(140%);border-radius:14px}
.side{background:color-mix(in srgb,var(--panel) 70%,transparent);-webkit-backdrop-filter:blur(22px);backdrop-filter:blur(22px);border-right:1px solid var(--edge)}
.top{background:color-mix(in srgb,var(--bg) 60%,transparent);border-bottom:1px solid var(--edge);-webkit-backdrop-filter:blur(18px) saturate(150%);backdrop-filter:blur(18px) saturate(150%)}
.tsearch,.iconbtn,select,textarea,.search,.tabs,.chip,button.copy{background:var(--glass);border:1px solid var(--edge2);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}
.tres{background:var(--glass2);border:1px solid var(--edge2);box-shadow:var(--sh2);-webkit-backdrop-filter:blur(24px);backdrop-filter:blur(24px)}
a.card,.icard,.kpi{transition:transform .35s var(--ease),box-shadow .35s var(--ease),border-color .35s}
a.card:hover,.icard:hover{transform:translateY(-3px);box-shadow:var(--sh2);border-color:color-mix(in srgb,var(--acc) 35%,var(--edge2));background:var(--glass2)}
.btn{background:var(--acc);color:#05140d;font-weight:600;box-shadow:0 6px 18px -8px color-mix(in srgb,var(--acc) 70%,transparent);transition:transform .2s,box-shadow .2s}.btn:hover{transform:translateY(-1px);opacity:1}
.btn.ghost{background:var(--glass);color:var(--ink);border:1px solid var(--edge2);box-shadow:none}
.actions{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 4px}
/* icons */
svg .f{fill:currentColor;stroke:none;opacity:.16}
.nl svg,.card .ic svg,.btn svg,.iconbtn svg,.tabbar svg,.tfilter svg,.tl-n svg{fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.nl.on{background:var(--acc2);color:var(--ink)}.nl.on svg{color:var(--acc)}.nl.on svg .f{opacity:.35}
.card .ic,.icard .ic{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;background:var(--acc2);border:1px solid color-mix(in srgb,var(--acc) 22%,transparent);color:var(--acc)}
.card .ic svg{width:19px;height:19px;stroke:currentColor}
/* headings */
h1{font-size:clamp(36px,4vw,52px)}.sechead{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:34px 0 12px}.sechead h2{margin:0}
.kpis.k3{grid-template-columns:repeat(3,1fr)}.kpis.k4{grid-template-columns:repeat(4,1fr)}
.kpi .v{font-size:42px;background:linear-gradient(180deg,var(--ink),color-mix(in srgb,var(--ink) 70%,var(--acc)));-webkit-background-clip:text;background-clip:text;color:transparent}
.kpi::after{content:"";position:absolute;inset:0 0 auto 0;height:1px;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--acc) 50%,transparent),transparent);opacity:.6}
/* issue cards */
.icard{position:relative;overflow:hidden;padding:18px}.icard .ihead{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}
.icard h3{font-size:15px;color:var(--ink);min-height:2.6em}.icard p{font-size:13px;color:var(--ink2);margin:10px 0 0}
.inum{display:flex;align-items:baseline;gap:8px;margin-top:8px;color:var(--ink2);font-size:13px}.inum b{font:400 34px/1 var(--display);color:var(--ink)}.inum span{margin-left:auto;color:var(--mut);font-size:12px;text-align:right}
.meter{height:4px;border-radius:4px;background:var(--line);margin-top:12px;overflow:hidden}.meter i{display:block;height:100%;width:var(--w);background:linear-gradient(90deg,var(--c2),var(--acc));border-radius:4px;transform-origin:left;animation:grow 1.1s var(--ease) both}
/* bars, charts */
.bars span.b{background:linear-gradient(90deg,var(--c2),var(--acc));height:7px;border-radius:7px;width:var(--w);transform-origin:left;animation:grow 1s var(--ease) both}
.bars a.brow{display:grid;grid-template-columns:minmax(0,190px) 1fr 46px;gap:12px;align-items:center;font-size:13px;margin:4px -8px;padding:6px 8px;border-radius:9px;color:var(--ink2)!important;text-decoration:none!important}
.bars a.brow:hover{background:var(--acc2);color:var(--ink)!important}.bars a.brow>span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bars a.brow>span:last-child{text-align:right;color:var(--ink)}
svg.cols rect.col{fill:url(#none);fill:var(--acc);opacity:.85;transform-box:fill-box;transform-origin:bottom;animation:rise .9s var(--ease) both;animation-delay:calc(var(--i)*60ms);transition:opacity .2s}
svg.cols a:hover rect.col{opacity:1;fill:var(--c3)}svg.cols .cv{opacity:0;transition:opacity .2s;fill:var(--ink)!important;font-weight:600}svg.cols a:hover .cv,svg.cols g:hover .cv{opacity:1}
svg.donut .seg{animation:draw 1.2s var(--ease) both;animation-delay:calc(var(--i)*120ms);transition:stroke-width .2s}svg.donut a:hover .seg{stroke-width:18}
svg.donut .dt{font:400 28px var(--display);fill:var(--ink)}
.donutwrap{display:flex;gap:22px;align-items:center;flex-wrap:wrap}.legend{display:flex;flex-direction:column;gap:9px}.legend a,.legend span{color:var(--ink2)!important;text-decoration:none!important;font-size:13px}.legend a:hover{color:var(--ink)!important}
@keyframes grow{from{transform:scaleX(0)}}@keyframes rise{from{transform:scaleY(0)}}@keyframes draw{from{stroke-dasharray:0 var(--C)}}
@keyframes fadeup{from{opacity:0;transform:translateY(10px)}}
main>*{animation:fadeup .6s var(--ease) both}main>*:nth-child(2){animation-delay:.05s}main>*:nth-child(3){animation-delay:.1s}main>*:nth-child(4){animation-delay:.15s}main>*:nth-child(5){animation-delay:.2s}main>*:nth-child(n+6){animation-delay:.25s}
.reveal{opacity:0;transform:translateY(14px);transition:opacity .7s var(--ease),transform .7s var(--ease)}.reveal.in{opacity:1;transform:none}
.fadein{animation:fadeup .5s var(--ease) both}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.reveal{opacity:1;transform:none}}
/* tables */
table.sortable th{cursor:pointer;user-select:none}table.sortable th:hover{color:var(--ink)}th.asc::after{content:" ↑"}th.desc::after{content:" ↓"}
tr.rowlink{cursor:pointer}tr:hover td{background:var(--acc2)}
.tfilter{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--edge)}.tfilter svg{width:16px;height:16px;color:var(--mut)}.tfilter input{flex:1;border:0;background:transparent;color:var(--ink);font:14px var(--sans)}.tfilter input:focus{outline:none}
.att{display:inline-block;min-width:28px;text-align:center;font:600 11.5px var(--sans);color:var(--amb);background:var(--amb2);border-radius:6px;padding:2px 6px}
.sc{border:0;background:var(--soft);border-radius:8px}.sc.h{box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--red) 30%,transparent)}.sc.m{box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--amb) 30%,transparent)}
/* tabs */
.tabs{border-radius:12px}.tabs a.on,.tabs.seg a.on{background:var(--acc2);color:var(--ink)!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--acc) 30%,transparent)}.tabs button.copy{margin-left:6px}
/* lifeline + vertical timeline */
.lifeline{position:relative;height:96px;margin:10px 0 4px;background:var(--glass);border:1px solid var(--edge);border-radius:14px;box-shadow:var(--sh1)}
.tl-heat{position:absolute;left:0;right:0;top:12px;height:34px}.tl-heat i{position:absolute;bottom:0;width:4px;margin-left:-2px;border-radius:3px 3px 0 0;background:color-mix(in srgb,var(--amb) 55%,transparent);animation:rise .8s var(--ease) both;transform-origin:bottom}
.tl-line{position:absolute;left:2%;right:2%;top:54px;height:2px;background:var(--line2);border-radius:2px;overflow:hidden}.tl-line i{display:block;height:100%;background:linear-gradient(90deg,var(--c4),var(--acc));animation:grow 1.4s var(--ease) both;transform-origin:left}
.tl-dot{position:absolute;top:48px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:var(--bg);border:3px solid var(--acc);box-shadow:0 0 0 4px var(--acc2);animation:pop .5s var(--ease) both;animation-delay:calc(.4s + var(--i)*80ms);transition:transform .2s}.tl-dot:hover{transform:scale(1.35)}
.t-consolidation.tl-dot,.tl-legend i.t-consolidation{border-color:var(--c3)}.t-amendment.tl-dot,.t-amends.tl-dot,.tl-legend i.t-amendment{border-color:var(--amb)}.t-replaced.tl-dot,.tl-legend i.t-replaced{border-color:var(--red)}
.tl-ticks{position:absolute;left:0;right:0;bottom:8px;height:14px}.tl-ticks span{position:absolute;transform:translateX(-50%);font-size:11px;color:var(--mut)}
.tl-legend{flex-direction:row;gap:14px;margin:8px 0 14px}.tl-legend i{display:inline-block;width:10px;height:10px;border-radius:50%;border:2.5px solid var(--acc);margin-right:6px;vertical-align:-1px}.tl-legend i.t-news{border:0;border-radius:2px;background:color-mix(in srgb,var(--amb) 55%,transparent)}
@keyframes pop{from{transform:scale(0)}}
.vtl{list-style:none;margin:0;padding:0;position:relative}.vtl::before{content:"";position:absolute;left:83px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--acc),var(--line2))}
.vtl li{display:grid;grid-template-columns:64px 40px 1fr;gap:0 12px;align-items:start;padding:10px 0;animation:fadeup .5s var(--ease) both;animation-delay:calc(var(--i)*70ms)}
.tl-y{font:400 22px/1.4 var(--display);text-align:right;color:var(--ink)}.tl-n{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--glass2);border:1px solid var(--edge2);box-shadow:var(--sh1);color:var(--acc);position:relative;z-index:1}.tl-n svg{width:19px;height:19px}
.vtl li.t-amendment .tl-n,.vtl li.t-amends .tl-n{color:var(--amb)}.vtl li.t-replaced .tl-n{color:var(--red)}
.tl-c{background:var(--glass);border:1px solid var(--edge);border-radius:12px;padding:12px 14px;box-shadow:var(--sh1)}.tl-c h3{font-size:14.5px}
/* time machine */
.tm-hero{padding:24px 26px 18px}.tm-top{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:flex-end}.tm-ctl{display:flex;gap:8px}
.tm-h{font-size:clamp(34px,4.4vw,58px)}.tm-h span{color:var(--acc);font-variant-numeric:tabular-nums}
.tm-scale{position:relative;margin:26px 0 6px;padding-top:70px}.tm-hist{position:absolute;left:0;right:0;top:0;height:66px}
.tm-hist i{position:absolute;bottom:0;width:4px;margin-left:-2px;border-radius:3px 3px 0 0;background:color-mix(in srgb,var(--acc) 45%,transparent);cursor:pointer;transition:background .2s,transform .2s;transform-origin:bottom;animation:rise .9s var(--ease) both}
.tm-hist i:hover,.tm-hist i.on{background:var(--acc);transform:scaleX(1.6)}
.tm-scale input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:6px;border-radius:6px;background:linear-gradient(90deg,var(--acc) var(--p,100%),var(--line2) var(--p,100%));outline:none;margin:0}
.tm-scale input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:22px;height:22px;border-radius:50%;background:var(--bg);border:3px solid var(--acc);box-shadow:0 0 0 6px var(--acc2),var(--sh1);cursor:grab}
.tm-scale input[type=range]::-moz-range-thumb{width:18px;height:18px;border-radius:50%;background:var(--bg);border:3px solid var(--acc);box-shadow:0 0 0 6px var(--acc2);cursor:grab}
.tm-scale .tl-ticks{position:relative;height:20px;margin-top:8px}
.tmlist{border:0;box-shadow:none;background:transparent;max-height:560px;overflow:auto}.tmrow{display:flex;justify-content:space-between;gap:12px;padding:11px 16px;border-bottom:1px solid var(--edge);color:var(--ink)!important;text-decoration:none!important}.tmrow:hover{background:var(--acc2)}
/* full text reader */
.reader{display:grid;grid-template-columns:280px minmax(0,1fr);gap:22px;margin-top:16px}.ftoc{position:relative}.ftoc-in{position:sticky;top:76px;max-height:calc(100vh - 96px);overflow:auto;padding:10px}
.ftoc-in input{width:100%;margin-bottom:8px;padding:9px 11px;border-radius:9px;border:1px solid var(--edge2);background:var(--panel);color:var(--ink);font:13px var(--sans)}
.ftoc-in a{display:block;font-size:12.5px;color:var(--ink2)!important;padding:5px 8px;border-radius:7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-decoration:none!important}.ftoc-in a:hover{background:var(--acc2);color:var(--ink)!important}.ftoc-in a b{color:var(--acc);font-weight:600;margin-right:4px}
.ftextwrap{background:var(--glass);border:1px solid var(--edge);border-radius:16px;box-shadow:var(--sh1);padding:12px 34px 30px;max-width:900px}
.fsec{padding:22px 0 6px;border-bottom:1px solid var(--edge);scroll-margin-top:80px}.fsec:last-child{border:0}.fsec:target{background:var(--acc2);margin:0 -20px;padding-left:20px;padding-right:20px;border-radius:10px}
.fsh{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:8px}.fnum{font:600 13px var(--sans);color:var(--acc)!important;background:var(--acc2);padding:3px 9px;border-radius:7px}.fsh h3{font:400 21px/1.25 var(--display)}
.fbadge{margin-left:auto;font:600 11.5px var(--sans);color:var(--red)!important;background:var(--red2);padding:3px 9px;border-radius:999px}
.ftext{font:18px/1.78 var(--serif);white-space:pre-wrap;color:var(--ink)}
.pdfwrap{margin-top:16px;border-radius:16px;overflow:hidden;border:1px solid var(--edge);box-shadow:var(--sh2);background:#fff}.pdfwrap iframe{width:100%;height:82vh;border:0;display:block}
@media(max-width:980px){.reader{grid-template-columns:1fr}.ftoc{display:none}.ftextwrap{padding:6px 16px 20px}.ftext{font-size:17.5px}}
@media print{.side,.top,.tabbar,.mbar,.ftoc,.tabs,.crumbs{display:none!important}.app{display:block}.ftextwrap{box-shadow:none;border:0}body::before{display:none}}
/* simulator repercussions */
.repercussions{padding:18px;margin:4px 0 16px}.repercussions .rh{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:10px}.repercussions h3{font:400 24px var(--display)}
.repercussions h4{font:600 12.5px var(--sans);letter-spacing:.02em;margin:0 0 8px}.pos,.neg{border-radius:12px;padding:14px 16px;background:var(--panel2);border:1px solid var(--edge)}
.pos{background:color-mix(in srgb,var(--acc) 7%,var(--glass))}.neg{background:color-mix(in srgb,var(--red) 7%,var(--glass))}.pos h4{color:var(--acc)}.neg h4{color:var(--red)}.pos p,.neg p{font-size:13.5px;margin:0 0 8px;color:var(--ink2)}
.seg2{display:inline-flex;gap:4px;padding:4px;border-radius:11px;background:var(--panel2);border:1px solid var(--edge);margin-bottom:12px}.seg2 button{border:0;background:none;color:var(--ink2);font:500 13px var(--sans);padding:6px 12px;border-radius:8px;cursor:pointer}.seg2 button.on{background:var(--acc2);color:var(--ink)}
.simblk{background:var(--glass);border:1px solid var(--edge);border-radius:12px;padding:4px 16px 10px}.simblk h3.rule{margin-top:12px}
@media(max-width:980px){.kpis.k3,.kpis.k4{display:flex}.vtl::before{left:71px}.vtl li{grid-template-columns:52px 40px 1fr}}
/* highlighted problem passages */
.statute mark,.ftext mark{background:color-mix(in srgb,var(--amb) 22%,transparent);color:inherit;border-radius:3px;padding:1px 2px;box-shadow:0 0 0 1px color-mix(in srgb,var(--amb) 35%,transparent);-webkit-box-decoration-break:clone;box-decoration-break:clone}
.statute mark u,.ftext mark u{text-decoration:underline 2px var(--red);text-underline-offset:4px;font-weight:600}
.statute a.hl,.ftext a.hl{border:0!important;color:inherit!important;text-decoration:none!important}.statute a.hl:hover mark{background:color-mix(in srgb,var(--amb) 38%,transparent)}
.statute.focus{max-height:440px;overflow:auto;position:relative}
.chip{display:inline-flex;align-items:center;gap:6px}.chip svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.7}
/* language, plain words, glossary, citations, compliance */
.langpick{display:inline-flex;align-items:center;gap:6px;height:38px;padding:0 6px 0 12px;border-radius:999px;background:var(--acc2);color:var(--acc);border:1px solid color-mix(in srgb,var(--acc) 35%,transparent);cursor:pointer}.langsel{height:36px;border:0;background:transparent;padding:0 6px;font:600 13.5px var(--sans);color:var(--acc);cursor:pointer;appearance:auto}
[data-l]{display:none}html[data-lang="en"] [data-l="en"],html[data-lang="pcm"] [data-l="pcm"],html[data-lang="ha"] [data-l="ha"],html[data-lang="yo"] [data-l="yo"],html[data-lang="ig"] [data-l="ig"]{display:revert}
.plain{padding:16px 18px;margin:14px 0}.plain .ph{display:flex;justify-content:space-between;gap:10px;margin-bottom:6px}.plain .pw{font-size:15.5px;color:var(--ink);margin:0}.plain ul{margin:8px 0 0;padding-left:18px;color:var(--ink2);font-size:13.5px}
.fplain{font-size:13.5px;color:var(--ink2);background:var(--acc2);border-radius:8px;padding:7px 10px;margin:0 0 10px}
abbr.gt{text-decoration:none;border-bottom:1px dotted color-mix(in srgb,var(--acc) 70%,transparent);cursor:help;position:relative}
.gtip{position:absolute;z-index:50;max-width:340px;background:var(--glass2);border:1px solid var(--edge2);box-shadow:var(--sh2);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px);border-radius:12px;padding:10px 12px;font:13px/1.5 var(--sans);color:var(--ink)}
.glist{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.gterm{background:var(--glass);border:1px solid var(--edge);border-radius:12px;padding:12px 14px}.gterm h3{font-size:14.5px;margin-bottom:4px}.gterm p{font-size:13.5px;color:var(--ink2);margin:0}
@media(max-width:980px){.glist{grid-template-columns:1fr}}
.vchk{font:600 10.5px var(--sans);border-radius:6px;padding:1px 6px;margin-left:4px;white-space:nowrap}.vchk.y{color:var(--acc);background:var(--acc2)}.vchk.q{color:var(--amb);background:var(--amb2)}
.cal{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.calc{display:flex;flex-direction:column;gap:2px;padding:10px;border-radius:10px;background:var(--panel2);border:1px solid var(--edge);color:var(--ink2)!important;text-decoration:none!important}
.calc b{font:500 24px var(--display);color:var(--ink);letter-spacing:-.03em}.calc span{font-size:11.5px}.calc.on,.calc:hover,.bars a.brow.on{background:var(--acc2)}
/* suggested changes */
.fixbox{background:var(--glass);border:1px solid var(--edge);border-radius:14px;box-shadow:var(--sh1);padding:18px 20px}
.fixhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}.fixsum{font-size:15px;color:var(--ink);margin:4px 0 12px}
.redline del{color:var(--red);text-decoration:line-through 1.5px;background:var(--red2);border-radius:3px;padding:0 2px}
.redline ins{color:var(--acc);text-decoration:none;background:var(--acc2);border-radius:3px;padding:0 2px;box-shadow:inset 0 -1.5px 0 var(--acc)}
.basis{display:grid;grid-template-columns:1fr 1fr;gap:10px}.bgrp{background:var(--panel2);border:1px solid var(--edge);border-radius:12px;padding:12px 14px}
.bgrp h4{display:flex;align-items:center;gap:8px;font:600 12.5px var(--sans);margin:0 0 6px;color:var(--ink)}.bgrp h4 svg{width:16px;height:16px;fill:none;stroke:var(--acc);stroke-width:1.6}
.bgrp ul,.cons{margin:0;padding-left:18px;font-size:13.5px;color:var(--ink2)}.bgrp li,.cons li{margin:4px 0}
@media(max-width:980px){.basis{grid-template-columns:1fr}}
/* news alerts */
.alert{background:var(--glass);border:1px solid var(--edge);border-radius:14px;box-shadow:var(--sh1);padding:16px 18px;margin:10px 0;position:relative;overflow:hidden}
.a-problematic{background:radial-gradient(90% 120% at 100% 0,color-mix(in srgb,var(--red) 10%,transparent),transparent 60%),var(--glass)}.a-questionable{background:radial-gradient(90% 120% at 100% 0,color-mix(in srgb,var(--amb) 10%,transparent),transparent 60%),var(--glass)}.a-appropriate{background:radial-gradient(90% 120% at 100% 0,color-mix(in srgb,var(--acc) 9%,transparent),transparent 60%),var(--glass)}
.alert .ah{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px}.alert h3{font-size:15.5px;margin:2px 0 4px}.alert h3 a{color:var(--ink)!important}
.alert p{font-size:13.5px;color:var(--ink2);margin:8px 0 0}.alert .aw{color:var(--ink)}.alert h4{font:600 12.5px var(--sans);margin:12px 0 4px}.alert ul{margin:0;padding-left:18px;font-size:13.5px;color:var(--ink2)}
.panel .alert{background:transparent;box-shadow:none;border-width:0 0 1px;border-radius:0;margin:0;padding:12px 4px}.panel .alert:last-child{border:0}
/* headline type: Geist throughout (owner choice A, 9 Dec 2026) */
:root,:root.dark{--display:Geist,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
h1{font-weight:620;letter-spacing:-.045em;line-height:1.02}h2{font-weight:600;letter-spacing:-.03em}
.kpi .v,.fig,.inum b,.tl-y,svg.donut .dt{font-weight:500;letter-spacing:-.04em}
.fsh h3,.repercussions h3{font-weight:600;letter-spacing:-.025em}.tm-h{font-weight:620}
"""

SHELL_JS4 = """<script>
(function(){
// count-up numbers
const io=('IntersectionObserver' in window)?new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target);const n=en.target.querySelectorAll?en.target.querySelectorAll('[data-count],.kpi .v'):[];n.forEach(count)}}),{threshold:.12}):null;
function count(el){if(el.dataset.done)return;el.dataset.done=1;const t=el.textContent.trim(),m=t.match(/^([\\d,]+)(.*)$/);if(!m)return;const to=+m[1].replace(/,/g,''),suf=m[2];if(!to||to>10000000)return;const t0=performance.now(),d=900;
(function step(now){const p=Math.min(1,(now-t0)/d),v=Math.round(to*(1-Math.pow(1-p,3)));el.textContent=v.toLocaleString('en-GB')+suf;if(p<1)requestAnimationFrame(step)})(t0)}
document.querySelectorAll('main .panel,main .kpis,main .grid3,main h2,main .lifeline,main .vtl').forEach((el,i)=>{if(i>3&&io){el.classList.add('reveal');io.observe(el)}else if(io){io.observe(el)}});
// language
const lss=[...document.querySelectorAll('[data-langsel]')];const setL=v=>{document.documentElement.dataset.lang=v;lss.forEach(x=>x.value=v);try{localStorage.setItem('nlc_lang',v)}catch(e){}};lss.forEach(x=>{x.value=document.documentElement.dataset.lang||'en';x.onchange=()=>setL(x.value)});document.querySelectorAll('[data-setlang]').forEach(b=>b.onclick=()=>setL(b.dataset.setlang));
// glossary tooltips
let tip=null;function hide(){if(tip){tip.remove();tip=null}}
document.addEventListener('click',ev=>{const a=ev.target.closest('abbr.gt');hide();if(!a)return;ev.preventDefault();tip=document.createElement('div');tip.className='gtip';tip.textContent=a.dataset.d||'';document.body.appendChild(tip);const r=a.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(r.left+scrollX,innerWidth-360))+'px';tip.style.top=(r.bottom+scrollY+6)+'px'});
document.addEventListener('mouseover',ev=>{const a=ev.target.closest('abbr.gt');if(a&&!tip){a.title=a.dataset.d||''}});
// sortable tables
document.querySelectorAll('table.sortable').forEach(tb=>{tb.querySelectorAll('th').forEach((th,ci)=>th.onclick=()=>{const body=tb.tBodies[0],rows=[...body.rows],asc=!th.classList.contains('asc');tb.querySelectorAll('th').forEach(x=>x.classList.remove('asc','desc'));th.classList.add(asc?'asc':'desc');
const key=r=>{const t=r.cells[ci]?.innerText.trim()||'';const n=parseFloat(t.replace(/[,–]/g,''));return isNaN(n)?t.toLowerCase():n};rows.sort((a,b)=>{const x=key(a),y=key(b);return (x>y?1:x<y?-1:0)*(asc?1:-1)});rows.forEach(r=>body.appendChild(r))})});
})();
</script>"""


# ---------------- interactive: report a mistake, follow a law ----------------
CSS5 = """
.modal{position:fixed;inset:0;z-index:60;background:rgba(5,8,7,.55);display:grid;place-items:center;padding:16px;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);animation:fadeup .25s var(--ease)}
.modal>form{width:min(460px,100%);background:var(--glass2);border:1px solid var(--edge2);border-radius:18px;box-shadow:var(--sh2);padding:20px 22px;-webkit-backdrop-filter:blur(24px);backdrop-filter:blur(24px)}
.modal h3{font-size:18px;margin:0 0 4px}.modal p{font-size:13.5px;color:var(--ink2);margin:0 0 12px}
.modal textarea,.modal input[type=email]{width:100%;font:14.5px var(--sans);padding:11px 12px;border-radius:11px;border:1px solid var(--edge2);background:var(--panel);color:var(--ink);margin-bottom:10px}
.modal .row{display:flex;gap:8px;justify-content:flex-end}.modal .hp{position:absolute;left:-5000px}.modal .msg{font-size:13.5px;margin:8px 0 0}
.linkbtn{background:none;border:0;padding:0;color:var(--mut);font:12.5px var(--sans);cursor:pointer;text-decoration:underline;text-underline-offset:3px}.linkbtn:hover{color:var(--ink)}
.askbox{max-width:860px}.askbox textarea{width:100%;min-height:96px;font:16px/1.5 var(--sans);padding:14px 16px;border-radius:14px;border:1px solid var(--edge2);background:var(--glass);color:var(--ink);resize:vertical}
.answer{font-size:15.5px;line-height:1.7;color:var(--ink);margin-top:18px}.answer p{margin:0 0 12px}.answer ul{margin:0 0 12px;padding-left:20px}
.answer sup a{font:600 11px var(--sans);color:var(--acc)!important;background:var(--acc2);border-radius:5px;padding:1px 5px;text-decoration:none!important;margin:0 1px}
.srcs{margin-top:16px}.src{display:flex;gap:10px;align-items:flex-start;padding:10px 0;border-bottom:1px solid var(--edge)}.src b{font:600 12px var(--sans);color:var(--acc);background:var(--acc2);border-radius:6px;padding:2px 7px}
.src .meta a{color:var(--red)!important}
.typing::after{content:"▍";animation:blink 1s steps(1) infinite;color:var(--acc)}@keyframes blink{50%{opacity:0}}
.snip{margin-top:8px;font-family:"Newsreader",Georgia,serif;font-size:14.5px;line-height:1.5;color:var(--ink2);background:var(--soft);border-radius:8px;padding:8px 11px}.snip mark{background:color-mix(in srgb,var(--acc) 22%,transparent);color:var(--ink);border-radius:3px;padding:0 2px}.item .meta a.pill{color:var(--ink2)!important}
.heat{display:grid;grid-template-columns:minmax(80px,1.2fr) repeat(4,minmax(0,1fr));gap:6px;margin:12px 0}.heat>div{padding:10px 8px;border-radius:10px;font-size:13px;color:var(--ink2);display:flex;align-items:center}.heat .hx{font-size:11.5px;color:var(--mut)}.heat .hc{justify-content:center;text-align:center;font-weight:600;color:var(--ink)}.heat .hv{justify-content:center;font:600 20px var(--sans);color:var(--ink);background:color-mix(in srgb,var(--acc) calc(var(--a)*100%),transparent)}@media(max-width:560px){.heat{gap:4px}.heat>div{padding:8px 4px;font-size:11.5px}.heat .hv{font-size:16px}}table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch}
@media(max-width:900px){.tright{display:flex!important}.tright>*:not(.langpick){display:none!important}.langpick{height:34px;padding:0 4px 0 9px}.langsel{font-size:12.5px;max-width:84px}}.lseg{display:flex;flex-wrap:wrap;gap:6px;margin-left:auto}.plain .ph{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:8px}.lseg button{font:500 12.5px var(--sans);padding:5px 11px;border-radius:999px;border:1px solid var(--line2);background:transparent;color:var(--ink2);cursor:pointer}html[data-lang="en"] .lseg button[data-setlang="en"],html[data-lang="pcm"] .lseg button[data-setlang="pcm"],html[data-lang="ha"] .lseg button[data-setlang="ha"],html[data-lang="yo"] .lseg button[data-setlang="yo"],html[data-lang="ig"] .lseg button[data-setlang="ig"]{background:var(--acc);border-color:var(--acc);color:#04130b}
.amn{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px;margin:0 0 8px}.orig{margin-top:10px}.orig summary{cursor:pointer;font-size:13.5px;color:var(--ink2)}.orig .statute{opacity:.8;margin-top:8px}
.glance{grid-template-columns:repeat(4,1fr);margin:14px 0}@media(max-width:700px){.glance{grid-template-columns:1fr 1fr}}.cmapwrap{padding:14px}.cmap{width:100%;height:auto;display:block}.cmap text{font:500 12.5px var(--sans);fill:var(--ink2)}.cmap .cn:hover text{fill:var(--ink)}.cmap .cn circle{stroke:var(--bg);stroke-width:3}.cmap .cmid circle{fill:var(--acc2);stroke:var(--acc);stroke-width:1.5}.cmap .cmid text{font:600 13.5px var(--sans);fill:var(--ink)}.cmap .cmid .cy{font-weight:400;fill:var(--mut)}.cleg{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--ink2);margin:8px 2px}.cleg i,.cl i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}.cmap-m{display:none;width:100%;height:auto}.cmap-m text{font:500 13px var(--sans);fill:var(--ink)}.cmap-m .cy{font:400 11.5px var(--sans);fill:var(--mut)}.cmap-m .cmid rect{fill:var(--acc2);stroke:var(--acc);stroke-width:1.2}.cmap-m .cmid text{font-weight:600}@media(max-width:700px){.cmap{display:none}.cmap-m{display:block}.cleg{display:none}}
.mbar .mlang{margin-left:auto;margin-right:8px;height:34px;padding:0 2px 0 9px}.mbar .mlang .langsel{font-size:12.5px;height:32px;max-width:78px}.mbar .mlang svg{width:16px;height:16px}@media(max-width:700px){.kpis.glance{display:grid!important;grid-template-columns:1fr 1fr!important;overflow:visible}}
.simsearch{position:relative}.simres{display:flex;flex-direction:column;gap:2px;margin-top:6px;max-height:340px;overflow:auto}.simres button{text-align:left;padding:10px 12px;border-radius:10px;border:0;background:var(--soft);color:var(--ink);font:14.5px var(--sans);cursor:pointer}.simres button:hover{background:var(--acc2)}
"""

INTERACT_JS = """<script>
(function(){
function modal(html,onsubmit){const m=document.createElement('div');m.className='modal';m.innerHTML='<form>'+html+'</form>';document.body.appendChild(m);
const f=m.querySelector('form');m.onclick=e=>{if(e.target===m)m.remove()};f.querySelector('[data-close]').onclick=()=>m.remove();
f.onsubmit=async e=>{e.preventDefault();const out=f.querySelector('.msg');const btn=f.querySelector('[type=submit]');btn.disabled=true;out.textContent='Sending…';
try{const r=await onsubmit(Object.fromEntries(new FormData(f)));out.textContent=r;btn.style.display='none';f.querySelector('[data-close]').textContent='Close'}catch(err){out.textContent=err.message||'Something went wrong.';btn.disabled=false}};setTimeout(()=>f.querySelector('textarea,input[type=email]')?.focus(),50)}
async function post(u,b){const r=await fetch(u,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b)});const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||'Something went wrong.');return j}
document.addEventListener('click',e=>{const rb=e.target.closest('[data-report]');if(rb){e.preventDefault();
modal('<h3>Report a mistake</h3><p>Tell us what is wrong: a misread provision, a wrong citation, an outdated text. Reports are reviewed before anything changes.</p><textarea name="message" required placeholder="What is wrong, and how do you know?"></textarea><input type="email" name="email" placeholder="Email, if you want a reply (optional)"><input class="hp" name="website" tabindex="-1" autocomplete="off"><div class="row"><button type="button" class="btn ghost" data-close>Cancel</button><button type="submit" class="btn">Send</button></div><p class="msg"></p>',
async v=>{await post('/api/report',{...v,page:location.pathname,kind:rb.dataset.report,target:rb.dataset.target||''});return 'Thank you. We will look at it.'})}
const fb=e.target.closest('[data-follow]');if(fb){e.preventDefault();
modal('<h3>Follow '+(fb.dataset.section?'this section':'this law')+'</h3><p>Get an email when it is amended, challenged, flagged or in the news. No account, no spam; unsubscribe in one click.</p><input type="email" name="email" required placeholder="you@example.com"><input class="hp" name="website" tabindex="-1" autocomplete="off"><div class="row"><button type="button" class="btn ghost" data-close>Cancel</button><button type="submit" class="btn">Follow</button></div><p class="msg"></p>',
async v=>{const j=await post('/api/follow',{...v,law:fb.dataset.follow,section:fb.dataset.section||'',title:fb.dataset.title||''});return j.confirmed?'Done. You are following it.':'Check your inbox to confirm.'})}});
})();
</script>"""
