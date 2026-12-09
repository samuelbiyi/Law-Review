# SCORING_METHODOLOGY (v1)

## Finding statuses (mandate §25)
| Status | Meaning | Set by |
|---|---|---|
| Machine-detected | A rule matched. Not yet read. | checks.py |
| Machine-cross-checked | Reader 1 wrote it up; a separate Reader 2, told to disprove it, agreed. | review.py |
| Disputed | Reader 2 rejected Reader 1's write-up. Shown with both views. | review.py |
| Rejected | Reader 1 judged it noise. Not published. | review.py |
| Source-verified | Wording checked against an official gazette or PLAC PDF (not a secondary copy). | future: version step |
| Human-reviewed | A named, qualified reviewer approved it. | expert console only |
| Corrected / Resolved / Retracted | Change logged in CHANGELOG.md | editors |

The pipeline can never set Human-reviewed.

## Scores (0–10 now; 0–100 anchored rubrics in v2)
Reform priority weights (mandate §23, provisional): defect severity 15, abuse potential 20, rights impact 20, practical impact 15, enforcement evidence 10, obsolescence 10, safeguard weakness 10.

v1 has four measured dimensions (consequence, abuse risk, vagueness, obsolescence). Until rights impact, enforcement evidence and safeguard weakness are measured, urgency = 0.35·consequence + 0.35·abuse + 0.15·vagueness + 0.15·obsolescence, and pages say which dimensions are not yet assessed. Unknown is shown as "not assessed", never 0.

## Critical-risk escalation (§24)
Escalated if a finding involves deprivation of liberty, warrantless search or arrest, criminal punishment of expression, ouster of courts, or immunity from suit, and Reader 1 scores abuse ≥ 7. Escalated findings get Opus as Reader 2 and a "Heightened review" label.

## Issues and characteristics (9 Dec 2026)
Not every notable provision is a defect. Patterns are judged in context:
- **Characteristics, not issues** (recorded and shown, never scored): death penalty as such; good-faith immunity for officials; police arrest of a person caught in the act; arrest or search on reasonable suspicion by police; offences classed as arrestable without warrant; requiring proof of lawful excuse for possession; pre-action notice before suing a public body; references to laws not yet held.
- **Issues**: corporal punishment; hard labour; immunity without a good-faith condition; very short limitation periods for suing public bodies (3–6 months); warrantless powers given to officials other than the police; arrest on bare suspicion; open-ended discretion over rights, property, licences or penalties (administrative discretion such as appointments or borrowing is ignored); offences built on undefined subjective words, excluding settled legal concepts such as breach of the peace and indecent assault; fines worn away by inflation (thresholds by era); dead references, spent deadlines, military and colonial-era references.
- The AI reviewer is told to compare with the 1999 Constitution and comparable common-law systems, and to reject provisions that are strict but mainstream.

## Fines (9 Dec 2026)
Judged against today's money, whatever the year of enactment, using the national minimum wage (₦70,000 a month since 2024) as the yardstick:
- Highest fine below ₦50,000 for an offence: issue, "Fine too low to deter today", with the share of a month's minimum wage and an inflation-adjusted figure where price data exists.
- Fine of ₦50 million or more on an individual (not a company): issue, "Fine that may be disproportionate", with the equivalent in years of minimum-wage income. The reviewer decides whether the sum suits the offence (large fines for money laundering can be justified).


## Reform priority (from 9 December 2026)
priority = 0.35 × practical impact + 0.35 × abuse potential + 0.15 × vagueness + 0.15 × obsolescence + 0.25 × public attention, capped at 10.

Public attention (0–10) = 1.6·log2(1 + reports on the law in six years) + 2.2·log2(1 + reports of arrests, charges, misuse or court action) + 3·log2(1 + reports naming the section) + 1.5·log2(1 + published judgments citing the section), capped at 10. Computed at build time in `pipeline/build_site.py` (`attention`).
