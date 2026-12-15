"""VC-LOG-001: deterministic JSONL event normalization."""
from __future__ import annotations

import json
import math
import sys
from typing import Any

MAX_LINE_BYTES = 65_536
MAX_TOTAL_INPUT_BYTES = 16_777_216
MAX_INPUT_LINES = 100_000


def ascii_strip(value: str) -> str:
    return value.strip(" \t\r\n\v\f")


def is_scalar(value: Any) -> bool:
    max_safe_number = 9_007_199_254_740_991
    if value is None or isinstance(value, (str, bool)):
        return True
    if isinstance(value, int):
        return abs(value) <= max_safe_number
    return isinstance(value, float) and math.isfinite(value) and abs(value) <= max_safe_number

def is_canonical_timestamp(value: str) -> bool:
    if len(value) != 27 or not value.isascii():
        return False
    separators = {4: "-", 7: "-", 10: "T", 13: ":", 16: ":", 19: ".", 26: "Z"}
    for index, character in enumerate(value):
        if index in separators:
            if character != separators[index]:
                return False
        elif character < "0" or character > "9":
            return False
    year, month, day = int(value[0:4]), int(value[5:7]), int(value[8:10])
    hour, minute, second = int(value[11:13]), int(value[14:16]), int(value[17:19])
    if year < 1 or not 1 <= month <= 12 or hour > 23 or minute > 59 or second > 59:
        return False
    leap_year = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_days = [31, 29 if leap_year else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= day <= month_days[month - 1]


def reject_constant(_value: str):
    raise ValueError("invalid_json")


def normalize_event_lines(lines: list[str]) -> dict[str, Any]:
    accepted: dict[str, tuple[dict[str, Any], str]] = {}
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
        if not is_canonical_timestamp(timestamp):
            malformed.append({
                "line": line_number,
                "error": "timestamp_must_be_canonical_utc_microseconds",
            })
            continue
        normalized.update(event_id=event_id, timestamp=timestamp, event_type=event_type)
        valid_count += 1
        canonical_json = json.dumps(
            normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        previous = accepted.get(event_id)
        if (
            previous is None
            or timestamp > previous[0]["timestamp"]
            or (timestamp == previous[0]["timestamp"] and canonical_json > previous[1])
        ):
            accepted[event_id] = (normalized, canonical_json)

    records = sorted(
        (item[0] for item in accepted.values()),
        key=lambda row: (row["timestamp"], row["event_id"]),
    )
    return {
        "records": records,
        "malformed": malformed,
        "duplicate_ids_resolved": valid_count - len(records),
    }


def read_bounded_lines() -> list[str] | None:
    chunks: list[bytes] = []
    total_bytes = 0
    line_bytes = 0
    line_count = 0
    pending_line = False
    while True:
        chunk = sys.stdin.buffer.read(64 * 1024)
        if not chunk:
            break
        total_bytes += len(chunk)
        if total_bytes > MAX_TOTAL_INPUT_BYTES:
            return None
        for byte in chunk:
            if byte == 0x0A:
                line_count += 1
                line_bytes = 0
                pending_line = False
                if line_count > MAX_INPUT_LINES:
                    return None
            else:
                pending_line = True
                line_bytes += 1
                if line_bytes > MAX_LINE_BYTES:
                    return None
        chunks.append(chunk)
    if pending_line:
        line_count += 1
    if line_count > MAX_INPUT_LINES:
        return None
    try:
        text = b"".join(chunks).decode("utf-8")
    except UnicodeDecodeError:
        return None
    if not text:
        return []
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()
    return lines


def main() -> int:
    lines = read_bounded_lines()
    if lines is None:
        return 2
    result = normalize_event_lines(lines)
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
