# CHANGELOG

## 2026-12-09 · First full run
- Run #3 completed and deployed: 832 laws (500 → 832): +67 post-2002 Acts (incl. ACJA 2015, Evidence Act 2011, Police Act 2020, Cybercrimes 2015, Electoral Act 2022, PIA 2021, Terrorism 2022, FCCPA 2018), +71 LFN Acts from PLAC, 10 empty texts filled, the Constitution (482 sections), +193 texts from FAOLEX incl. first state laws. Inventory: 900 known titles, 621 held.
- AI review: 100 findings read for $0.77 (37 rejected, 16 written up).
- Failures: NigeriaLII 403 (0 judgments), Lagos MoJ 500, 8 PLAC links 404, Fifth Alteration Acts collided on one title.
- Fixes: unique IDs for same-titled Acts; review limit raised to 1,000 per run (cost far below the cap).
- Wordmark: option 4, "nigerialawcheck" in Geist with "law" in green.

## 2026-12-09 · Logo and primary green
- New logo: N-check monogram in an open frame; white-on-green app icon and favicon.
- Primary green #007345 used throughout, with a matching chart ramp.

## 2026-12-09 · Mobile
- Dedicated mobile experience: app bar, bottom tab bar, More sheet, full-screen search, swipeable figure and tool rows, floating section navigation on provision pages.

