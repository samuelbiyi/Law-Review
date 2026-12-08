# CHANGELOG

## 2026-12-08 · Slice 1
- Project control files (AGENTS, MASTER_PLAN, TASK_BOARD, BLOCKERS, DECISIONS, SOURCE_REGISTRY, SCORING_METHODOLOGY, DESIGN_SYSTEM); mandate stored in docs/MANDATE.md.
- $70/month pipeline spend cap (of $100 total) enforced in review.py with spend log data/spend.json; Reader 2 on Sonnet, Opus only for escalated rights findings.
- Status labels per mandate §25: "verified" replaced by "Machine cross-checked"; human review never set by pipeline.
- New design system and information architecture; a page for each of 22,837 provisions with in-text links between sections and copyable citations; findings grouped by law and issue; subject browsing (rule-based); coverage page; honest empty states for features in build.
- Criminal Code and Penal Code sections cited as "s. N (Code)".

## 2026-12-08 · Slice 0
- Pipeline, seed corpus of 500 federal Acts, rule checks, two-reader batch review, daily GitHub Action, Netlify site.
