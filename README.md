# I never wanted to open Moodle

[Українською нижче / Ukrainian version: [README.uk.md](README.uk.md)]

A teaching assistant's toolkit for grading a few dozen short student essays without living inside the LMS. LLM agents collect the submissions, grade every essay **three times independently**, run a separate **integrity check**, and hand the results to a small **gradebook app (the Journal)**. After a human has reviewed them, the grades and feedback are **written back to Moodle automatically**, and verified.

> Design goal: save the TA the mechanical work (collecting files, reading every essay three times, spotting hidden links, typing grades into forms) while keeping every decision that affects a student **reviewable and reversible** by a human.

## Pipeline

```
 Moodle ─► 1 Fetch ─► 2 Convert ─► 3 Grade x3 ─► 4 Aggregate ─► 5 Integrity ─► Journal ─► Human check ─► Moodle write-back ─► Verify
          (browser)   (txt+links)   (3 agents)    (mean, spread)  (links+text %)  (all marks)  ("checked")    (grades+feedback)     (reload, compare)
```

| Stage | What it does | Output |
|---|---|---|
| Orchestrator | Runs stages in order, checks that every essay has all outputs | run log |
| 1 Fetch | Downloads all submissions per group, unpacks them into one folder per group | `group/original/<student>/` |
| 2 Convert | docx/pdf to text; keeps **hidden hyperlink targets** (anchors that hide the real URL) | `text/`, `links/` |
| 3 Grade | 3 independent agents per essay, same rubric and calibration examples, no access to each other's results | `results/agentN/*.json` |
| 4 Aggregate | Mean of the three grades, spread, outliers, penalties, calibration | `means.json` |
| 5 Integrity | Separate agent: AI markers in links, ad redirects, AI-use disclosures, probability the prose is generated, with quoted evidence | `results/ai_check/*.json` |
| Journal | One place for participation, quizzes, midterm, debates, essay (grade, feedback, AI risk, teacher note), final | [journal/](journal/) |
| Human check | The teacher edits, decides on flagged essays and ticks **Human checked** | |
| Moodle write-back | Fills the quick-grading table and the gradebook, optionally notifying students | [scripts/moodle/](scripts/moodle/) |
| Verify | Reload, read back what Moodle stored, compare with what was meant | `verify_grades.js` |

## Principles

- **Independence.** The three graders never read each other's output; the integrity agent never reads grades.
- **Mean, but visible spread.** The grade is the mean of three; large disagreement is reported, not hidden.
- **Signals, not verdicts.** AI-likelihood is a calibrated heuristic with quoted evidence. It is a reason for a conversation with the student, never proof.
- **Flags are withheld, not punished.** Essays with integrity flags or missing sources get no grade automatically; the teacher decides.
- **Human release.** Nothing reaches students until the TA has reviewed it (*Human checked*).
- **Never overwrite silently.** Existing Moodle grades (a colleague may have graded some students) are skipped and reported.
- **Same permissions as the teacher.** No admin token, no plugin: the pipeline drives the pages a teacher uses, in a browser that is already signed in.
- **No PII in the repo.** Data, results, payloads and credentials are git-ignored; prompts, rubric and code are generic.

## Repo layout

- `prompts/` – orchestrator, grader and integrity-agent prompts (generic).
- `config/rubric.example.yaml` – scale, penalties, late rules, flags, calibration and release rules as values.
- `scripts/convert.py` – docx/pdf to text, keeps hyperlink targets.
- `scripts/scan_links.py` – word count of the main body and AI markers in links.
- `scripts/aggregate.py` – mean, spread, outliers.
- `scripts/build_payload.py` – Journal CSV to the JSON the Moodle fill script consumes.
- `scripts/moodle/` – `quickgrade_fill.js`, `gradebook_override.js`, `verify_grades.js` (browser snippets).
- `journal/index.html` – the Journal, a single-file gradebook app (no student data inside).
- `docs/` – [architecture](docs/architecture.md), [Journal data model](docs/journal.md), [Moodle connection](docs/moodle-connection.md).

## Quick start

```bash
python3 scripts/convert.py data/group_a          # expects data/group_a/original/<student>/<file>
python3 scripts/scan_links.py data/group_a > data/group_a/scan.json
# run 3 grader agents (prompts/grader.md) and 1 integrity agent (prompts/integrity.md)
python3 scripts/aggregate.py results/ > means.json
# review in the Journal, export a CSV copy, then:
python3 scripts/build_payload.py grades.csv --column "Essay" --group G1 > payload.json
# paste payload.json into scripts/moodle/quickgrade_fill.js on the Moodle grading page, check the table, Save,
# reload and run scripts/moodle/verify_grades.js
```

Requires Python 3.9+ and `pdftotext` (poppler) for PDF files.

## Lessons learned

- Hidden hyperlinks are the most reliable AI trace, so the converter must keep link targets, not only visible text.
- Heading detection for the "sources" section must be case-insensitive and tolerate a heading glued to the last sentence; otherwise word counts and "no sources" flags are wrong.
- Three agents agreed within 1-2 points in about 95% of essays; the few large disagreements were exactly the essays that deserve a human look.
- Agents cannot verify post-training-cutoff facts; those need a web-search step or manual checking.
- Match students by e-mail, not by row position, and **verify after a reload**: a filled-but-unsaved form looks like a saved one.
- Feedback pasted onto the wrong student is the worst failure; check the filled table before saving.

## License

MIT
