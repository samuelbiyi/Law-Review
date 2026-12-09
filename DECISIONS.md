# DECISIONS

| Date | Decision | Why |
|---|---|---|
| 2026-12-08 | Federal first; pipeline on GitHub Actions; site on Netlify (nigerialawcheck) | Owner choice; Actions has open internet |
| 2026-12-08 | Name: Nigeria Law Check, domain nigerialawcheck.com | Owner choice |
| 2026-12-08 | Budget $100/month; Supabase + Netlify; single builder in slices | Owner choice |
| 2026-12-08 | Reader 1 and Reader 2 both Sonnet by default; Opus only for critical-risk findings (mandate §24) | Fits $100 cap while keeping two separate readings |
| 2026-12-08 | Static-first architecture; Supabase only for request-time features | Mandate §54: no expensive analysis on page requests; cheapest hosting |
| 2026-12-08 | Two AI readers agreeing = "Machine cross-checked", never "verified" | Mandate §25: AI review is not legal review |
| 2026-12-09 | Weekly runs; initial backfill chains runs until every free source is exhausted | Owner: complete base first, then weekly updates |
| 2026-12-08 | Split budget: $70 pipeline, $30 reserved for Ask the Law | Keeps total within $100 cap |
| 2026-12-09 | Netlify Database (Postgres) + Netlify Functions instead of Supabase; sign-in by emailed one-time link via Resend | Owner: one platform; fewer accounts and keys |
