"""Design system v2: clean, quiet, search-first. See DESIGN_SYSTEM.md."""

LOGO = """<svg class="mark" viewBox="0 0 28 28" aria-hidden="true"><rect width="28" height="28" rx="7" fill="var(--acc)"/><path d="M8 14.5l4 4 8-9" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

ICON = {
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
