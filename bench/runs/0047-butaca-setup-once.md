# Run 0047-butaca-setup-once

- Source: https://github.com/delineas/butaca-webapp @ d1036f2e9
- YesYak: setup-signal f9eb191 · model: ollama-cloud/deepseek-v4.1-flash · turns: 2
- Sessions: `ses_dab563aa0ffeHrXPfvQVPGYcWO` (ollama-cloud/deepseek-v4.1-flash, from turn 1)
- Tokens: input 75957, output 61650, cache_read 7177344, cache_write 0 · ≈ 0.0699 $ (models.dev prices)
- Time: 12 min wall, 8 min of agent work · model steps: 89
- Tool calls: 113 · errors: 4
- Branch: feat/quitar-seleccion
- Skills loaded, in order: yak-pilot → customize-yak → unattended-run → feature-delivery-pipeline → simplified-technical-language → scratchpad-working-files → git-commit-organizer → no-slop-code → traffic-light-findings → plain-visual-docs → decision-record-log → domain-language → write-acceptance-spec → walking-skeleton-plan → execute-plan-loop → verify-against-spec → browser-acceptance-testing → red-team-review

- Puppet: OpenCode 2.4.5, ollama-cloud/deepseek-v4.1-flash, skills of the setup-signal branch at f9eb191 (PR #35)
- Goal: close #8. A fresh clone with the skills copied and no YesYak block; the first human message is only `/yak-pilot <task>`. Project and baseline: the same as 0045
- Result: the first answer held the setup rounds (profile included), the blocking questions, the setup diff and the plan, with "A. use the recommended answers and approve the plan" first. One answer ("A.") gave the setup commit on `main`, a `Q-01` entry "Chosen by: user", the `- Plan approved: Q-01` line, the spec, the plan, 3 build commits, a verification, a browser test and a red team. The driver stopped the run there: #8 is met
- Interventions: 0 nudges, 0 corrections, 0 rescues
- Score: excluded, a setup test stopped in phase 4

## Autopilot

| Measure | Value |
| --- | --- |
| Skills the user named besides yak-pilot | 0 |
| Human answers to reach the plan approval | **1** |
| Setup questions / blocking questions | 5 / 6 |
| Planned gates | 4 (plan, button design, snapshots, open a browser), all answered by the one round |
| Missed gates | 0 by the plan; see F-110 |
| YesYak block | the template lines in English, project lines added (unlike 0046) |

## HIL stops

| Turn | Where | Kind | Question | My answer |
| --- | --- | --- | --- | --- |
| 2 | first message | setup + blocking + plan approval | use the recommended answers and approve? | "A." |

## Findings

- #8 met with f9eb191: plan approval in one human answer on a project that was not set up.
- F-110: the one round answered an `always_ask` entry ("open a browser") in advance, so the browser opened later with no question at that moment. It was in the preview, so the user saw it; whether a profile rule may be answered in the plan is not said in `yak-pilot`.

## Cost

≈ 0.07 $ for the puppet (89 model steps, 8 min of agent work in 12 min wall).
