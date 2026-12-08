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
