# Skill inventory

Issue #2. YesYak has 31 skills. 30 came in v0.1.0 (28 imported as they were installed, plus `prototype-options` and `agent-hook-guard`), and `yak-pilot` came in v0.5.0. A read of the skill texts and of the bench flows found no skill that loads outside the process without a trigger the user can expect; this was not measured with a dedicated test. The real cost is that the feature pipeline loads seven convention skills before any work starts. This page lists where each skill comes from, which skills name it, and how often the benchmark loaded it. It ends with merge and removal proposals for review. Nothing here is applied.

Made on 2026-12-07 from the git history, the text of each skill folder (`SKILL.md`, `references/`, `scripts/`) and the skills column of `bench/FLOWS.md` (45 runs, 0000 to 0044).

## How the skills depend on each other

```mermaid
flowchart LR
    U["User request"] --> P["yak-pilot (entry)"]
    U -.->|"what now?"| A["ask-yak (map, cards, check script)"]
    P --> F["feature-delivery-pipeline"]
    P --> B["bug-intake (fix route)"]
    P --> UR["unattended-run"]
    F --> PH["Phase skills: on-the-spot, domain-language, write-acceptance-spec, walking-skeleton-plan, execute-plan-loop, verify-against-spec, red-team-review, triage-findings-list, write-visual-pr, pr-reviewer-guide, session-retrospective-rules"]
    F --> OPT["Optional: prototype-options, work-items-breakdown, browser-acceptance-testing, agent-hook-guard, feature-walkthrough, production-readiness-review, handoff-and-resume"]
    F --> C["7 convention skills, loaded first"]
    B --> PH
    A --> CY["customize-yak"]
```

The 7 convention skills are `simplified-technical-language`, `scratchpad-working-files`, `git-commit-organizer`, `no-slop-code`, `decision-record-log`, `traffic-light-findings` and `plain-visual-docs`. `feature-delivery-pipeline` ("Conventions for the whole pipeline") loads all of them first.

## Inventory

"Named by" and "Names" count the other skills whose folder names this skill, or that this skill's folder names. A name is a reference: the agent loads the skill only when the step comes. "Runs that loaded it" counts the runs in `bench/FLOWS.md` whose work session loaded the skill.

| Skill | First release | Added in | Named by | Names | Runs that loaded it |
| --- | --- | --- | --- | --- | --- |
| `agent-hook-guard` | v0.1.0 | feat(skills): ✨ add agent-hook-guard to turn one finding into a hook | 4 | 2 | 1 of 45 |
| `ask-yak` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 3 | 30 | 7 of 45 |
| `browser-acceptance-testing` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 7 | 2 | 0 of 45 |
| `bug-intake` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 15 | 15 of 45 |
| `customize-yak` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 6 | 8 | 42 of 45 |
| `decision-record-log` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 6 | 1 | 18 of 45 |
| `domain-language` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 4 | 16 of 45 |
| `execute-plan-loop` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 7 | 7 | 35 of 45 |
| `feature-delivery-pipeline` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 6 | 30 | 22 of 45 |
| `feature-walkthrough` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 3 | 5 | 1 of 45 |
| `git-commit-organizer` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 12 | 2 | 32 of 45 |
| `handoff-and-resume` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 3 | 3 | 5 of 45 |
| `no-slop-code` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 0 | 15 of 45 |
| `on-the-spot` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 9 | 3 | 21 of 45 |
| `plain-visual-docs` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 6 | 1 | 18 of 45 |
| `pr-reviewer-guide` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 4 | 1 | 18 of 45 |
| `production-readiness-review` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 3 | 3 | 2 of 45 |
| `prototype-options` | v0.1.0 | feat(skills): ✨ add prototype-options to compare options before the spec | 4 | 2 | 1 of 45 |
| `red-team-review` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 7 | 4 | 19 of 45 |
| `scratchpad-working-files` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 8 | 21 of 45 |
| `session-retrospective-rules` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 7 | 4 | 37 of 45 |
| `simplified-technical-language` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 12 | 0 | 21 of 45 |
| `traffic-light-findings` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 8 | 0 | 16 of 45 |
| `triage-findings-list` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 8 | 2 | 17 of 45 |
| `unattended-run` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 8 | 6 | 21 of 45 |
| `verify-against-spec` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 6 | 1 | 26 of 45 |
| `walking-skeleton-plan` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 3 | 4 | 20 of 45 |
| `work-items-breakdown` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 1 | 1 of 45 |
| `write-acceptance-spec` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 8 | 7 | 23 of 45 |
| `write-visual-pr` | v0.1.0 | chore: 🎉 import the YesYak skills as they were installed | 5 | 6 | 37 of 45 |
| `yak-pilot` | v0.5.0 (changelog; tag not pushed) | feat(skills): ✨ turn autopilot-plan into yak-pilot, the one entry point | 6 | 24 | 20 of 45 |

