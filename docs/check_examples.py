#!/usr/bin/env python3
"""Check illustrative fixture evidence; this is not a Policy DSL evaluator."""
from __future__ import annotations

import json
from pathlib import Path

REQUIREMENTS = {
    'factual_claims': {'claim_source_map'},
    'time_sensitive_claims': {'as_of_date'},
    'quotations': {'quote_source_and_context', 'correction_route'},
    'comparison': {'comparison_method_and_limits'},
    'visuals': {'visual_rights', 'alt_text'},
    'animation': {'animation_controls', 'reduced_motion'},
}


def check_examples(path: str | Path | None = None) -> list[dict[str, str]]:
    target = Path(path) if path is not None else Path(__file__).with_name('examples.json')
    data = json.loads(target.read_text(encoding='utf-8'))
    assert data['schema'] == 'wellmanifest.blog/example-evidence/v1'
    seen: set[str] = set()
    results: list[dict[str, str]] = []
    for example in data['examples']:
        assert example['name'] not in seen
        seen.add(example['name'])
        present = set(example['present'])
        assert present <= REQUIREMENTS.keys(), (
            f"unknown applicability: {present - REQUIREMENTS.keys()}"
        )
        evidence = set(example['evidence'])
        required = {'editorial_review', 'publisher_authority'}
        for item in present:
            required |= REQUIREMENTS[item]
        actual = 'eligible_for_independent_review' if required <= evidence else 'blocked'
        assert actual == example['expected'], example['name']
        results.append({'name': example['name'], 'status': actual})
    return results


def main() -> int:
    for row in check_examples():
        print(f"{row['name']}: {row['status']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
