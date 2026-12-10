"""VC-INDEX-001: deterministic cosine top-k indexer."""
from __future__ import annotations
import json
import math
import sys

def solve(text: str) -> list[dict[str, float | str]]:
    lines = [line.split() for line in text.splitlines() if line.strip()]
    dim, k = map(int, lines[0])
    if dim != 3 or k < 1 or len(lines) < 3:
        raise ValueError("expected three-dimensional vectors and positive k")
    query = [float(value) for value in lines[1]]
    if len(query) != dim or not all(math.isfinite(x) for x in query):
        raise ValueError("invalid query vector")
    qnorm = math.sqrt(sum(x * x for x in query))
    rows = []
    for fields in lines[2:]:
        if len(fields) != dim + 1:
            raise ValueError("invalid vector row")
        identifier = fields[0]
        vector = [float(value) for value in fields[1:]]
        if not all(math.isfinite(x) for x in vector):
            raise ValueError("non-finite vector")
        norm = math.sqrt(sum(x * x for x in vector))
        score = 0.0 if qnorm == 0.0 or norm == 0.0 else sum(a*b for a,b in zip(query, vector)) / (qnorm * norm)
        rows.append((identifier, score))
    rows.sort(key=lambda item: (-item[1], item[0]))
    return [{"id": identifier, "score": round(score, 6)} for identifier, score in rows[:k]]

if __name__ == "__main__":
    print(json.dumps(solve(sys.stdin.read()), separators=(",", ":"), sort_keys=True))
