/*
 * gradebook_override.js — set one student's grade for one gradebook item through Moodle's own edit form.
 * Use it for items that are NOT an assignment with quick grading (manual items such as a midterm or a final).
 *
 * Open (in the browser, signed in as a teacher):
 *   /grade/edit/tree/grade.php?courseid=<courseid>&itemid=<itemid>&userid=<userid>
 * then run this snippet. It ticks "Overridden" FIRST (Moodle ignores the value otherwise), types the
 * grade, and submits the form. One page = one student, so loop over students in your automation layer
 * and verify with verify_grades.js afterwards.
 */
(async function (GRADE) {
  const overridden = document.querySelector('#id_overridden');
  const finalgrade = document.querySelector('#id_finalgrade');
  if (!finalgrade) throw new Error('Not a gradebook edit page (no #id_finalgrade).');
  if (overridden && !overridden.checked) overridden.click();
  finalgrade.value = String(GRADE);
  finalgrade.dispatchEvent(new Event('input', { bubbles: true }));
  finalgrade.dispatchEvent(new Event('change', { bubbles: true }));
  document.querySelector('#id_submitbutton').click();
})(/* GRADE */ 0);
