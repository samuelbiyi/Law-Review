# Nigeria Law Check (nigerialawcheck.com)

Section-by-section audit of Nigerian federal legislation for drafting defects, outdated provisions and powers open to abuse.

## Pipeline

| Step | Script | What it does |
|---|---|---|
| Seed | `pipeline/seed_lfn.py <clone>` | Imports LFN 2004 text from github.com/mykeels/nigerian-laws (already run; data committed) |
| Fetch | `pipeline/fetch_plac.py` | Adds post-2002 Acts from PLAC's official PDFs, OCRs scans, marks superseded versions |
| CPI | `pipeline/fetch_cpi.py` | World Bank CPI for inflation-adjusting old fines |
| Detect | `pipeline/checks.py` | Rule-based checks on every section → `data/findings.json` (status `candidate`) |
| Review | `pipeline/review.py` | Reader 1 (Sonnet) writes or rejects each finding; Reader 2 (Opus) re-checks. Batch API, resumable |
| Build | `pipeline/build_site.py` | Static site in `site/` |

`.github/workflows/audit.yml` runs all of it daily and deploys to Netlify.

## Secrets (Settings → Secrets and variables → Actions)

- `LAWREVIEW_API_KEY`: Anthropic key for model review. Without it the site publishes detected issues only.
- `NETLIFY_AUTH_TOKEN`: deployment to Netlify site nigerialawcheck (site ID is in the workflow). Without them the built site is kept as a workflow artifact.

## Spend control

`REVIEW_LIMIT` (default 400) caps how many new findings go to Reader 1 per run, most urgent first. A low-credit error stops the run cleanly and the next run resumes.
