# BLOCKERS

| ID | Blocker | Needs | Workaround in place |
|---|---|---|---|
| B001 | First GitHub Actions run not yet done | Owner: Actions → Audit → Run workflow (review limit 100) | Site deployed from seed data |
| B002 | Resolved 9 Dec 2026: use Netlify Database (serverless Postgres) on the existing Netlify Pro team instead of Supabase | Claude provisions it with the Netlify token; no owner action unless the plan lacks it | — |
| B003 | Claude's workspace cannot reach Nigerian sites | – | All fetching runs in Actions; logs committed to data/run_log.txt |
| B004 | Paid case-law databases (LawPavilion, Judy, NWLR) | Owner decision on licensing | Free sources first: NigeriaLII, Supreme Court portal |
| B005 | Many state laws are not online | Physical or institutional acquisition | Coverage shows "Not yet verified" per state |
| B006 | Human legal review | Qualified Nigerian lawyers | Findings carry AI-only statuses; no "human-reviewed" label is ever set by the pipeline |
| B008 | Lagos State's full laws are published through LawPavilion's paid platform | Owner decision on licensing (same as B004) | Free MoJ official documents only |
| B009 | NigeriaLII refuses automated requests from GitHub Actions (HTTP 403) | Owner: a Laws.Africa API token (NigeriaLII's official data service) or permission from NigeriaLII; we do not disguise the fetcher | 0 judgments until resolved |
| B010 | Lagos MoJ documents page returned HTTP 500 | Site-side error | Retried each run |
| B007 | LFN 2025 not yet published (sent to House 24 Nov 2026) | Publication | Track; re-baseline corpus when published |
| B011 | Alert and confirmation emails need a verified sending domain | Once nigerialawcheck.com is bought: verify it in Resend (DNS records), add repo secret `RESEND_API_KEY` and repo variable `MAIL_FROM` (e.g. `Nigeria Law Check <alerts@nigerialawcheck.com>`) | Follows are stored; emails wait |
