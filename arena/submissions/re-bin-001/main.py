"""RE-BIN-001: strict binary telemetry frame decoder."""
from __future__ import annotations
import json
import sys

def decode(hex_frame: str) -> dict[str, int | str]:
    compact = "".join(hex_frame.split())
    if len(compact) != 12:
        raise ValueError("frame must contain exactly six bytes")
    try:
        raw = bytes.fromhex(compact)
    except ValueError as exc:
        raise ValueError("frame must be hexadecimal") from exc
    if raw[:2] != b"DC":
        raise ValueError("invalid magic")
    return {
        "magic": raw[:2].decode("ascii"),
        "division_id": raw[2],
        "status": raw[3],
        "payload_len": int.from_bytes(raw[4:6], "big", signed=False),
    }

if __name__ == "__main__":
    print(json.dumps(decode(sys.stdin.read()), separators=(",", ":"), sort_keys=True))
