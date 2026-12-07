# dreamco-language-labs

Global programming-language catalog, compiler/toolchain readiness, benchmarks, and evidence-aware recommendations for the DreamCo engineering network.

## Working vertical slice

The package provides a curated task-to-language candidate router for embedded, systems, inference, data, ML, cloud, web, mobile, and Apple work. It reports whether a local toolchain executable is present without installing or executing compilers. Recommendations are candidates, not benchmark rankings; measured task evidence must determine final choices.

## Development

```bash
python -m pip install --no-deps --no-build-isolation .
python -m unittest discover -s tests -v
```

Buddy mission envelopes use HMAC-SHA256 and are repository-bound. Do not commit keys.
