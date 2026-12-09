"""Post-build checks: broken internal links, pages, empty provisions, search index size. Writes QUALITY_REPORT.md."""
import re, collections
from datetime import date
from pathlib import Path
from common import ROOT, SITE

bad = collections.Counter()
pages = list(SITE.rglob("*.html"))
for f in pages:
    for h in re.findall(r'href="([^"#?]+)', f.read_text()):
        if h.startswith(("http", "mailto:", "data:", "javascript:")) or "${" in h:
            continue
        t = (SITE / h.lstrip("/")) if h.startswith("/") else (f.parent / h)
        if not t.resolve().exists():
            bad[h] += 1
empty = sum(1 for f in (SITE / "laws").rglob("*.html") if "No text captured" in f.read_text())
idx = (SITE / "search.json").stat().st_size // 1024
rep = f"""# QUALITY_REPORT

Generated {date.today()} by pipeline/qa.py after each build.

| Check | Result |
|---|---|
| Pages built | {len(pages):,} |
| Broken internal links | {sum(bad.values())} |
| Provision pages with no captured text | {empty} |
| Search index size | {idx} KB |

Not yet automated: accessibility audit (WCAG 2.2 AA), legal accuracy benchmark, finding precision on a hand-labelled set, mobile performance budget.
"""
(ROOT / "QUALITY_REPORT.md").write_text(rep)
print(rep)
