import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")

REQUEST_LINE_RE = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\[[^\]]+\]\s+"(?P<method>[A-Z]+)\s+(?P<path>\S+)\s+HTTP/\d(?:\.\d)?"'
)


def _ground_truth():
    """Independently recompute the expected report straight from the raw
    log file, using parsing logic that is deliberately written differently
    from solution/solve.py so this isn't just re-running the reference
    implementation against itself."""
    total = 0
    ip_counter = Counter()
    path_counter = Counter()

    for raw_line in LOG_PATH.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        total += 1
        match = REQUEST_LINE_RE.match(line)
        assert match, f"fixture log line did not parse: {line!r}"
        ip_counter[match.group("ip")] += 1
        path_counter[match.group("path")] += 1

    top_count = max(path_counter.values())
    top_paths = {p for p, c in path_counter.items() if c == top_count}

    return {
        "total_requests": total,
        "unique_ips": len(ip_counter),
        "top_paths": top_paths,  # set of acceptable answers in case of a tie
    }


def _load_report():
    assert REPORT_PATH.exists(), f"{REPORT_PATH} was not created"
    assert REPORT_PATH.stat().st_size > 0, f"{REPORT_PATH} is empty"
    try:
        data = json.loads(REPORT_PATH.read_text())
    except json.JSONDecodeError as e:
        raise AssertionError(f"{REPORT_PATH} is not valid JSON: {e}")
    assert isinstance(data, dict), "report.json must contain a JSON object"
    return data


def test_report_has_expected_schema():
    data = _load_report()
    expected_keys = {"total_requests", "unique_ips", "top_path"}
    assert set(data.keys()) == expected_keys, (
        f"report.json must contain exactly {expected_keys}, got {set(data.keys())}"
    )
    assert isinstance(data["total_requests"], int), "total_requests must be an integer"
    assert isinstance(data["unique_ips"], int), "unique_ips must be an integer"
    assert isinstance(data["top_path"], str), "top_path must be a string"


def test_total_requests_is_correct():
    data = _load_report()
    truth = _ground_truth()
    assert data["total_requests"] == truth["total_requests"], (
        f"expected total_requests={truth['total_requests']}, "
        f"got {data['total_requests']}"
    )


def test_unique_ips_is_correct():
    data = _load_report()
    truth = _ground_truth()
    assert data["unique_ips"] == truth["unique_ips"], (
        f"expected unique_ips={truth['unique_ips']}, got {data['unique_ips']}"
    )


def test_top_path_is_correct():
    data = _load_report()
    truth = _ground_truth()
    assert data["top_path"] in truth["top_paths"], (
        f"expected top_path to be one of {sorted(truth['top_paths'])}, "
        f"got {data['top_path']!r}"
    )
