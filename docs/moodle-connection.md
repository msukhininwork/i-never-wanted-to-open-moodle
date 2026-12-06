# Moodle connection

The goal of the project is in its name: after the agents have graded and the teacher has reviewed, **nobody
has to click through Moodle's grading screens by hand**. This page describes how the write-back works and the
rules that keep it safe. There is no Moodle plugin and no admin token involved: the pipeline drives the same
web pages a teacher uses, through a browser that is already signed in as the teacher.

## Why a browser and not the web-service API

- Teaching assistants usually cannot create API tokens.
- The browser session carries exactly the teacher's permissions, so the pipeline can never do more than the teacher can.
- Every step is visible on screen and can be interrupted.

## Reading (Fetch stage)

1. Open `/mod/assign/view.php?id=<cmid>&action=grading&group=<groupid>` for each group.
2. Collect the file links of each submission (and the submission time, for the lateness rule).
3. Download into one folder per group; stop and report anything that is not an essay (login page, duplicate, wrong file).

## Writing, assignment with quick grading (essays)

`scripts/moodle/quickgrade_fill.js` fills the quick-grading table:

- grade field `quickgrade_<userid>`, feedback field `quickgrade_comments_<userid>`;
- the student is identified by the **e-mail prefix** in the row, never by row position (rows move when you sort or filter);
- cells that already contain a value are skipped (a colleague may have graded some of the students);
- the "Send notifications to students" checkbox (`sendstudentnotifications`) is ticked only when the teacher chose notifications;
- the script **does not press Save**. Saving is a separate, explicit step.

## Writing, manual gradebook items (midterm, final, ...)

Items that are not assignments are edited one student at a time at
`/grade/edit/tree/grade.php?courseid=<id>&itemid=<item>&userid=<uid>`.
Moodle ignores the typed value unless **Overridden** is ticked first, so `scripts/moodle/gradebook_override.js`
ticks `#id_overridden`, then fills `#id_finalgrade`, then submits `#id_submitbutton`.
Item ids and user ids come from the grader report (`/grade/report/grader/index.php?id=<courseid>&group=<groupid>`; the
column headers carry `data-itemid`).

## Verify after saving

1. **Reload the page** (a filled-but-unsaved form looks exactly like a saved one).
2. Run `scripts/moodle/verify_grades.js` with the expected grades; the success condition is an empty `mismatch` and `missing`.
3. Spot-check the gradebook total of a few students: totals recalculate automatically when a component changes.

## Rules learned the hard way

- **Match by e-mail, not by position.** A regex that grabs "the first e-mail-like string" can pick the wrong row's key; use a pattern that
  captures the prefix and check the count of filled rows against the count you expected.
- **Fill, then check the preview, then save.** An off-by-one in a loop once pasted one student's feedback onto another; checking the
  filled table before saving caught it.
- **Never overwrite existing grades silently.** Report them instead.
- **Students never see anything before the teacher releases it.** Grades withheld by integrity flags are simply not in the payload.
- **Dates and late penalties are the teacher's rule, applied before the payload is built**, not something the browser step decides.
- The pipeline never types passwords or approves prompts; the teacher stays signed in.