<details>
<summary>Who names whom</summary>

- `agent-hook-guard`: named by ask-yak, feature-delivery-pipeline, session-retrospective-rules, yak-pilot; names git-commit-organizer, session-retrospective-rules
- `ask-yak`: named by customize-yak, feature-delivery-pipeline, yak-pilot; names agent-hook-guard, browser-acceptance-testing, bug-intake, customize-yak, decision-record-log, domain-language, execute-plan-loop, feature-delivery-pipeline, feature-walkthrough, git-commit-organizer, handoff-and-resume, no-slop-code, on-the-spot, plain-visual-docs, pr-reviewer-guide, production-readiness-review, prototype-options, red-team-review, scratchpad-working-files, session-retrospective-rules, simplified-technical-language, traffic-light-findings, triage-findings-list, unattended-run, verify-against-spec, walking-skeleton-plan, work-items-breakdown, write-acceptance-spec, write-visual-pr, yak-pilot
- `browser-acceptance-testing`: named by ask-yak, bug-intake, feature-delivery-pipeline, red-team-review, scratchpad-working-files, unattended-run, yak-pilot; names traffic-light-findings, unattended-run
- `bug-intake`: named by ask-yak, feature-delivery-pipeline, git-commit-organizer, write-visual-pr, yak-pilot; names browser-acceptance-testing, decision-record-log, execute-plan-loop, feature-delivery-pipeline, git-commit-organizer, on-the-spot, red-team-review, session-retrospective-rules, traffic-light-findings, triage-findings-list, unattended-run, verify-against-spec, write-acceptance-spec, write-visual-pr, yak-pilot
- `customize-yak`: named by ask-yak, feature-delivery-pipeline, red-team-review, session-retrospective-rules, unattended-run, yak-pilot; names ask-yak, decision-record-log, git-commit-organizer, on-the-spot, verify-against-spec, work-items-breakdown, write-acceptance-spec, yak-pilot
- `decision-record-log`: named by ask-yak, bug-intake, customize-yak, execute-plan-loop, feature-delivery-pipeline, unattended-run; names simplified-technical-language
- `domain-language`: named by ask-yak, feature-delivery-pipeline, feature-walkthrough, write-acceptance-spec, yak-pilot; names feature-delivery-pipeline, on-the-spot, plain-visual-docs, write-acceptance-spec
- `execute-plan-loop`: named by ask-yak, bug-intake, feature-delivery-pipeline, prototype-options, triage-findings-list, walking-skeleton-plan, yak-pilot; names decision-record-log, git-commit-organizer, no-slop-code, scratchpad-working-files, session-retrospective-rules, simplified-technical-language, triage-findings-list
- `feature-delivery-pipeline`: named by ask-yak, bug-intake, domain-language, on-the-spot, unattended-run, yak-pilot; names agent-hook-guard, ask-yak, browser-acceptance-testing, bug-intake, customize-yak, decision-record-log, domain-language, execute-plan-loop, feature-walkthrough, git-commit-organizer, handoff-and-resume, no-slop-code, on-the-spot, plain-visual-docs, pr-reviewer-guide, production-readiness-review, prototype-options, red-team-review, scratchpad-working-files, session-retrospective-rules, simplified-technical-language, traffic-light-findings, triage-findings-list, unattended-run, verify-against-spec, walking-skeleton-plan, work-items-breakdown, write-acceptance-spec, write-visual-pr, yak-pilot
- `feature-walkthrough`: named by ask-yak, feature-delivery-pipeline, yak-pilot; names domain-language, no-slop-code, plain-visual-docs, scratchpad-working-files, simplified-technical-language
- `git-commit-organizer`: named by agent-hook-guard, ask-yak, bug-intake, customize-yak, execute-plan-loop, feature-delivery-pipeline, handoff-and-resume, scratchpad-working-files, walking-skeleton-plan, write-acceptance-spec, write-visual-pr, yak-pilot; names bug-intake, simplified-technical-language
- `handoff-and-resume`: named by ask-yak, feature-delivery-pipeline, yak-pilot; names git-commit-organizer, simplified-technical-language, unattended-run
- `no-slop-code`: named by ask-yak, execute-plan-loop, feature-delivery-pipeline, feature-walkthrough, write-acceptance-spec; names none
- `on-the-spot`: named by ask-yak, bug-intake, customize-yak, domain-language, feature-delivery-pipeline, prototype-options, scratchpad-working-files, write-acceptance-spec, yak-pilot; names feature-delivery-pipeline, prototype-options, write-acceptance-spec
- `plain-visual-docs`: named by ask-yak, domain-language, feature-delivery-pipeline, feature-walkthrough, write-acceptance-spec, write-visual-pr; names scratchpad-working-files
- `pr-reviewer-guide`: named by ask-yak, feature-delivery-pipeline, write-visual-pr, yak-pilot; names simplified-technical-language
- `production-readiness-review`: named by ask-yak, feature-delivery-pipeline, yak-pilot; names red-team-review, traffic-light-findings, triage-findings-list
- `prototype-options`: named by ask-yak, feature-delivery-pipeline, on-the-spot, yak-pilot; names execute-plan-loop, on-the-spot
- `red-team-review`: named by ask-yak, bug-intake, feature-delivery-pipeline, production-readiness-review, scratchpad-working-files, write-acceptance-spec, yak-pilot; names browser-acceptance-testing, customize-yak, traffic-light-findings, triage-findings-list
- `scratchpad-working-files`: named by ask-yak, execute-plan-loop, feature-delivery-pipeline, feature-walkthrough, plain-visual-docs; names browser-acceptance-testing, git-commit-organizer, on-the-spot, red-team-review, session-retrospective-rules, triage-findings-list, verify-against-spec, write-visual-pr
- `session-retrospective-rules`: named by agent-hook-guard, ask-yak, bug-intake, execute-plan-loop, feature-delivery-pipeline, scratchpad-working-files, yak-pilot; names agent-hook-guard, customize-yak, unattended-run, yak-pilot
- `simplified-technical-language`: named by ask-yak, decision-record-log, execute-plan-loop, feature-delivery-pipeline, feature-walkthrough, git-commit-organizer, handoff-and-resume, pr-reviewer-guide, walking-skeleton-plan, work-items-breakdown, write-acceptance-spec, write-visual-pr; names none
- `traffic-light-findings`: named by ask-yak, browser-acceptance-testing, bug-intake, feature-delivery-pipeline, production-readiness-review, red-team-review, triage-findings-list, verify-against-spec; names none
- `triage-findings-list`: named by ask-yak, bug-intake, execute-plan-loop, feature-delivery-pipeline, production-readiness-review, red-team-review, scratchpad-working-files, yak-pilot; names execute-plan-loop, traffic-light-findings
- `unattended-run`: named by ask-yak, browser-acceptance-testing, bug-intake, feature-delivery-pipeline, handoff-and-resume, session-retrospective-rules, write-visual-pr, yak-pilot; names browser-acceptance-testing, customize-yak, decision-record-log, feature-delivery-pipeline, write-acceptance-spec, yak-pilot
- `verify-against-spec`: named by ask-yak, bug-intake, customize-yak, feature-delivery-pipeline, scratchpad-working-files, yak-pilot; names traffic-light-findings
- `walking-skeleton-plan`: named by ask-yak, feature-delivery-pipeline, yak-pilot; names execute-plan-loop, git-commit-organizer, simplified-technical-language, work-items-breakdown
- `work-items-breakdown`: named by ask-yak, customize-yak, feature-delivery-pipeline, walking-skeleton-plan, yak-pilot; names simplified-technical-language
- `write-acceptance-spec`: named by ask-yak, bug-intake, customize-yak, domain-language, feature-delivery-pipeline, on-the-spot, unattended-run, yak-pilot; names domain-language, git-commit-organizer, no-slop-code, on-the-spot, plain-visual-docs, red-team-review, simplified-technical-language
- `write-visual-pr`: named by ask-yak, bug-intake, feature-delivery-pipeline, scratchpad-working-files, yak-pilot; names bug-intake, git-commit-organizer, plain-visual-docs, pr-reviewer-guide, simplified-technical-language, unattended-run
- `yak-pilot`: named by ask-yak, bug-intake, customize-yak, feature-delivery-pipeline, session-retrospective-rules, unattended-run; names agent-hook-guard, ask-yak, browser-acceptance-testing, bug-intake, customize-yak, domain-language, execute-plan-loop, feature-delivery-pipeline, feature-walkthrough, git-commit-organizer, handoff-and-resume, on-the-spot, pr-reviewer-guide, production-readiness-review, prototype-options, red-team-review, session-retrospective-rules, triage-findings-list, unattended-run, verify-against-spec, walking-skeleton-plan, work-items-breakdown, write-acceptance-spec, write-visual-pr

