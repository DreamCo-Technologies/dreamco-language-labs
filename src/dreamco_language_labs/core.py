"""Evidence-aware language recommendations and Buddy mission authentication."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
import shutil
from typing import Any

SCHEMA = "dreamco.buddy_envelope.v1"


@dataclass(frozen=True)
class LanguageProfile:
    name: str
    tasks: tuple[str, ...]
    strengths: tuple[str, ...]
    tradeoffs: tuple[str, ...]
    toolchain: str
    maturity: str = "established"


PROFILES = (
    LanguageProfile("C", ("embedded", "systems", "realtime"), ("small runtime", "predictable memory", "direct hardware access"), ("manual memory safety", "higher implementation cost"), "cc"),
    LanguageProfile("C++", ("systems", "inference", "graphics", "realtime"), ("native performance", "large ecosystem", "hardware acceleration"), ("complexity", "memory-safety discipline required"), "c++"),
    LanguageProfile("Rust", ("systems", "security", "services", "embedded"), ("memory safety", "concurrency safety", "native performance"), ("smaller legacy ecosystem in some domains", "learning curve"), "rustc"),
    LanguageProfile("Python", ("data", "ml", "automation", "research", "prototyping"), ("fast iteration", "scientific ecosystem", "readability"), ("runtime overhead", "packaging discipline"), "python"),
    LanguageProfile("Go", ("services", "cloud", "networking", "operations"), ("simple deployment", "concurrency", "fast builds"), ("less flexible generics/metaprogramming than some languages", "GC runtime"), "go"),
    LanguageProfile("Swift", ("apple", "mobile", "systems", "client"), ("Apple platform integration", "strong type system", "performance"), ("platform-specific build requirements", "smaller cross-platform server ecosystem"), "swift"),
    LanguageProfile("Kotlin", ("android", "jvm", "services"), ("Android ecosystem", "JVM interoperability", "null safety"), ("JVM/Android runtime requirements", "build tooling"), "kotlinc"),
    LanguageProfile("TypeScript", ("web", "fullstack", "tools", "api"), ("web ecosystem", "typed JavaScript", "shared client/server code"), ("JavaScript runtime semantics", "dependency supply-chain review"), "tsc"),
)


@dataclass(frozen=True)
class BuddyEnvelope:
    task_id: str
    target_repository: str
    objective: str
    issued_at: str
    inputs: dict[str, Any]
    signature: str = ""
    schema: str = SCHEMA


def _canonical(value: BuddyEnvelope) -> bytes:
    payload = asdict(value)
    payload.pop("signature", None)
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sign_envelope(value: BuddyEnvelope, key: bytes) -> BuddyEnvelope:
    if not key:
        raise ValueError("HMAC key is required")
    signature = hmac.new(key, _canonical(value), hashlib.sha256).hexdigest()
    return BuddyEnvelope(**{**asdict(value), "signature": signature})


def verify_envelope(value: BuddyEnvelope, key: bytes, repository: str) -> bool:
    if (
        not key
        or value.schema != SCHEMA
        or value.target_repository != repository
        or not value.task_id.strip()
        or not value.objective.strip()
        or len(value.objective) > 8000
    ):
        return False
    expected = hmac.new(key, _canonical(value), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, value.signature)


def recommend_languages(task: str, constraints: set[str] | None = None) -> list[dict[str, Any]]:
    task = task.strip().lower()
    if not task:
        raise ValueError("task is required")
    constraints = constraints or set()
    ranked = []
    for profile in PROFILES:
        if task not in profile.tasks:
            continue
        if "no_native_compiler" in constraints and profile.toolchain in {"cc", "c++", "rustc"}:
            continue
        ranked.append(
            {
                "language": profile.name,
                "toolchain": profile.toolchain,
                "strengths": list(profile.strengths),
                "tradeoffs": list(profile.tradeoffs),
                "toolchain_present": shutil.which(profile.toolchain) is not None,
                "maturity": profile.maturity,
                "recommendation_status": "candidate_requires_task_benchmark",
            }
        )
    return sorted(ranked, key=lambda item: (not item["toolchain_present"], item["language"]))


def detect_toolchains() -> dict[str, bool]:
    return {profile.name: shutil.which(profile.toolchain) is not None for profile in PROFILES}
