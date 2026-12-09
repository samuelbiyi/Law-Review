# AGENTS.md — how any session resumes this project

Read in this order: `MASTER_PLAN.md` → `TASK_BOARD.md` → `BLOCKERS.md` → `data/run_log.txt` (last GitHub Actions run).

## Operating rules
- Build in slices. When a slice is finished, go straight on to the next one; do not deploy between slices (owner instruction, 8 Dec 2026). Commit and push each slice.
- Each session takes the next unblocked tasks from TASK_BOARD.md, ships them and updates TASK_BOARD.md, CHANGELOG.md and BLOCKERS.md before ending.
- Budget: Anthropic API spend is capped at **$100/month** (`data/spend.json`, enforced in `pipeline/review.py`). Never raise the cap without the owner's say-so.
- Never fabricate records, counts, cases, news or progress. Empty states are honest: "Not yet verified", never "No law exists".
- AI review is never described as human or legal review. Status labels are fixed (see SCORING_METHODOLOGY.md).
- Primary wording of laws is never replaced with generated text. Summaries sit beside it. Current (as amended) wording is assembled only from the principal and amending Acts' own words (pipeline/consolidate.py verifies this) and the original wording is kept.
- A law's issues are analysed only once it is confirmed in force (pipeline/status.py, common.workable). Findings on laws confirmed repealed, replaced or spent are not shown.
- British English. Plain wording. No marketing phrases.
- Copy: never use "corpus" or stock AI wording (insights, unlock, leverage, seamless, robust, empower, harness, cutting-edge); say "the laws we hold" and similar plain words.
- Design: serious and premium. Default dark; glass surfaces, soft shadows and quiet motion are wanted (owner, 9 Dec 2026). Keep colour to the #007345 green family; no bright "crypto dashboard" colours or loud glows (see DESIGN_SYSTEM.md). No coloured left-border bars or side stripes on cards, quotes or alerts (owner dislikes them); use tint, pill or icon instead.
- Copy: no pedantic process notes or "to confirm" labels in public copy. Don't state what users expect anyway ("checked section by section", "each on its own page", "click to filter", "added on each run"); say what's useful and stop.

## Layout
- `pipeline/` Python: fetch → parse → checks → review → build_site.
- `data/` corpus (JSON per law), findings, registry, spend, run log. Committed by the Action.
- `.github/workflows/audit.yml` weekly run (Monday 02:17 UTC); the first backfill chains runs back to back until judgments and known-law texts are exhausted (max 12 in a row) and deploy to Netlify site `nigerialawcheck`.
- `site/` generated, never committed.

## Environment notes
- Claude's own workspace cannot reach Nigerian sites; all fetching runs in GitHub Actions. Read `data/run_log.txt` to debug.
- Deploy manually from a session with the Netlify connector (deploy-site → npx @netlify/mcp) when no Action run is due.
