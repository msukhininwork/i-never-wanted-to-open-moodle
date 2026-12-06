# Orchestrator

1. Fetch submissions per group into data/<group>/original/<student>/.
2. Run scripts/convert.py and scripts/scan_links.py; stop and report non-essays (login pages, duplicates, wrong files).
3. Split essays into batches; launch 3 independent grader runs per batch in parallel.
4. Verify every essay has 3 result files; run scripts/aggregate.py; list outliers (spread >= 3).
5. Launch the integrity agent over all essays.
6. Build the report; withhold grades of flagged essays; load grades, feedback and AI-risk into the Journal.
7. After the teacher ticks "Human checked", build the payload (scripts/build_payload.py) and fill Moodle with scripts/moodle/quickgrade_fill.js (skip cells that already have a value; do not press Save without the teacher's go-ahead).
8. Reload and run scripts/moodle/verify_grades.js; report any mismatch.
