"""VC-LOG-001: deterministic JSONL event normalization."""
from __future__ import annotations

import json
import math
import sys
from typing import Any

MAX_LINE_BYTES = 65_536


def ascii_strip(value: str) -> str:
    return value.strip(" \t\r\n\v\f")


def is_scalar(value: Any) -> bool:
    max_safe_number = 9_007_199_254_740_991
    if value is None or isinstance(value, (str, bool)):
        return True
    if isinstance(value, int):
        return abs(value) <= max_safe_number
    return isinstance(value, float) and math.isfinite(value) and abs(value) <= max_safe_number


def reject_constant(_value: str):
    raise ValueError("invalid_json")


def normalize_event_lines(lines: list[str]) -> dict[str, Any]:
    accepted: dict[str, dict[str, Any]] = {}
    malformed: list[dict[str, Any]] = []
    valid_count = 0

    for line_number, line in enumerate(lines, 1):
        if len(line.encode("utf-8")) > MAX_LINE_BYTES:
            malformed.append({"line": line_number, "error": "line_exceeds_size_limit"})
            continue
        try:
            row = json.loads(line, parse_constant=reject_constant)
        except (json.JSONDecodeError, ValueError, TypeError):
            malformed.append({"line": line_number, "error": "invalid_json"})
            continue
        if not isinstance(row, dict):
            malformed.append({"line": line_number, "error": "record_must_be_object"})
            continue

        normalized = {
            ascii_strip(str(key)): value
            for key, value in row.items()
            if ascii_strip(str(key))
        }
        if any(not is_scalar(value) for value in normalized.values()):
            malformed.append({"line": line_number, "error": "optional_fields_must_be_scalar"})
            continue

        required = [normalized.get("event_id"), normalized.get("timestamp"), normalized.get("event_type")]
        if any(
            not isinstance(value, str)
            or not ascii_strip(value)
            or not ascii_strip(value).isascii()
            or any(ord(character) < 0x20 or ord(character) == 0x7f for character in ascii_strip(value))
            for value in required
        ):
            malformed.append({
                "line": line_number,
                "error": "required_fields_must_be_nonempty_ascii_strings",
            })
            continue

        event_id, timestamp, event_type = (
            ascii_strip(required[0]),
            ascii_strip(required[1]),
            ascii_strip(required[2]).lower(),
        )
        normalized.update(event_id=event_id, timestamp=timestamp, event_type=event_type)
        valid_count += 1
        previous = accepted.get(event_id)
        if previous is None or timestamp > previous["timestamp"]:
            accepted[event_id] = normalized

    records = sorted(accepted.values(), key=lambda row: (row["timestamp"], row["event_id"]))
    return {
        "records": records,
        "malformed": malformed,
        "duplicate_ids_resolved": valid_count - len(records),
    }


def main() -> int:
    lines = sys.stdin.read().splitlines()
    result = normalize_event_lines(lines)
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