## 2026-12-09 · Green
- Palette and logo moved from navy to a deep Nigerian green (#0e4a33) with a matching green chart ramp.

## 2026-12-09 · Fines, logo, charts
- Fines judged in today's money against the minimum wage: too low to deter, or possibly disproportionate for individuals, each with a written explanation.
- New logo: navy monogram seal with a serif N, and an uppercase letter-spaced wordmark in Cormorant Garamond.
- Charts use one navy colour ramp; headline-figure dots unified.

## 2026-12-09 · Judgement and type
- Checks now judge context: characteristics (death penalty, good-faith immunity, reasonable-suspicion arrest, arrestable-offence classes, lawful-excuse burdens, pre-action notice) are recorded but not counted as issues; short limitation periods and immunity without good faith are issues; administrative discretion ignored; settled legal terms dropped from the vague-word list; inflation thresholds set by era. Issues fell from 2,132 to 600.
- Reviewer prompt asks for comparison with the Constitution and comparable common-law systems.
- Type: Instrument Serif for headings and figures, Geist for the interface, Newsreader for the wording of laws.

## 2026-12-09 · Design v2
- Full redesign after owner feedback: self-hosted Inter and Source Serif, new mark and favicon, search-first homepage, entry and tool cards with line icons, varied plain-English finding headlines, status dots instead of uppercase pills, soft statute panels, pill tabs.

## 2026-12-08 · QA
- pipeline/qa.py runs after every build: 21,523 pages, 0 broken internal links; writes QUALITY_REPORT.md.

## 2026-12-08 · Corpus slice
- FAOLEX listing (via UNEP LEAP) added to the master inventory; texts for known-but-missing laws downloaded 150 per run, state laws first; jurisdiction inferred from titles (Acts and Decrees federal, Laws and Edicts state).
- Jurisdiction pages and per-state counts on the coverage page.
- PLAC LFN compendium fetcher (69 index pages): fills empty seed texts, adds missing LFN Acts, links PLAC as a source.
- Constitution of 1999 with the First to Fifth Alterations (PLAC edition, FAOLEX fallback); references to "the Constitution" linked in the graph.
- Lagos State Ministry of Justice official documents fetcher; laws now carry a jurisdiction.
- Master inventory from independent listings (corpus, PLAC compendium, PLAC Acts, NigeriaLII), shown on the coverage page as known vs acquired, with the not-yet-acquired list.

## 2026-12-08 · Slices 7–8 (partial)
- Legislative Impact Simulator v1 (/reform/simulator.html): pick an Act and section, repeal, renumber or rewrite; lists direct consequences, dependencies, conflicts and matters for interpretation from the graph, re-scans new wording, downloadable impact assessment. Runs in the browser; no API spend.
- State inventory for 36 states and the FCT on the coverage page, all marked Not yet verified; comparison topics listed.
- Bills tracker not built: no confirmed machine-readable source yet (T022).

## 2026-12-08 · Slice 6
- News fetcher (Google News RSS and GDELT): headline, publisher, date and link only; a headline must name the Act to be linked; priority laws every run plus a rotation through the rest; keyword classes (enforcement, judicial, constitutional, reform, misuse).
- Law in the news page, homepage section and a news tab on every law page.

## 2026-12-08 · Slice 5
- Judgments fetcher for NigeriaLII (Supreme Court and Court of Appeal), up to 300 new per run, resumable; stores metadata and references only. Links judgments to Acts and sections by citation text; flags possible constitutional challenges by wording.
- Law in Practice v1: Cases & Enforcement page (most-cited Acts, judgments by year, possible challenges), a page per judgment, and judgments on law, provision and finding pages, always shown as observed minimum counts.

## 2026-12-08 · Slice 4
- Legal Time Machine v1 (versions.py): per-Act timeline (commencement, 2004 consolidation, amendments, replacement); amending instructions linked to the provisions they change (40 so far); site-wide research date stored in the browser, with a banner on every provision page saying whether the wording shown applied in that year; Time Machine page with counts for any year. No consolidated wording is inferred.

## 2026-12-08 · Slice 2
- Knowledge graph v1 (graph.py): 3,769 internal cross-references, 902 links between Acts, 2,434 defined-term uses; shown on provision pages (Referred to by, Other laws, Terms defined, Defined terms used) and law pages (Related laws).
- Discretion & Safeguards Index v1 (powers.py): 178 statutory powers with exact wording, trigger type and in-provision safeguards; breadth-vs-safeguards grid; list of search, seizure and arrest powers without prior court approval; institution profiles. Rule-based, recall low; AI-assisted extraction planned (T013b).
- Graph and powers added to the daily Action.

## 2026-12-08 · Slice 1
- Project control files (AGENTS, MASTER_PLAN, TASK_BOARD, BLOCKERS, DECISIONS, SOURCE_REGISTRY, SCORING_METHODOLOGY, DESIGN_SYSTEM); mandate stored in docs/MANDATE.md.
- $70/month pipeline spend cap (of $100 total) enforced in review.py with spend log data/spend.json; Reader 2 on Sonnet, Opus only for escalated rights findings.
- Status labels per mandate §25: "verified" replaced by "Machine cross-checked"; human review never set by pipeline.
- New design system and information architecture; a page for each of 22,837 provisions with in-text links between sections and copyable citations; findings grouped by law and issue; subject browsing (rule-based); coverage page; honest empty states for features in build.
- Criminal Code and Penal Code sections cited as "s. N (Code)".

## 2026-12-08 · Slice 0
- Pipeline, seed corpus of 500 federal Acts, rule checks, two-reader batch review, daily GitHub Action, Netlify site.

## 2026-12-09 — Parser, full reading, more sources, open-web news
- Parser rebuilt: picks the true run of section headings (not the arrangement of sections), copes with one-word-per-line PDFs, marginal notes and lost section numbers. On the PLAC texts, sections with real text rose from 1,738 to 2,613 (Cybercrimes Act now 59 sections; ACJA 180; PIA 172). `pipeline/reparse.py` re-splits every law each run and keeps the better result; it also merges duplicate records and applies known repeals (`data/known_repeals.json`).
- Full reading (`pipeline/deep.py`): priority laws are read whole by Reader 1 with a constitutional-lawyer brief; every issue must quote the text or it is dropped; results go to Reader 2. About 1,000 passages, roughly $17 in total, within the monthly cap.
- New sources (`pipeline/fetch_repos.py`): priority Acts list (CAMA 2020, the four 2025 tax Acts, ISA 2025, CBN Act 2007, NHIA 2022, VAPP 2015), National Repository of Nigeria (National Library) and the Nigeria Governors' Forum repository.
- News rewritten: Google News, Bing News, GDELT and the search feeds of 17 Nigerian publishers, searched under common names (e.g. "Cybercrimes Act", "ACJA"); year-by-year history back to 2008; saves as it goes and stops before its time limit (the old step timed out and saved nothing).


## 2026-12-09 (2) — Issues, conflicts, repercussions, full text, design v4
- Issues: an index of every issue type with the number of laws affected; each issue page lists every law and provision with it. Homepage and Findings lead with issues instead of hand-picked clusters.
- Reform priority now includes public attention: news volume over six years, reports of arrests, charges, misuse or court action, reports naming the section, and judgments citing it (up to +2.5 points).
- Conflicts between laws (`pipeline/conflicts.py`): sections of different laws sharing uncommon phrases are read together; contradictions, clashing authorities, double regulation and inconsistent definitions are reported with which law likely prevails. Both quotes must be found in the texts.
- New issue types in the full reading: gender bias, discrimination, clashing authorities, competence under the legislative lists, open-ended delegation, retrospective effect, treaty obligations. Mechanical check for gendered provisions.
- Impact Simulator: legal repercussions, good and bad, of repealing or amending each important provision (`pipeline/impact.py`), also shown on provision pages.
- Full text reader for every law with section finder, print, and the original PDF where the source is a PDF.
- Design v4: default dark, glass, depth, duotone icons, motion, clickable charts, designed timelines, rebuilt Time Machine (year slider over a histogram of laws, play-through, lists by year).

- News & alerts (`pipeline/news_review.py`): reports of arrests, charges, rulings and regulators' actions are read beside the provision and its known issues; each gets an assessment (appropriately applied, questionable, problematic, not enough to judge), the flaws in play, rights at stake and practical points for someone affected. Reports are read, not stored. RSS feed at /alerts.xml. Problem passages are now highlighted in the law text.
- Suggested changes (`pipeline/fixes.py`): every issue that passes the first reading gets a drafted fix (amend, delete, insert a safeguard, repeal or rely on another law) shown as tracked changes against the provision and as clean text, with consequential changes to other laws and the basis: Constitution and Nigerian law, court decisions, other jurisdictions and international standards. Tracked changes must match the provision's words or they are dropped.
- Plain words: every law and section summarised in English, Nigerian Pidgin, Hausa, Yorùbá and Igbo (fast model), with a language picker; summaries sit beside the original wording.
- Glossary page: general legal terms explained in five languages and every term the Acts define; dotted terms in law text show their meaning on hover or tap.
- Citation checks: laws and cases cited in suggested changes are checked against the laws and judgments we hold and marked verified, section not found, or not yet verified.
- Compliance burden: obligations each law places on companies, banks, fintechs, employers, data handlers, telecoms and others, with frequency, penalties and regulators; a page per type of entity with filters and CSV download, a burden score per law and a "What this law requires" section on law pages.
- Pricing table corrected to current list prices (Sonnet $2/$10, Opus $4/$20, Haiku $0.10/$0.50 per M tokens).
- Regulators' rules (`pipeline/fetch_regulators.py`): circulars, regulations, guidelines, frameworks and notices crawled from the official websites of the CBN, SEC, NDPC, NCC, PenCom, NAICOM, NRS (FIRS), FCCPC and NITDA. Each instrument is parsed, summarised, mapped for obligations and read for issues, including rules that go beyond the powers in their Act (new issue type). New Regulators' rules section with a page per regulator; compliance tables show whether a duty comes from an Act or a regulator's instrument.
- Link previews and search: favicon set (ico, svg, Apple and Android icons, web manifest), a designed preview image for every law, issue, compliance and regulator page, Open Graph and Twitter tags, canonical links on nigerialawcheck.com, structured data (Legislation, Article, Dataset, Organization, WebSite search, breadcrumbs), sitemaps, robots.txt that welcomes AI and search crawlers, llms.txt, caching headers, and shared scripts moved into one cached app.js.
- Netlify backend: Netlify Database (Postgres) provisioned and synced by the pipeline (`sync_db.py`); Netlify Functions for Ask the Law (`/api/ask`: full-text retrieval over every section, streamed answer with numbered citations, monthly cap ASK_MONTHLY_USD=30 and per-visitor limits), Report a mistake (`/api/report`) on findings, alerts, answers and provisions, and Follow a law or section (`/api/follow`, `/api/confirm`) with double opt-in and one-click unsubscribe. Weekly digest emails (`notify.py`) via Resend once a sending domain and key are set.
