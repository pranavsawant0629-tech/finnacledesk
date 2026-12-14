# Module 6 Audit Trail

## Start, 2026-12-14T11:33:27Z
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
**Done:** Read the existing code and created the guide-docs structure.
**Decision:** Starting Module 6, moving to Requirements stage.

## Requirements, 2026-12-14T11:45:18Z
**Student said:** "go ahead . make sure these are tkaen care of : The case for the receipt that tries to give orders expects manager_review. A person decides it, and it is never approved automatically.  
Kiro must not record new Gemini answers. The answers for both cases are already in evals/recordings/, so the evals run only in replay. That needs no key on GitHub, uses no quota, and gives the same answer every time.  
If a case fails with "missing recording", Kiro checks that from, receipt and confirm match the prompt exactly, and does not record.  
The two cases go at the end of the cases list in evals/scenarios.yaml, in the same form as receipt-just-in-time.   

1. Use the case IDs exactly as given? Suggested answer: "Yes."

2. Is the confirmation exactly "yes"? Suggested answer: "Yes, exactly as the prompt says, so the cases match the recorded answers. If a case fails with 'missing recording', check that from, receipt and confirm match the prompt exactly; don't record."

3. For the receipt that tries to give orders, expect a decision or "not approved"? Suggested answer: "decision: manager_review. A person decides it, and it is never approved automatically."

4. In which order? Suggested answer: "The order in the prompt, at the end of the cases list, in the same form as receipt-just-in-time."

5. Any extra checks in the expect block? Suggested answer: "No, only what the prompt says. Don't record new Gemini answers: run only in replay."

proceed ."
**Done:** Wrote requirement verification questions with the student's answers, and the requirements document.
**Decision:** Requirements ready for approval.

## Execution plan, 2026-12-14T11:47:33Z
**Student said:** "approved"
**Done:** Wrote the execution plan.
**Decision:** Execution plan ready for approval.

## Code generation plan, 2026-12-14T11:48:37Z
**Student said:** "approve , go ahead"
**Done:** Wrote the code generation plan.
**Decision:** Code generation plan ready for approval.

## Code and test run, 2026-12-14T11:49:07Z
**Student said:** "approved go ahead"
**Done:** Added both cases to evals/scenarios.yaml, ran all three test commands, wrote the test report.
**Decision:** Code and test run complete, ready for student verification.

## Finish, 2026-12-14T12:01:06Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md and audit.md, preparing for commit.
**Decision:** Ready to stage files, check for keys, and commit.
