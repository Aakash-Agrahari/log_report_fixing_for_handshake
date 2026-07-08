#!/bin/bash
set -u

# pytest + pytest-json-report are baked into the environment image
# (environment/Dockerfile).
LOGS_DIR="/logs/verifier"
mkdir -p "$LOGS_DIR"

pytest /tests/test_outputs.py -rA \
    --json-report --json-report-file="$LOGS_DIR/.pytest_report.json"
PYTEST_EXIT=$?

# Convert the pytest-json-report summary into a minimal CTRF report.
python3 - "$LOGS_DIR/.pytest_report.json" "$LOGS_DIR/ctrf.json" <<'PYEOF'
import json
import sys
import time

src, dst = sys.argv[1], sys.argv[2]
with open(src) as f:
    report = json.load(f)

status_map = {
    "passed": "passed",
    "failed": "failed",
    "error": "failed",
    "skipped": "skipped",
}

tests = []
for t in report.get("tests", []):
    tests.append({
        "name": t.get("nodeid", "unknown"),
        "status": status_map.get(t.get("outcome", "failed"), "other"),
        "duration": int(t.get("duration", 0) * 1000),
    })

summary = report.get("summary", {})
ctrf = {
    "reportFormat": "CTRF",
    "specVersion": "0.0.0",
    "generatedBy": "pytest-json-report+converter",
    "results": {
        "tool": {"name": "pytest"},
        "summary": {
            "tests": summary.get("total", len(tests)),
            "passed": summary.get("passed", 0),
            "failed": summary.get("failed", 0) + summary.get("error", 0),
            "pending": 0,
            "skipped": summary.get("skipped", 0),
            "other": 0,
            "start": int(report.get("created", time.time())),
            "stop": int(report.get("created", time.time())),
        },
        "tests": tests,
    },
}

with open(dst, "w") as f:
    json.dump(ctrf, f, indent=2)
PYEOF

if [ "$PYTEST_EXIT" -eq 0 ]; then
  echo 1 > "$LOGS_DIR/reward.txt"
else
  echo 0 > "$LOGS_DIR/reward.txt"
fi

exit 0
