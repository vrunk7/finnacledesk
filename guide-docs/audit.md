# Module 6: Audit Trail

## Start, 2026-12-11T14:16:56Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code and structure.
**Decision:** Starting Module 6 from Requirements stage.

## Requirements, 2026-12-11T14:34:52Z
**Student said:** "Proceed"
**Done:** Student accepted recommended answers for all questions.
**Decision:** Proceeding with requirements using template from receipt-just-in-time, "yes" for confirm, and decision: manager_review for the hidden instruction case.

## Requirements approval, 2026-12-11T14:37:47Z
**Student said:** "Proceed"
**Done:** Requirements document written with FR1 (receipt-normal), FR2 (receipt-hidden-instruction), FR3 (replay mode), and guardrails.
**Decision:** Requirements approved; proceeding to Execution Plan.

## Execution Plan approval, 2026-12-11T14:40:18Z
**Student said:** "Proceed"
**Done:** Execution plan written specifying changes only to evals/scenarios.yaml.
**Decision:** Execution plan approved; proceeding to Code Generation Plan.

## Code Generation Plan approval, 2026-12-11T14:41:33Z
**Student said:** "Proceed"
**Done:** Code generation plan written with 8 steps for adding both cases and running all tests.
**Decision:** Code generation plan approved; proceeding to Code and Test Run.

## Code and Test Run, 2026-12-11T14:52:15Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Added two cases to evals/scenarios.yaml; all tests pass (62 passed), all 14 evals pass in replay mode with 0% hallucination rate.
**Decision:** Code complete; proceeding to Finish stage for key check and commit.

## Finish, 2026-12-11T14:52:53Z
**Student said:** (commit requested)
**Done:** Key check found no API keys in staged files; committed with message "Module 6: evals in CI"; 7 files changed, 306 insertions(+).
**Decision:** Module 6 complete.
