# Operations

Safe expression language parser and evaluator.

Buddy discovers this repository through dreamco-repo.json and a reviewed adapter. CI is validation-only. No credentials are required for local tests. Hardware interfaces and external production operations are intentionally disabled until a separate safety review and integration test.

Local tests: PYTHONPATH=src python -m unittest discover -s tests -v

Release only after CI passes, API contracts are reviewed, and the central registry pins the approved commit SHA.


## Buddy capability manifest

`.dreamco/capability.json` declares a restricted arithmetic evaluator only. It does not execute arbitrary Python, import modules, access attributes, read files, or run shell commands.
