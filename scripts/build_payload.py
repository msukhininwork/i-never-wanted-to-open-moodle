#!/usr/bin/env python3
"""Turn the gradebook export (CSV from the Journal's "Save a copy" button) or a results.json
into the PAYLOAD object that scripts/moodle/quickgrade_fill.js expects.

Usage:
    python3 build_payload.py grades.csv --column "Есе" --group PR6 > payload.json

Only students that have a value in the chosen column are included; empty cells are never written,
so Moodle keeps whatever a colleague has already entered.
The payload is keyed by e-mail prefix (the part before @). Keep payloads out of git.
"""
import argparse, csv, json, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_file")
    ap.add_argument("--column", required=True, help="header of the grade column, e.g. 'Есе' or 'Фінал'")
    ap.add_argument("--group", help="only this group (value of the 'Група' column)")
    ap.add_argument("--feedback-json", help="optional JSON {email_prefix: feedback text}")
    args = ap.parse_args()

    feedback = json.load(open(args.feedback_json, encoding="utf-8")) if args.feedback_json else {}
    payload = {}
    with open(args.csv_file, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if args.group and row.get("Група") != args.group:
                continue
            raw = (row.get(args.column) or "").strip().replace(",", ".")
            if raw == "":
                continue
            key = row["Email"].split("@")[0].lower()
            payload[key] = {"grade": float(raw) if "." in raw else int(raw)}
            if key in feedback:
                payload[key]["feedback"] = feedback[key]
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
