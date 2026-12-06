/*
 * verify_grades.js — read back what Moodle actually stored and compare it with what you meant to write.
 * Run it AFTER A FULL PAGE RELOAD of the grading table, never on the page you just filled in:
 * a filled-but-unsaved form looks identical to a saved one.
 *
 * Works on the assignment quick-grading table. Edit EXPECTED (e-mail prefix -> grade).
 * Prints mismatches and missing students; an empty "mismatch" list is the success condition.
 */
(function () {
  const EXPECTED = {
    // "firstname.lastname": 12,
  };
  const actual = {};
  document.querySelectorAll('input[name^="quickgrade_"]:not([name^="quickgrade_comments_"])').forEach((inp) => {
    const tr = inp.closest('tr');
    const m = tr && tr.innerText.match(/([\w.\-]+)@[\w.\-]+/);
    if (m) actual[m[1].toLowerCase()] = inp.value.trim();
  });
  const mismatch = [], missing = [];
  Object.keys(EXPECTED).forEach((k) => {
    if (!(k in actual)) { missing.push(k); return; }
    if (Number(actual[k].replace(',', '.')) !== Number(EXPECTED[k])) mismatch.push({ student: k, expected: EXPECTED[k], actual: actual[k] });
  });
  const out = { checked: Object.keys(EXPECTED).length, mismatch, missing };
  console.log(JSON.stringify(out, null, 1));
  return out;
})();
