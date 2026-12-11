"""Curated task-to-language candidates; not an empirical benchmark ranking."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Iterable


def load_languages() -> list[dict]:
    path = Path(__file__).with_name("language_catalog.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("language catalog is unavailable or invalid") from exc
    if data.get("schema") != "dreamco.language_catalog.v1":
        raise ValueError("unsupported language catalog")
    rows = data.get("languages")
    if not isinstance(rows, list) or not rows:
        raise ValueError("language catalog must contain languages")
    names = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"].strip():
            raise ValueError("invalid language catalog entry")
        if row["name"] in names:
            raise ValueError("duplicate language catalog entry")
        names.add(row["name"])
        for key in ("use_cases", "strengths", "paradigm"):
            values = row.get(key)
            if not isinstance(values, list) or any(not isinstance(value, str) or not value.strip() for value in values):
                raise ValueError(f"invalid {key} in language catalog")
    return rows


def recommend_language(use_case: str, required_traits: Iterable[str] = (), limit: int = 5) -> list[str]:
    if not isinstance(use_case, str) or not use_case.strip():
        raise ValueError("use_case is required")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
        raise ValueError("limit must be an integer from 1 to 20")
    if isinstance(required_traits, str):
        raise ValueError("required_traits must be an iterable of trait strings, not a string")
    required = {trait.strip().lower() for trait in required_traits if isinstance(trait, str) and trait.strip()}
    query = {token.strip(".,:;!?()[]{}") for token in use_case.lower().replace("-", " ").split()}
    ranked = []
    for language in load_languages():
        use_cases = {tag.lower() for tag in language["use_cases"]}
        tags = use_cases | {tag.lower() for tag in language["strengths"] + language["paradigm"]}
        score = 2 * len(query & use_cases) + len(required & tags)
        if score:
            ranked.append((score, language["name"]))
    return [name for _, name in sorted(ranked, key=lambda row: (-row[0], row[1]))[:limit]]
