# The Journal (gradebook app)

`journal/index.html` is a single-file app (plain HTML/CSS/JS, no build step). It was written to run as a Claude
artifact: the page declares two document collections and Claude's artifact runtime stores them. It holds
**no student data**; the data lives in the store and never in this repository.

## Why it exists

Marks come from several places (a teacher clicking through seminars, the agents' essay grades, midterm and final
sheets). The Journal is the one place where all of them are visible per group, editable on a phone in the classroom,
and **reviewed by a human before anything goes to Moodle**.

## Data model

Collection `students` — one document per student: `email`, `first`, `last`, `group` (e.g. `PR5`), `program`, `photo`
(base64 JPEG without the common header). The document id is the e-mail prefix.

Collection `scores` — one document per student, same id:

| field | meaning | range |
|---|---|---|
| `p1`…`p10` | seminar participation, per class | 0, 0.5, 1, 1.5, 2 |
| `a<N>` | student was absent in class N (only if `p<N>` is empty) | true |
| `q1`, `q2` | quizzes | 0–2 |
| `mid` | midterm | 0–20 |
| `deb` | debates | 0–8 |
| `essay` | final essay grade (after the human decision) | 0–15 |
| `essayraw` | the agents' raw mean, kept for audit | number |
| `essayai` | AI-risk percentage from the integrity agent | 0–100 |
| `essayfb` | student-facing feedback | text |
| `essaynote` | teacher-only note (concerns, evidence) | text |
| `essaychecked` | **Human checked**: the teacher confirmed this essay | true |
| `final` | final exam | 0–25 |

## Views

Class (quick 0–2 buttons per student, "mark all absent"), Quizzes, Midterm, Debates, Essay, AI risk, Essay comments
(feedback + teacher note + the *Human checked* toggle), Final, and an all-grades table with a CSV copy.
Numeric views are generated from the `NUMV` table at the top of the script; adding an assessment means adding one line there
and one button.

## Behaviour worth copying

- Saves are chained per student, so quick taps never overwrite each other.
- Typing in a text field never gets interrupted by a live-update re-render.
- Re-tapping the selected score clears it.
- A read-only mode is shown automatically for viewers without write permission.
- Only whitelisted fields are written back (see `persist`).

## Using it elsewhere

Replace the groups, the `DAYS` array and the `NUMV` maxima, publish the page as an artifact, and have your assistant load the
class list into `students`. Any other store with the same two collections would work with a small change to `start()`.
