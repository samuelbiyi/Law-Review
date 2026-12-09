"""Search, link previews and AI discoverability: icons, Open Graph images, canonical links, structured data,
sitemaps, robots.txt (AI crawlers welcome), llms.txt and caching headers. Called at the end of build_site."""
import os, re, json, textwrap
from datetime import date
from html import escape as e
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from design import MARK_PATH, ICON_APP

BASE = os.environ.get("SITE_URL", "https://nigerialawcheck.com").rstrip("/")
NAME = "Nigeria Law Check"
FONT = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "geist-og.ttf"
GREEN, BG, INK, MUT = (0, 115, 69), (10, 13, 12), (236, 239, 233), (140, 150, 144)
TAGLINE = "Every Nigerian law, checked section by section for what is broken, outdated or open to abuse."


def font(size, weight=600):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def mark(size):
    """The block logo drawn at any size (supersampled for clean edges)."""
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 10 / 48), fill=GREEN + (255,))
    pts = [tuple(map(float, p.split())) for p in re.findall(r"([\d.]+ [\d.]+)", MARK_PATH)]
    k = s / 48
    d.polygon([((x * .95 - 1.6) * k, (y * .95 + 3.2) * k) for x, y in pts], fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)


def icons(site):
    site = Path(site)
    (site / "favicon.svg").write_text(ICON_APP)
    mark(32).save(site / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    mark(64).save(site / "favicon-64.png")
    # Apple and Android icons: full-bleed square (the OS rounds the corners)
    for n in (180, 192, 512):
        full = Image.new("RGBA", (n, n), GREEN + (255,))
        m = mark(n)
        full.alpha_composite(m)
        full.convert("RGB").save(site / ("apple-touch-icon.png" if n == 180 else f"icon-{n}.png"))
    (site / "site.webmanifest").write_text(json.dumps({"name": NAME, "short_name": "Law Check", "start_url": "/", "display": "standalone",
        "background_color": "#0a0d0c", "theme_color": "#0a0d0c", "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}))


_BGCACHE = {}


def _bg():
    if "bg" not in _BGCACHE:
        im = Image.new("RGB", (1200, 630), BG)
        glow = Image.new("RGB", (1200, 630), BG)
        d = ImageDraw.Draw(glow)
        d.ellipse([-260, -360, 700, 380], fill=(10, 62, 40))
        d.ellipse([820, 380, 1500, 980], fill=(9, 36, 26))
        im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)
        d = ImageDraw.Draw(im)
        for x in range(0, 1200, 24):
            for y in range(0, 630, 24):
                d.point((x, y), fill=(28, 36, 32))
        _BGCACHE["bg"] = im
    return _BGCACHE["bg"].copy()


def og_card(path, title, kicker="", foot=""):
    """1200x630 link-preview image: logo, wordmark, kicker, title, footer line."""
    im = _bg()
    d = ImageDraw.Draw(im)
    im.paste(mark(64), (72, 64), mark(64))
    f = font(34, 640)
    x = 152
    for part, col in (("nigeria", INK), ("law", (63, 191, 135)), ("check", INK)):
        d.text((x, 76), part, font=f, fill=col)
        x += d.textlength(part, font=f) - 1
    if kicker:
        d.text((72, 196), kicker.upper()[:60], font=font(22, 560), fill=(63, 191, 135))
    size = 68 if len(title) < 50 else 58 if len(title) < 90 else 48
    lines = textwrap.wrap(title, width=int(1050 / (size * 0.5)))[:4]
    y = 236
    for ln in lines:
        d.text((70, y), ln, font=font(size, 650), fill=INK)
        y += int(size * 1.12)
    d.line([(72, 548), (1128, 548)], fill=(34, 44, 39), width=2)
    d.text((72, 566), (foot or TAGLINE)[:110], font=font(24, 450), fill=MUT)
    d.text((1128 - d.textlength(BASE.split("//")[1], font=font(24, 500)), 566), BASE.split("//")[1], font=font(24, 500), fill=MUT)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=84, optimize=True, progressive=True)


def og_for(rel):
    """Which preview image a page uses."""
    m = re.match(r"laws/([^/]+?)(?:\.html|/.*)$", rel)
    if m:
        return f"og/laws/{m.group(1)}.jpg"
    m = re.match(r"(issues|compliance|regulators)/([^/]+)\.html$", rel)
    if m and m.group(2) != "index":
        return f"og/{m.group(1)}/{m.group(2)}.jpg"
    return "og/default.jpg"


def finish(site, og_targets):
    """og_targets: {rel_jpg: (title, kicker, foot)}. Writes images, fills SEO tags in every page, sitemaps, robots, llms.txt."""
    site = Path(site)
    icons(site)
    og_card(site / "og" / "default.jpg", "The state of Nigerian law", "Nigeria Law Check", TAGLINE)
    for rel, (t, k, f) in og_targets.items():
        p = site / rel
        if not p.exists():
            og_card(p, t, k, f)
    urls = []
    for p in sorted(site.rglob("*.html")):
        rel = p.relative_to(site).as_posix()
        url = f"{BASE}/{'' if rel == 'index.html' else rel}"
        html = p.read_text()
        if "<!--SEO-->" not in html:
            continue
        img = og_for(rel)
        if not (site / img).exists():
            img = "og/default.jpg"
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).replace(f" · {NAME}", "")
        desc = (re.search(r'<meta name="description" content="(.*?)">', html, re.S) or [None, ""])[1]
        tags = (f'<link rel="canonical" href="{url}"><meta property="og:type" content="{"article" if rel.startswith(("laws/", "findings/")) else "website"}">'
                f'<meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">'
                f'<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                f'<meta property="og:image:alt" content="{title}"><meta property="og:locale" content="en_GB"><meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="{BASE}/{img}">')
        p.write_text(html.replace("<!--SEO-->", tags, 1))
        if not rel.startswith(("sim/",)):
            urls.append((url, 0.9 if rel.count("/") == 0 else 0.7 if rel.startswith(("laws/", "issues/")) and rel.count("/") == 1 else 0.5))
    today = date.today().isoformat()
    chunks = [urls[i:i + 40000] for i in range(0, len(urls), 40000)]
    for i, ch in enumerate(chunks, 1):
        (site / f"sitemap-{i}.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{e(u)}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>" for u, pr in ch) + "</urlset>")
    (site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<sitemap><loc>{BASE}/sitemap-{i}.xml</loc><lastmod>{today}</lastmod></sitemap>" for i in range(1, len(chunks) + 1)) + "</sitemapindex>")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "anthropic-ai", "PerplexityBot", "Perplexity-User",
            "Google-Extended", "Googlebot", "Bingbot", "Applebot", "Applebot-Extended", "CCBot", "DuckAssistBot", "meta-externalagent", "cohere-ai", "YouBot"]
    (site / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + "User-agent: *\nAllow: /\nDisallow: /sim/\n\n"
                                     + f"Sitemap: {BASE}/sitemap.xml\n")
    (site / "_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/og/*
  Cache-Control: public, max-age=604800
/*.png
  Cache-Control: public, max-age=604800
/app.js
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400
/style.css
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400
/*.json
  Cache-Control: public, max-age=3600
""")
    return len(urls)


def llms_txt(site, reg, laws_count, prov_count, issues, top_laws, issue_types):
    """A plain map of the site for AI assistants (llmstxt.org format)."""
    lines = [f"# {NAME}", "", f"> {TAGLINE} Independent analysis of Nigerian legislation: the text of {laws_count:,} laws and {prov_count:,} provisions, "
             f"{issues:,} issues found (vague offences, powers without warrants, outdated penalties, conflicts between laws and more), suggested amendments, "
             "how laws are used in the news and courts, and what each law requires of businesses. AI-assisted; not legal advice. The linked official source is authoritative.", "",
             "Each law has a page at /laws/<id>.html with a plain-English summary, findings, obligations and history; the full text is at /laws/<id>/text.html; "
             "each section has its own page at /laws/<id>/<section>.html. Findings explain the problem, quote the text and propose a fix.", "",
             "## Start here", f"- [Overview]({BASE}/): the state of Nigerian law in figures", f"- [Issues]({BASE}/issues/index.html): every kind of defect and the laws that have it",
             f"- [Explore laws]({BASE}/laws/index.html): all laws by jurisdiction and subject", f"- [News and alerts]({BASE}/news.html): how laws are being used, with assessments",
             f"- [Compliance burden]({BASE}/compliance/index.html): what the law requires of companies, banks, employers and others",
             f"- [Regulators' rules]({BASE}/regulators/index.html): circulars and regulations from the CBN, SEC, NCC, NDPC and others",
             f"- [Glossary]({BASE}/glossary.html): legal terms explained in English, Pidgin, Hausa, Yoruba and Igbo",
             f"- [Methodology]({BASE}/method.html): how findings are made and how sure we are", "", "## Issue types"]
    lines += [f"- [{t}]({BASE}/issues/{c}.html)" for c, t in issue_types]
    lines += ["", "## Most important laws"] + [f"- [{reg[l]['title']}]({BASE}/laws/{l}.html)" for l in top_laws]
    lines += ["", "## Optional", f"- [Sitemap]({BASE}/sitemap.xml)", f"- [Search index]({BASE}/search.json): titles and URLs of laws, sections, findings and institutions"]
    (Path(site) / "llms.txt").write_text("\n".join(lines) + "\n")
