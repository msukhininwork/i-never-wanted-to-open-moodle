# Architecture notes

```
LMS ─► Fetch ─► Convert ─► Grade x3 ─► Aggregate ─► Integrity ─► Journal (human review) ─► Moodle write-back ─► Verify
```

- Each agent writes JSON files to its own results folder; the orchestrator only reads files, so agents never share context.
- One folder per group keeps raw files, extracted text and links side by side.
- **The Journal** (`journal/`, see [journal.md](journal.md)) is where the numbers meet the human: agents' essay grades, AI-risk
  percentages and feedback are loaded as separate fields, the teacher edits them, and ticks *Human checked*.
- **The Moodle connection** (see [moodle-connection.md](moodle-connection.md)) is driven through the browser the teacher is already signed in to:
  fill quick-grading rows by e-mail prefix, never overwrite existing values, save explicitly, reload, verify.
- Only what the teacher has checked is written to Moodle; flagged essays are withheld until the teacher decides.
- Concurrency: a shared helper script overwritten by parallel agents once caused a benign error; give each agent a private scratch name.
- Deleting files may be disabled for agents; leftover helper scripts are expected and harmless.
- Statistics (midterm vs final on one scale) are computed from the Journal's CSV copy: divide each mark by its maximum,
  compare distributions per group with the same method for both exams.
