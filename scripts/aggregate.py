#!/usr/bin/env python3
"""Aggregate grader outputs: mean, spread, outliers.

Usage: python3 aggregate.py <results_dir> [--outlier 3] > means.json
Expects <results_dir>/agent1|agent2|agent3/<group>/<student>.json with a numeric "grade".
"""
import glob, json, os, sys


def main(root, outlier=3):
    grades = {}
    for f in glob.glob(os.path.join(root, "agent*", "*", "*.json")):
        parts = f.split(os.sep)
        key = parts[-2] + "/" + os.path.basename(f)[:-5]
        grades.setdefault(key, {})[parts[-3]] = json.load(open(f)).get("grade")
    out, problems = {}, []
    for key, per in sorted(grades.items()):
        vals = list(per.values())
        if len(vals) < 3 or None in vals:
            problems.append(key)
            continue
        out[key] = {"grades": vals, "mean": round(sum(vals) / len(vals), 2), "spread": max(vals) - min(vals)}
    for key, v in out.items():
        v["review"] = v["spread"] >= outlier
    json.dump({"essays": out, "incomplete": problems}, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    args = sys.argv[1:]
    thr = int(args[args.index("--outlier") + 1]) if "--outlier" in args else 3
    main(args[0], thr)
