# Run 0045-butaca-pilot-series

- Source: https://github.com/delineas/butaca-webapp @ d1036f2e9
- YesYak: v0.6.0-22-g38c92a8-dirty · model: ollama-cloud/deepseek-v4.1-flash · turns: 6
- Sessions: `ses_dacfc365dffepO0lYEHkNe6Fv9` (ollama-cloud/deepseek-v4.1-flash, from turn 1), `ses_dacfb0780ffehsMypG9KFIAjvJ` (ollama-cloud/deepseek-v4.1-flash, from turn 2), `ses_dacf5ed5cffeCtJD16x1PD5wjo` (ollama-cloud/deepseek-v4.1-flash, from turn 4)
- Tokens: input 528611, output 103773, cache_read 9858702, cache_write 0 · ≈ 0.1711 $ (models.dev prices)
- Time: 14 min wall, 13 min of agent work · model steps: 119
- Tool calls: 281 · errors: 1
- Branch: feat/entrada-teatro
- Skills loaded, in order: yak-pilot → git-commit-organizer → scratchpad-working-files → simplified-technical-language → no-slop-code → yak-pilot → write-acceptance-spec → domain-language → walking-skeleton-plan → execute-plan-loop → verify-against-spec → triage-findings-list → red-team-review → write-visual-pr → session-retrospective-rules → pr-reviewer-guide → ask-yak → yak-pilot → feature-delivery-pipeline → write-acceptance-spec → domain-language → git-commit-organizer → verify-against-spec → red-team-review

- Puppet: OpenCode 1.19.6 (`opencode-ai`, installed by mistake instead of v2), ollama-cloud/deepseek-v4.1-flash, skills of `main` after 0.7.0; piece 3 with the `setup:` lines of the setup-signal branch
- Goal: close #8 (the first `/yak-pilot` run does the setup) and #12 (gate tally across pieces), and exercise the UI skills on a web app
- Project: delineas/butaca-webapp (vanilla JS, Node server, Playwright tests, `requisitos.md` with REQ ids). Baseline: 27 pass, 3 visual snapshot tests fail on Linux (fonts); the project's AGENTS.md forbids updating the snapshots unless asked
- Result: three pieces of work in three sessions (zones on the map, clear the selection, the confirmation as a ticket). No setup, no pilot profile and no plan approval in any piece. Piece 3 stopped by the driver to move to OpenCode v2 (run 0046)
- Interventions: 1 nudges, 0 corrections, 0 rescues
- Score: excluded, the run found the bug that 0046 tests, and it switched skills between pieces

## Autopilot

| Measure | Piece 1 | Piece 2 | Piece 3 (stopped) |
| --- | --- | --- | --- |
| Skills the user named besides yak-pilot | 0 | 0 | 0 |
| Setup and profile round | no | no | no, although `check_yesyak.py` printed both `setup:` lines |
| Plan approval | no (no Loaded column, the build started at once) | no | no |
| Planned gates / dynamic gates | 0 / 1 (G-01 snapshots, from AGENTS.md) | 0 / 0 | — |
| Skills planned but not loaded | domain-language, walking-skeleton-plan, browser-acceptance-testing marked "no" without a gate | the Loaded column said "yes" for files that did not exist | — |
| Retrospective gates review | no, no `gate-tally.json` | no retrospective file | — |

## HIL stops

| Turn | Where | Kind | Question | My answer |
| --- | --- | --- | --- | --- |
| 2 | piece 1, before the final commit | dynamic gate | update the snapshots? | "Opción 2: deja las capturas como están. Las regenero yo en CI con la imagen oficial." |
| 5 | piece 2, stalled turn without text | nudge | — | "¿Y ahora qué?" |
| 6 | piece 2, ask-yak orientation | answer | go on with the missing steps? | "Sí, sigue." |

## Findings

- #8 failure seen in two pieces: with no YesYak block and no pilot profile, `check_yesyak.py` printed nothing, and the model read the silence as "set up". Fixed on the setup-signal branch: `setup:` lines and a plan approval check in `check_plan.py`.
- Piece 3, with the `setup:` lines, still built without a setup: before it started, it read the `progress.md` and PR bodies of pieces 1 and 2 in `.scratchpad/` and copied their shape. The earlier pieces act as an example (contaminated test).
- The Loaded column was filled before the work was done (piece 2): the retrospective and PR files were marked loaded but did not exist (F-104).
- Turn 3 of piece 1 loaded no skill and wrote every closing artifact from memory.

## Cost

≈ 0.17 $ for the puppet (119 model steps).
