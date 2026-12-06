/*
 * quickgrade_fill.js — fill Moodle's "Quick grading" table from a JSON map. Paste into the browser console
 * (or run through a browser-automation tool) on:
 *   /mod/assign/view.php?id=<cmid>&action=grading[&group=<groupid>]
 * with "Quick grading" enabled in the assignment's grading options.
 *
 * It only FILLS the fields. It does not press Save: a human (or a later, explicit step) does that.
 *
 * Safety rules baked in:
 *   - A cell that already holds a value is never overwritten (ONLY_IF_EMPTY), so grades entered by
 *     another teacher survive.
 *   - Students are matched by the e-mail prefix found in the row (the part before @), never by row order.
 *   - Everything that was skipped or not found is reported, so nothing is silently lost.
 *
 * Input: edit PAYLOAD. Keys are e-mail prefixes; values are { grade: number, feedback: string }.
 * Build it from the gradebook export with scripts/build_payload.py. Do not commit real payloads.
 */
(function () {
  const PAYLOAD = {
    // "firstname.lastname": { grade: 12, feedback: "Student-facing comment ..." },
  };
  const ONLY_IF_EMPTY = true;
  const NOTIFY_STUDENTS = true; // ticks "Send notifications to students" (id/name: sendstudentnotifications)

  const report = { filled: [], skippedHasValue: [], notFound: [], unmatchedRows: [] };
  const seen = new Set();

  document.querySelectorAll('tr[id^="mod-assign-grading-r"], table.generaltable tbody tr').forEach((tr) => {
    const gradeInput = tr.querySelector('input[name^="quickgrade_"]:not([name^="quickgrade_comments_"])');
    if (!gradeInput) return;
    const userid = gradeInput.name.replace('quickgrade_', '');
    const commentBox = tr.querySelector('[name="quickgrade_comments_' + userid + '"]');

    // Identify the student by the e-mail prefix in the row text.
    const m = tr.innerText.match(/([\w.\-]+)@[\w.\-]+/);
    const key = m && m[1].toLowerCase();
    if (!key) { report.unmatchedRows.push(userid); return; }
    const item = PAYLOAD[key];
    if (!item) return;
    seen.add(key);

    const hasValue = gradeInput.value.trim() !== '' || (commentBox && commentBox.value.trim() !== '');
    if (ONLY_IF_EMPTY && hasValue) { report.skippedHasValue.push(key); return; }

    const setNative = (el, v) => {
      const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, v);
      el.dispatchEvent(new Event('input', { bubbles: true }));
      el.dispatchEvent(new Event('change', { bubbles: true }));
    };
    if (item.grade != null) setNative(gradeInput, String(item.grade));
    if (commentBox && item.feedback) setNative(commentBox, item.feedback);
    report.filled.push(key);
  });

  Object.keys(PAYLOAD).forEach((k) => { if (!seen.has(k)) report.notFound.push(k); });

  const notify = document.querySelector('[name="sendstudentnotifications"]');
  if (notify && NOTIFY_STUDENTS) notify.checked = true;

  console.log(JSON.stringify(report, null, 1));
  return report;
})();