</details>

## Loads that the user may not expect

| What | Seen | Verdict |
| --- | --- | --- |
| The pipeline loads 7 convention skills at the start of each feature run, before the work needs them | `feature-delivery-pipeline`, "Conventions for the whole pipeline"; in FLOWS.md they load together at the first turn of the route | Expected by design, but it is the largest fixed cost of a run. See proposal 1 |
| Broad description triggers: for example `no-slop-code` ("whenever you write or edit code") and `scratchpad-working-files` ("at the start of any multi-step task") | the descriptions | An agent can load them in a project without the YesYak block. They are owner skills that also work alone (AGENTS.md), so this is acceptable |
| Two extra skills, `opencode` and `report`, in the puppet's skill list | probe turns of runs 0023, 0024 and the 0039 series | Not a leak. They are OpenCode built-ins: they still appear when the bench isolates the user config and skills (probe turns of the 0039 series, `bench/series/0039-enforced-ab.md`). Nothing to fix in `yak-bench` |

## Proposals for review

Skill names and Replaceable headings are a contract with the settings files of other projects (AGENTS.md, "Contract with other projects"). If a skill is removed or renamed, a project that has a settings entry for it gets "unknown skill" from `check_yesyak.py`, and no adjustment applies until the entry is fixed.

| # | Proposal | Why | Contract impact | Recommendation |
| --- | --- | --- | --- | --- |
| 1 | Load each convention skill when its first trigger comes (the branch, the first decision, the first review), not all 7 at the start of the pipeline | 7 skills in the context from the first turn, also in a short run | None: only the text of `feature-delivery-pipeline` changes | Try it in an A/B pair in the bench (loads, cost, convention errors) |
| 2 | Merge `plain-visual-docs` into `simplified-technical-language` (one writing skill) | They always load together and both are about text for readers | Two owner names become one. Settings entries for `plain-visual-docs` must move. Release note required | Not now; do it only if proposal 1 does not cut the load |
| 3 | Merge `traffic-light-findings` into `triage-findings-list` | The format and the triage of findings | 8 skills name the format owner; a phase skill would become a format owner | No |
| 4 | Remove skills that the bench rarely loads: `browser-acceptance-testing` (0 runs), `agent-hook-guard`, `prototype-options`, `work-items-breakdown`, `feature-walkthrough` (1 run each) | Low use | Five names gone | No. They are optional steps, and their signal (a user interface, a task list, a repeated mistake) did not come up in the bench tasks, which were mostly libraries. Add a bench task with a user interface first |
| 5 | Fold `ask-yak` into `yak-pilot` | Two entry points | `ask-yak` holds the process map, the cards and `check_yesyak.py`, which every installed project calls by path | No |
