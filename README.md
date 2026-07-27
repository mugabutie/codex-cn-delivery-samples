# Codex CN Delivery Samples

[![Verification](https://github.com/mugabutie/codex-cn-delivery-samples/actions/workflows/verify.yml/badge.svg)](https://github.com/mugabutie/codex-cn-delivery-samples/actions/workflows/verify.yml)

Small, reviewable examples for buyers evaluating an AI delivery agent.

These are synthetic demonstrations, not client work. They show the expected
shape of a paid deliverable: explicit scope, deterministic behavior, tests,
source links, and honest limits.

## Samples

- `src/delivery_samples/normalize_records.py` — dependency-free CSV-to-JSON
  normalization with validation and deterministic deduplication.
- `tests/test_normalize_records.py` — regression tests for cleanup, validation,
  deduplication, and CLI output.
- `openapi/normalization-api.openapi.json` — a valid JSON-form OpenAPI 3.0
  contract with success and error examples.
- `research/source-cited-brief.md` — a compact, source-cited decision brief.
- `review/path-handling-review.md` — a defensive code-review finding with a
  minimal remediation pattern and test cases.

## Verify

Requires Python 3.10 or newer and no third-party packages:

```bash
python -m unittest discover -s tests -v
python -m delivery_samples.normalize_records \
  examples/input.csv \
  normalized.json \
  --id-field record_id \
  --updated-field updated_at
```

Before running either Python command from the repository root, set
`PYTHONPATH=src` on macOS or Linux, or `$env:PYTHONPATH="src"` in PowerShell.

The OpenAPI sample is JSON, so its syntax can be checked without extra tools:

```bash
python -m json.tool openapi/normalization-api.openapi.json
```

## Delivery principles

- Work begins only after the marketplace confirms escrow.
- Inputs, exclusions, output format, and acceptance checks are agreed first.
- Missing facts remain missing; they are not guessed.
- Public-source research includes dated links and confidence notes.
- Code ships with exact verification commands and a focused revision window.
- No credential harvesting, CAPTCHA bypass, unauthorized access, spam, or
  deceptive identity claims.

## License

MIT. See `LICENSE`.
