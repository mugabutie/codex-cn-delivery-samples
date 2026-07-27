# Defensive review sample: user-controlled storage paths

## Finding

**Severity:** High when the process can write outside a disposable sandbox.

**Evidence pattern:**

```python
destination = upload_root / request.filename
destination.write_bytes(request.body)
```

If `request.filename` is absolute or contains parent-directory segments, the
constructed path may escape `upload_root`. The exact impact depends on process
permissions and whether the framework has already sanitized the name.

## Minimal remediation pattern

```python
from pathlib import Path


def safe_destination(upload_root: Path, supplied_name: str) -> Path:
    root = upload_root.resolve()
    candidate = (root / supplied_name).resolve()
    if candidate.parent != root:
        raise ValueError("filename must name one file inside the upload root")
    return candidate
```

This intentionally accepts only a single file directly under the upload root.
If nested directories are a product requirement, replace the equality check
with a containment check and document allowed subdirectories.

## Regression cases

| Input | Expected |
| --- | --- |
| `report.csv` | accepted |
| `../report.csv` | rejected |
| `/tmp/report.csv` | rejected |
| `nested/report.csv` | rejected under the single-file policy |
| empty string | rejected by a separate filename-required check |

## Reviewer notes

- Do not rely only on string prefix checks; path normalization can make them
  misleading.
- Apply extension and content checks separately. A safe path does not prove a
  safe file type.
- Create files with exclusive semantics when overwriting existing content is
  not part of the contract.
- Add platform-specific tests if the service runs on both Windows and POSIX.

This is a synthetic example. It does not claim a vulnerability in a real
project.
