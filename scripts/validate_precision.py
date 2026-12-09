"""Run the frozen precision suite and aggregate evidence. No threshold fitting."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--output-dir", type=Path, default=ROOT / "results/precision-v2")
parser.add_argument("--summarize-only", action="store_true", help="Verify and summarize saved reports without rerunning physics")
args = parser.parse_args()
out = args.output_dir.resolve()
out.mkdir(parents=True, exist_ok=True)
cases = [
    ("regression", ["--trials", "20", "--seed", "42", "--require-precision"]),
    ("holdout-randomized", ["--trials", "100", "--seed", "20261211", "--randomize", "--require-precision"]),
    ("negative-control", ["--trials", "5", "--seed", "20261212", "--randomize", "--no-grip"]),
]
summary = {"measured_at_utc": datetime.now(timezone.utc).isoformat(),
           "precision_threshold_mm": 2, "required_positive_precision_rate": 1.0,
           "expected_case_count": len(cases), "completed": False, "all_passed": False,
           "note": "Tests only the declared simulated conditions, not real tissue or hardware.", "cases": {}}
source_hash = hashlib.sha256((ROOT / "src/dvrk_pick_place.py").read_bytes()).hexdigest()
for name, options in cases:
    report_path = out / (name + ".json")
    exit_code = 0
    if not args.summarize_only:
        result = subprocess.run([sys.executable, str(ROOT / "src/dvrk_pick_place.py"),
                                 *options, "--output", str(report_path)], cwd=ROOT)
        exit_code = result.returncode
    if not report_path.exists():
        raise SystemExit(f"No report generated for {name}; exit={exit_code}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    expected_count = int(options[options.index("--trials") + 1])
    expected_seed = int(options[options.index("--seed") + 1])
    observed_precision = sum(t["success"] and t["xy_error_mm"] < 2 for t in report["trials"])
    if (report["trial_count"] != expected_count or len(report["trials"]) != expected_count or
            report["precision_successes_2mm"] != observed_precision or report["seed"] != expected_seed or
            report["controller_source_sha256"] != source_hash or
            report["randomized_conditions"] != ("--randomize" in options) or
            report["negative_control"] != ("--no-grip" in options)):
        raise SystemExit(f"Report does not match the frozen suite or current source: {name}")
    passed = (report["successes"] == 0 if name == "negative-control" else
              report["precision_successes_2mm"] == report["trial_count"])
    summary["cases"][name] = {"passed": passed and exit_code == 0,
                               "trial_count": report["trial_count"], "successes": report["successes"],
                               "precision_successes_2mm": report["precision_successes_2mm"],
                               "mean_xy_error_mm": report["mean_xy_error_mm"],
                               "max_xy_error_mm": report["max_xy_error_mm"],
                               "report": report_path.name,
                               "source_sha256": report["controller_source_sha256"]}
    summary["completed"] = len(summary["cases"]) == len(cases)
    summary["all_passed"] = summary["completed"] and all(c["passed"] for c in summary["cases"].values())
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2), flush=True)
raise SystemExit(0 if summary["all_passed"] else 1)
