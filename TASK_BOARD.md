# TASK_BOARD

Status: todo · doing · done · blocked. Owner = workstream (see mandate §3).

| ID | Task | Owner | Deps | Acceptance | Status | Files |
|---|---|---|---|---|---|---|
| T001 | Seed federal corpus from LFN dataset | Federal research | – | ≥450 Acts parsed to sections | done (500 Acts, 22,837 sections) | pipeline/seed_lfn.py |
| T002 | PLAC post-2002 Acts fetcher | Federal research | Action run | New Acts in registry with PDF source | doing (awaits first run) | pipeline/fetch_plac.py |
| T003 | Mechanical checks v1 | Formal logic | T001 | Runs on full corpus | done | pipeline/checks.py |
| T004 | Two-reader AI review via Batch API | Verification | key | Resumable, budget-capped | done | pipeline/review.py |
| T005 | Control files | Orchestrator | – | Files in repo | done | *.md |
| T006 | Status taxonomy per mandate §25 | Verification | – | No "verified" without source + cross-check | done | build_site.py |
| T007 | Design system v2 (owner: america.gov-level clean) | Design | – | DESIGN_SYSTEM.md + design.py | done | pipeline/design.py |
| T008 | Provision pages | Frontend | T001 | Every section has a URL | done | build_site.py |
| T009 | Clustered findings on home | Editorial | T003 | No flood of near-duplicates | done | build_site.py |
| T010 | Coverage page | Orchestrator | T001 | Discovered/parsed/analysed/gaps shown | done | build_site.py |
| T011 | Constitution + key post-2004 Acts (Police 2020, ACJA 2015, Cybercrimes 2015/2024, Evidence 2011, CAMA 2020, NDPA 2023, ISA 2025, tax Acts 2025) | Federal research | Action | Present with official source | doing (Constitution fetcher + PLAC Acts fetcher built; awaiting run) | fetch_extra.py, fetch_plac.py |
| T023 | PLAC LFN compendium: fill empty seed texts, add missing LFN Acts, add PLAC source links | Federal research | Action | All 69 index pages processed | doing (built; awaiting run) | fetch_plac_lfn.py |
| T024 | Master inventory from independent listings (corpus, PLAC compendium, PLAC Acts, NigeriaLII) | Orchestrator | Action | Coverage page shows known vs acquired | doing (built; awaiting run) | inventory.py |
| T025 | Add FAOLEX (via UNEP LEAP) listing to inventory; acquire PDFs for known-but-missing laws, state laws first (150/run) | State research | T024 | Texts acquired with jurisdiction | doing (built; awaiting run) | inventory.py, fetch_inventory_texts.py |
| T025b | NATLEX and WIPO Lex listings | Federal research | T024 | Listings parsed | todo | |
| T026 | Regulators' instruments (CBN, SEC, NCC, NDPC, NERC, FCCPC) | Subsidiary | Action | Regulations with parent Act linked | todo | |
| T027 | Lagos: official documents fetched; full Lagos e-laws are on LawPavilion (paid) | State research | B004 | Lagos laws with sources | doing (free MoJ documents only) | fetch_extra.py |
| T012 | Knowledge graph v1: resolve cross-refs, definitions, institutions | Knowledge graph | T001 | graph.json with source + confidence per edge | done (7,105 edges) | pipeline/graph.py |
| T013 | Statutory power extraction v1 (rules) | Discretion | T012 | powers.json, institution profiles, index page | done (178 powers, low recall) | pipeline/powers.py |
| T013b | AI-assisted power extraction to raise recall (offence/enforcement sections first, within budget) | Discretion | T013 | Recall measured on 30 hand-checked Acts | todo | |
| T013c | Act-level and cross-law safeguards (appeal sections, ACJA, Constitution) | Discretion | T011 | Safeguards beyond the same provision counted | todo | |
| T014 | Supabase schema (DATA_MODEL.md entities) | Backend | G2 | Migrations applied | blocked (B002) | |
| T015 | Ask the Law function | Search | T014 | Grounded answers with section citations | blocked (B002) | |
| T016 | Case law ingestion v1 (NigeriaLII SC + CA) | Case law | Action | Judgments linked to Acts and sections; observed minimum counts | done (code; data arrives with first run) | pipeline/fetch_cases.py |
| T016b | Classify reference type (interpreted, applied, invalidated) by AI reading within budget | Case law | T016 | Sample-checked precision | todo | |
| T016c | LawPavilion Supreme Court portal as second source; dedupe | Case law | T016 | Duplicates merged | todo | |
| T017 | News ingestion v1 (Google News RSS + GDELT, headline match, rotation) | News | Action | Articles linked to Acts, deduped, classified by keyword | done (code; data arrives with first run) | pipeline/fetch_news.py |
| T017b | Historical news (pre-2024) via publisher archives; provision-level linking | News | T017 | Dated back to enactment where reported | todo | |
| T018 | Version records + Time Machine v1 | Versioning | T011 | Act timelines, provision amendment instructions, date mode | done (v1: 40 provisions linked; grows with PLAC Acts) | pipeline/versions.py |
| T018b | Consolidated wording after amendment (apply instructions, labelled reconstruction) | Versioning | T018 | Each reconstruction links every amendment used | todo | |
| T019 | State inventories (37 jurisdictions) | State research | Action | COVERAGE_REPORT per state | doing (inventory skeleton in data/states.json, all Not yet verified) | data/states.json |
| T019b | Lagos and Ogun law acquisition (first two states) | State research | T019 | Laws with official sources | todo | |
| T020 | Impact Simulator v1 (client-side: repeal, renumber, rewrite; graph consequences; re-scan of new wording; markdown export) | Reform | T012 | Deterministic consequences listed | done | build_site.py |
| T020b | Drafting assistant and bill upload (needs server function + budget) | Reform | G2 | Suggestions cite sections | blocked (B002) | |
| T022 | Bills tracker: find a reliable source (NASS, PLAC bills track) and build fetcher | Reform | Action | Bills with stage and dates | todo (source not yet confirmed) | |
| T021 | Inflation data (World Bank CPI) | Economic | Action | data/cpi.json | doing (awaits run) | fetch_cpi.py |
