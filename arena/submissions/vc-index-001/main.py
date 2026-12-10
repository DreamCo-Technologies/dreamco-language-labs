import json
import math
import sys

tokens = sys.stdin.read().split()
if len(tokens) < 2:
    raise SystemExit(2)
dimension, top_k = int(tokens[0]), int(tokens[1])
if dimension < 1 or dimension > 64 or top_k < 1:
    raise SystemExit(2)
cursor = 2
query = [float(value) for value in tokens[cursor:cursor + dimension]]
cursor += dimension
if len(query) != dimension:
    raise SystemExit(2)
query_norm = math.sqrt(sum(value * value for value in query))
rows = []
while cursor < len(tokens):
    identifier = tokens[cursor]
    cursor += 1
    vector = [float(value) for value in tokens[cursor:cursor + dimension]]
    cursor += dimension
    if len(vector) != dimension:
        raise SystemExit(2)
    norm = math.sqrt(sum(value * value for value in vector))
    dot = sum(a * b for a, b in zip(query, vector))
    score = 0.0 if norm == 0.0 or query_norm == 0.0 else dot / (query_norm * norm)
    rows.append((identifier, score))
rows.sort(key=lambda item: (-item[1], item[0]))
print(json.dumps(
    [{"id": identifier, "score": round(score, 6)} for identifier, score in rows[:top_k]],
    separators=(",", ":"),
))
