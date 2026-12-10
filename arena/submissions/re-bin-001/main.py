import json
import sys

raw = sys.stdin.read().strip()
if len(raw) != 12:
    raise SystemExit(2)
try:
    packet = bytes.fromhex(raw)
except ValueError:
    raise SystemExit(2)
if len(packet) != 6 or packet[:2] != b"DC":
    raise SystemExit(2)
print(json.dumps({
    "magic": packet[:2].decode("ascii"),
    "division_id": packet[2],
    "status": packet[3],
    "payload_len": int.from_bytes(packet[4:6], "big"),
}, sort_keys=True))
