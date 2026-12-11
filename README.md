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


## Curated catalog and bounded expression evaluator

The package includes a versioned catalog of language paradigms, strengths, frameworks, and use cases, plus a deterministic candidate recommender. The recommender is heuristic only: it does not claim measured benchmark superiority or automatically choose a production runtime.

The arithmetic evaluator accepts only numeric literals, unary plus/minus, and addition, subtraction, multiplication, and division. It rejects Python calls, names, containers, booleans, oversized expressions, excessive AST complexity, division by zero, non-finite values, and results outside its numeric bound. It never calls `eval`, imports user code, or starts a process.

The catalog JSON is included in built Python packages. Buddy dispatch and compiler execution remain disabled pending separate integration verification.
