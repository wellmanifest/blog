# Ticket 005: Register `operations/dockuri.json` for `wellmanifest/blog`

- **ID**: ticket-005
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-29

## Goal and scope

- Refactored `docs/check_examples.py` to expose `check_examples(path=None) -> list[dict[str, str]]` and `main() -> int` while preserving exact validation rules and CLI output.
- Added closed, read-only, catalog-only `operations/dockuri.json` (`wellmanifest.dockuri/manifest/v1`, `grants_execution_authority: false`) declaring `blog_check_examples` (`proc://wellmanifest-blog/examples/check/v1`, `effects: ["read"]`, `runtimeRef: "docs/check_examples.py:check_examples"`, `outputSchema: {"type": "array"}`).
- Added `operations/test_dockuri_manifest.py` verifying strict JSON uniqueness, secret/path hygiene, closed schemas, callable resolution, signature compatibility, live `check_examples()` output (4 entries: 1 eligible, 3 blocked), and `main() == 0`.

## Acceptance criteria

- [x] AC-01: `ruff`, `docs/check_examples.py`, and `python3 -B -m unittest discover -s operations -q` pass locally.
