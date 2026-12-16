#!/usr/bin/env python3
"""Check illustrative fixture evidence; this is not a Policy DSL evaluator."""
import json
from pathlib import Path

path = Path(__file__).with_name('examples.json')
data = json.loads(path.read_text(encoding='utf-8'))
assert data['schema'] == 'wellmanifest.blog/example-evidence/v1'
requirements = {
    'factual_claims': {'claim_source_map'},
    'time_sensitive_claims': {'as_of_date'},
    'quotations': {'quote_source_and_context', 'correction_route'},
    'comparison': {'comparison_method_and_limits'},
    'visuals': {'visual_rights', 'alt_text'},
    'animation': {'animation_controls', 'reduced_motion'},
}
seen = set()
for example in data['examples']:
    assert example['name'] not in seen
    seen.add(example['name'])
    present = set(example['present'])
    assert present <= requirements.keys(), f"unknown applicability: {present - requirements.keys()}"
    evidence = set(example['evidence'])
    required = {'editorial_review', 'publisher_authority'}
    for item in present:
        required |= requirements[item]
    actual = 'eligible_for_independent_review' if required <= evidence else 'blocked'
    assert actual == example['expected'], example['name']
    print(f"{example['name']}: {actual}")
