# dreamco-language-labs

Global programming language catalog, compilers, frameworks, benchmarks, and evidence-aware language recommendations for DreamCo engineering network.

## Working vertical slices

- The foundation package includes a restricted arithmetic expression evaluator using a Python AST allowlist. It does not import modules, access attributes, or execute arbitrary code.
- The language catalog provides task-scoped candidate recommendations for embedded, systems, inference, data, ML, cloud, web, mobile, and Apple work.
- Toolchain detection reports whether a local executable is present; it does not install or execute compilers.
- Recommendations are candidates, not benchmark rankings. Task-specific measurements and human review determine final choices.
- Buddy envelopes use repository-bound HMAC-SHA256. Keys must be supplied through a secret manager and never committed.

## Development

```bash
python -m pip install --no-deps .
PYTHONPATH=src python -m unittest discover -s tests -v
```

The package remains a local library. It does not claim a production sandbox or automatically dispatch tasks.
