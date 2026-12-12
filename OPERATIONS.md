# Operations

## Purpose
Curated programming-language metadata and heuristic candidate recommendations, plus a bounded arithmetic expression evaluator.

## Local validation
Requires Python 3.11 or newer:

```bash
python -m pip install --no-deps --no-build-isolation .
python -m compileall -q src
python -m unittest discover -s tests -v
```

## Runtime and safety boundaries
- This repository is a specialist library, not the central Buddy orchestrator.
- Buddy discovery reads `.dreamco/capability.json`; discovery must not execute repository code.
- The arithmetic evaluator accepts a restricted AST allowlist and bounded numeric results; it never calls `eval`, imports user code, or launches processes.
- Language recommendations are heuristic candidates, not measured benchmark rankings or automatic production-runtime choices.
- Toolchain presence checks do not install or execute compilers.
- No arbitrary code execution, package installation, shell access, network writes, or production deployment is enabled.
- CI is validation-only.

## Release checklist
1. Exact-head Python CI and Buddy intake checks pass.
2. Domain owner reviews parser and recommendation policy.
3. Language/toolchain benchmark claims require measured, reproducible evidence.
4. The central Dreamcobots registry pins the approved immutable commit SHA.

## Buddy capability manifest
`.dreamco/capability.json` describes implemented but runtime-unverified catalog, recommendation, and bounded-expression operations. It does not authorize arbitrary code execution or toolchain installation.
