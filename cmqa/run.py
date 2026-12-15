"""Run the automated checks on a folder of captures and write a test report.

    python -m cmqa.run assets            # check everything, write reports/
    python -m cmqa.run assets --score    # also score results against assets/manifest.json

Outputs:
    reports/results.json   machine-readable results (input for the Claude Code triage agent)
    reports/report.md      human-readable test report for engineers and managers
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from cmqa.checks import CHECKS, SUFFIX_KIND


def run(folder: Path) -> list[dict]:
    results = []
    for path in sorted(p for p in folder.rglob("*") if p.suffix.lower() in SUFFIX_KIND):
        kind = SUFFIX_KIND[path.suffix.lower()]
        t0 = time.perf_counter()
        findings = CHECKS[kind](path)
        results.append({
            "file": path.relative_to(folder).as_posix(),
            "kind": kind,
            "status": "fail" if findings else "pass",
            "findings": [f.to_dict() for f in findings],
            "seconds": round(time.perf_counter() - t0, 3),
        })
    return results


def score(results: list[dict], manifest: dict) -> dict:
    """Compare detected finding ids with the defects planted in each file."""
    expected = {c["file"]: set(c["expected_defects"]) for c in manifest["cases"]}
    tp = fp = fn = 0
    misses, false_alarms = [], []
    for r in results:
        if r["file"] not in expected:
            continue
        got = {f["id"] for f in r["findings"]}
        want = expected[r["file"]]
        tp += len(got & want)
        for d in want - got:
            fn += 1
            misses.append(f"{r['file']}: {d}")
        for d in got - want:
            fp += 1
            false_alarms.append(f"{r['file']}: {d}")
    return {"planted": tp + fn, "detected": tp, "missed": misses, "false_alarms": false_alarms,
            "detection_rate": round(tp / (tp + fn), 3) if tp + fn else None}


def markdown(results: list[dict], scoring: dict | None) -> str:
    n_fail = sum(r["status"] == "fail" for r in results)
    lines = ["# Camera media test report", "",
             f"**{len(results)} files checked · {len(results) - n_fail} pass · {n_fail} fail**", ""]
    if scoring:
        lines += ["## Suite accuracy (against planted defects)", "",
                  f"- Detected {scoring['detected']} of {scoring['planted']} planted defects "
                  f"({scoring['detection_rate']:.0%})",
                  f"- Missed: {', '.join(scoring['missed']) or 'none'}",
                  f"- False alarms: {', '.join(scoring['false_alarms']) or 'none'}", ""]
    lines += ["## Results", "", "| File | Type | Result | Findings |", "|---|---|---|---|"]
    for r in results:
        found = "<br>".join(f"**{f['severity']}** `{f['id']}`: {f['message']}" for f in r["findings"]) or "—"
        lines.append(f"| `{r['file']}` | {r['kind']} | {'❌ fail' if r['findings'] else '✅ pass'} | {found} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--out", type=Path, default=Path("reports"))
    ap.add_argument("--score", action="store_true", help="score against <folder>/manifest.json")
    args = ap.parse_args()

    results = run(args.folder)
    scoring = None
    if args.score:
        scoring = score(results, json.loads((args.folder / "manifest.json").read_text()))

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(json.dumps({"results": results, "scoring": scoring}, indent=2))
    (args.out / "report.md").write_text(markdown(results, scoring))

    n_fail = sum(r["status"] == "fail" for r in results)
    print(f"{len(results)} files · {len(results) - n_fail} pass · {n_fail} fail  →  {args.out}/report.md")
    if scoring:
        print(f"suite detected {scoring['detected']}/{scoring['planted']} planted defects, "
              f"{len(scoring['false_alarms'])} false alarm(s)")
        if scoring["missed"] or scoring["false_alarms"]:
            sys.exit(1)


if __name__ == "__main__":
    main()
