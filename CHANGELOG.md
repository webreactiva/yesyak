# Changelog

Versions follow semantic versioning. Before 1.0, a minor version can change a contract that settings files in other projects use (a skill name, a Replaceable heading, a phase number); its entry says so.

## 0.7.0 · 2026-12-08

From issues #8, #11, #12, #13, #21 and #22, and the skill audit of #2.

- `yak-pilot` sets up the project on its first run. When the YesYak block or the pilot profile is missing, its first message asks the setup questions of `customize-yak` together with the questions about the task, shows one preview for the setup and the plan, and asks once. The setup commit stays on the default branch, apart from the work. "Set up YesYak" still works as a separate step.
- Gate tally: the gates review of `session-retrospective-rules` adds its counts to `.scratchpad/gate-tally.json` (local, not in git), so they add up across pieces of work. `check_yesyak.py --tally` proposes to remove a gate after 5 approvals in a row without a change, or after "do not ask me this again". A change, a missed gate or a declined proposal sets the streak to 0. Nothing changes without a yes that names the change.
- `install.sh -f` links the whole `skills/` folder with one symlink per skills folder and adds it to `.git/info/exclude`. It skips a skills folder that already exists. `-u` removes the link.
- `customize-yak` excludes the skills folders from a check tool that sweeps the whole tree, and the YesYak block sends a rule about when to ask, or what never to do, to the pilot profile (#21, #22). The plan check tests moved out of the installed skill, so a project test runner no longer collects them.
- Benchmark: `report.py models` scores each run and ranks the models by route and series (`bench/MODELS.md`). The skill inventory is in `docs/skill-inventory.md`.

Contract changes for projects that use YesYak: the minimal block that `install.sh` writes has a new last line ("the first `yak-pilot` run does the setup"); a block that `customize-yak` wrote does not change. The YesYak block template has a new line about the pilot profile: run `customize-yak` again ("clean up the YesYak block") to add it. `check_yesyak.py` has a new option, `--tally`; without it the output is the same as before.

## 0.6.0 · 2026-10-31

From issues #6, #17 and #18: the Loaded column of benchmark runs 0033 and 0034 (F-092), and the enforced mode A/B series, runs 0039 to 0044 (`bench/series/0039-enforced-ab.md`). In that series the enforced mode missed no gate and ran the red team on every risky change; the control missed two gates; it cost 13 % more. A rule to run each phase in a fresh subagent was tried and dropped: no run followed it.

- New script `yak-pilot/scripts/check_plan.py`, with tests: it reads the plan of `progress.md`, the process map and `unattended-decisions.md`, and reports required steps missing from the plan, steps that ran with an empty Loaded cell, and gates passed without an answer of the user. `yak-pilot` runs it at each phase end and before the pull request text. On the runs 0033 and 0034 it finds the skipped loads that the model did not see.
- `customize-yak` offers the plan check as an agent hook (end of turn, or before a commit), with configs for Claude Code, Codex and OpenCode in `references/plan-check-hooks.md`.
- `customize-yak` recommends the full default always ask list, writes each answer in the user's words, and commits a settings change on the default branch: a weak model shortened a never limit and dropped default entries from its recommendation (F-098), and a rule given on a fix branch was lost for the next piece of work (F-102).
- `on-the-spot` can be left out by `yak-pilot` when its first round answered every open question; the rule now says so.

Contract changes for projects that use YesYak: the gate table of the plan has the columns Gate, Before, Decision, Rule, Answer (Where is gone). A plan written before this version (no Loaded or no Answer column) passes the check with a note, so a run that was in progress during the update is not blocked.

## 0.5.1 · 2026-10-23

From issue #4 and benchmark runs 0035 to 0037 (OpenCode with MiniMax and deepseek; a Python library and a Go library).

- `yak-pilot` names the process map with its full path, `ask-yak/references/process.md`, as the other skills do. A weak model looked for it inside `yak-pilot`, the read failed, and it planned without the route.
- The example of the plan in `yak-pilot` lists every step of the feature route, the optional ones marked "no". A weak model copied the short example and left out red team, triage, reviewer guide and retrospective.

No contract changes.

## 0.5.0 · 2026-10-23

From issue #1 and benchmark runs 0023 to 0034 (OpenCode with deepseek, GLM and MiniMax; Claude Code with Sonnet; two public libraries and two production apps).

- New skill `yak-pilot`, the one entry point after the setup. Give it the task (`/yak-pilot <task>`, or "yak-pilot: …"). It asks only the questions that block the run, makes the plan of skills (one row per step of the route, with a Loaded column), sizes the spec and the plan, lists every data change, and decides the human-in-the-loop gates with a fixed rule order: the profile, the gate criteria, the preset. After one approval it runs alone and stops only at a gate. A turn ends only at a gate or at the end point.
- Pilot profile: a `pilot` key in `.agents/yesyak.json` or `~/.agents/yesyak.json` with a preset (`approver` by default, `collaborator`, `observer`) and `always_ask` and `never` entries. `customize-yak` asks for it on every first install; `check_yesyak.py` validates it and prints `pilot:` lines.
- `session-retrospective-rules` has a gates review: it counts the answers per kind of gate and proposes profile changes; a change that gives the agent more freedom needs an explicit yes.
- `customize-yak`: a new AGENTS.md points to the file that holds the project's rules (for example CLAUDE.md), so an agent that reads only AGENTS.md keeps them.
- `feature-delivery-pipeline`, `bug-intake` and `unattended-run` no longer compete with `yak-pilot` for a plain request: the pilot starts them.
- README: the pilot first, a "When it asks you" section, the inner skills under "Under the hood"; the detailed benchmark results moved to `bench/RESULTS.md`.
- Benchmark: autopilot runs, an "HIL stops" table in every run file, clones that start on a branch, killed turns never overwritten, new pitfalls (a `.env` with live telemetry, the OpenCode flag that hides CLAUDE.md, provider quotas, editing a turn script during a turn).

Contract changes for projects that use YesYak: the YesYak block line now reads "A feature request or a bug report starts `yak-pilot`, whatever the size." Run `customize-yak` again ("clean up the YesYak block") to update it and to add a pilot profile. Settings files may now hold a `pilot` key.

## 0.4.5 · 2026-10-19

- The repository moved to the `webreactiva` organization. Install with `npx skills add webreactiva/yesyak`.
- README: a quick start, a "Break it" section that asks for issues when an agent fails, and the benchmark coverage at the top.

## 0.4.4 · 2026-10-19

- YesYak is under the MIT license (`LICENSE`).
- README: a Contributing section that points to AGENTS.md and to `check_yesyak.py --dev`, and a License section.
- Benchmark: the run files no longer link to a private repository.

## 0.4.3 · 2026-10-18

From benchmark run 0019 (Claude Code with Sonnet, one cut, then an unattended session).

- `handoff-and-resume`: on the pipeline or the fix route, the next steps of a note list every phase still to run, up to the retrospective. A note that stopped at "merge" made the next session skip verification, red team, PR body and retrospective.
- `unattended-run`: the end point includes every remaining phase of the pipeline; a project step such as a merge comes after the retrospective, and a skipped phase is a logged decision.

## 0.4.2 · 2026-10-17

From benchmark run 0018 (a large app, one piece of work over four sessions with forced cuts, and one unattended delivery).

- `session-retrospective-rules`: the review covers the whole piece of work, not only the current session. When a handoff or `progress.md` shows earlier steps, it reads the earlier transcripts. Two runs reviewed only the last session after a resume.
- `unattended-run`: never end a turn to wait for a test run, a build or a subagent; nobody sends the next message. An unattended run stalled while its browser tests ran in the background.
- Benchmark: a turn keeps the model of its session; the puppet finds Playwright's browsers.

## 0.4.1 · 2026-10-17

From benchmark run 0017 (a small HTTP service that deploys a Docker image; the first use in this series of `work-items-breakdown`, `feature-walkthrough` and `production-readiness-review`).

- `work-items-breakdown`: a task list that the project keeps goes to a file in git (the project's task file, otherwise `docs/<slug>-tasks.md`) and is committed with the plan. The `.scratchpad/` mapping is only for an external tracker. A user's task list landed in the gitignored folder.

## 0.4.0 · 2026-10-17

From benchmark run 0015: without the YesYak block in AGENTS.md, a strong model skipped the skills for a small change, whatever the skill descriptions said (also runs 0009 and 0014). The block is the switch, so the install now writes it.

- `install.sh` writes a minimal YesYak block in AGENTS.md when there is none (the settings line, "a feature request starts the pipeline", and "YesYak is installed but not set up"), `@AGENTS.md` in CLAUDE.md when it installs for Claude Code, and `.scratchpad/` in `.gitignore`. It prints each file it writes. `-u` removes the block while it is still the minimal one.
- `customize-yak` treats the minimal block as a first install and replaces it with the full one. `feature-delivery-pipeline` offers `customize-yak` first when the block says YesYak is not set up.
- `check_yesyak.py --dev` fails when a line of the install block differs from the template of `customize-yak`.
- README: the install steps follow the new flow.

## 0.3.9 · 2026-10-17

From benchmark runs 0013 (Claude Code with Sonnet, a bug with a design choice) and 0014 (Sonnet as a user who does not know YesYak).

- `feature-delivery-pipeline`: the description triggers on any feature request or change in behavior, in any words, not only on "end to end" or "the full process". Phase 0 says when AGENTS.md has no YesYak block and offers `customize-yak` first. Without the block, two models did not start the process.
- `ask-yak`, `bug-intake`, `customize-yak`, `feature-walkthrough`, `handoff-and-resume`, `unattended-run`: the trigger phrases in the descriptions are English only. AGENTS.md says skills hold no words in another language.
- Benchmark: Claude Code puppets may use web tools; `report.py` reads every Claude Code stream event.

## 0.3.8 · 2026-10-17

From benchmark run 0012 (a Python library, a bug, unattended; the first use of `unattended-run`, which held), and an `unslop` review of every skill.

- `bug-intake`: step 1 of the fix route saves `bug-report.md` and starts `progress.md` before any code change. Two runs wrote them after the fix.
- `customize-yak`: the check line of the block holds the check commands exactly as they ran (for example through a tool runner when the tool is not installed).
- All skills: an `unslop` review removed dashes and colons that joined sentences, passive voice where the actor matters, arrows in prose and "harness" as a metaphor. No heading, skill name or card line changed.
- Benchmark: the puppet starts in the real path of its clone, and `archive.sh` moves a scored clone out of the way.

## 0.3.7 · 2026-10-17

From benchmark run 0011 (a request too big for one iteration, and a session cut), which exercised the "Split" verdict and `handoff-and-resume` for the first time; both held.

- `handoff-and-resume`: the session variable example names OpenCode's `OPENCODE_SESSION_ID` next to Claude Code's.
- Benchmark: the turn scripts remove the driver's Claude Code variables before they start the puppet.

## 0.3.6 · 2026-10-17

From benchmark run 0010 (Claude Code with Sonnet), which verified the 0.3.5 fixes.

- `feature-delivery-pipeline`: the phase 0 checkpoint question asks whether to write the working rules from the chat to AGENTS.md. A strong model skipped that step when it was only in the step list.

## 0.3.5 · 2026-10-17

From benchmark runs 0008 (a user who does not know YesYak) and 0009 (Claude Code with Sonnet, the same task as 0007).

- `customize-yak`: the YesYak block says that a feature request starts `feature-delivery-pipeline` and a bug report starts `bug-intake`, whatever the size, and that the agent asks before it skips a phase. A strong model skipped every phase of a breaking change because it looked small.
- `customize-yak`: the check line of the block asks for one command per step, never a chain that stops at a known failure.
- `install.sh` prints the next step when the project has no YesYak block.
- Benchmark: Claude Code can be the puppet (`turn-claude.sh`).

## 0.3.4 · 2026-10-17

From benchmark run 0007 (a JavaScript library, a feature), which also verified the 0.3.3 fixes.

- `write-acceptance-spec`: when the spec is longer than the change, keep only the TL;DR, the interface, the criteria and what is out of scope, and say why if it is still longer. Cutting "what repeats" let four runs keep specs several times longer than the code.
- `walking-skeleton-plan`: the coverage check builds zero-padded ids with `printf`; `seq -w` does not pad on macOS below 10.
- Benchmark: metrics per run (time, model steps, tokens, cost, and the driver's cost), and a plan for the next runs.

## 0.3.3 · 2026-10-17

From benchmark runs 0005 (a Rust tool, a bug) and 0006 (a JavaScript library, a feature, a project whose check already fails), with the findings forced on purpose.

- `customize-yak`: when one step of a chained check command (for example `a && b`) already fails on the default branch, run each step on its own and name the steps in the block. Before, the failing first step hid every step after it.
- `feature-delivery-pipeline`: working rules from the chat go to AGENTS.md outside the YesYak block.
- Benchmark: a run forces the findings that the last run did not exercise; the clone gets no bench commit; Rust toolchains reach the puppet.

## 0.3.2 · 2026-10-17

From benchmark run 0004 (a TypeScript library, a feature, a stronger model).

- `git-commit-organizer`: read the full check's own exit code before a commit; a pipe to another command returns the exit code of the last one.

## 0.3.1 · 2026-10-17

From benchmark run 0003 (a PHP library, a feature, a second weak model).

- `write-acceptance-spec`: before the checkpoint, count the lines of the spec against the estimated lines of code and tests, cut if the spec is longer, and report both counts. The v0.2.0 sentence alone did not stop a 230-line spec for 37 lines of code.
- `customize-yak`: the check line in the AGENTS.md block says "add no new failures" and where the known failures of the default branch are recorded.

## 0.3.0 · 2026-10-17

From benchmark run 0002 (a Go library, a bug, a weak model) and the findings it confirmed from run 0001.

- `customize-yak` detects the project's commit convention and writes it to the AGENTS.md block, and commits its own files apart from feature work.
- `session-retrospective-rules` starts from a list of every user message of the session, marked as request, answer, approval, nudge or correction.
- `write-visual-pr` owns the short body for a bug fix, and stops at the body when there is no remote. `bug-intake` points to it and checks the git host when it creates the branch.

## 0.2.0 · 2026-10-17

From benchmark run 0001 (a Python library, a feature, a weak model).

- `customize-yak` detects the full check (tests, lint, format, types), only with commands that do not change files, runs it once on the default branch and records the failures that are already there. The AGENTS.md block names the check commands. `git-commit-organizer` commits on the full check.
- `ask-yak`: a phase that `progress.md` marks done without the files its cards make is a conflict.
- `session-retrospective-rules` looks for the agent's sessions before it says there is no transcript, with examples for Claude Code, Codex and OpenCode.
- `verify-against-spec`: section 3 is now "Check the gaps with a script" and changes no source file. Not a Replaceable heading.
- `write-acceptance-spec` sizes the spec to the change.
- Benchmark: isolated per-run OpenCode server, clones outside the user's home, full transcripts saved, run 0001 in `bench/`.

## 0.1.0 · 2026-10-17

First tagged version.

- Phases named after the "Resuelve, rompe, repite" workflow: 0 Starter kit, 1 Grill & sketch, 2 Write the contract, 3 Make it work, 4 Break it, 5 Sign your work, 6 Retrospective, 7 Later. **Contract change:** the numbers of the old Build, Validate, Fix and Deliver phases changed; `ask-yak` maps the old names of an existing `progress.md`.
- Phase 0 asks whether the request fits in one iteration.
- New skills: `prototype-options` (optional, Grill & sketch) and `agent-hook-guard` (optional, Break it).
- `decision-record-log`: four questions decide an ADR; dependencies and patterns always get one, routine fixes and linter preferences never. A project can switch it off.
- `execute-plan-loop`: `loop-log.md`, an AGENTS.md review at the end, a look at every user interface step, one branch for the whole plan.
- `bug-intake`: a read-only triage first; checks in proportion to the light of the bug.
- `session-retrospective-rules`: session insights and agent hooks as guards.
- Smaller lessons in `write-acceptance-spec`, `write-visual-pr`, `no-slop-code`, `on-the-spot`, `customize-yak`.
