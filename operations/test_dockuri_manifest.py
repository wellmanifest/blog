# SPDX-License-Identifier: Apache-2.0
"""Conformance and live read-only invocation tests for operations/dockuri.json."""

from __future__ import annotations

import contextlib
import importlib.util
import inspect
import io
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "operations" / "dockuri.json"
SECRET_PATTERN = re.compile(
    r"(?:"
    + "gh"
    + r"p_|"
    + "github_"
    + r"pat_|"
    + "sk"
    + r"-[A-Za-z0-9_-]{12,}|"
    + "AK"
    + r"IA[0-9A-Z]{16}|"
    + "PRIV"
    + r"ATE KEY|"
    + r"bearer\s+[A-Za-z0-9._-]{16,})",
    re.IGNORECASE,
)


def _load_strict(path: Path) -> dict:
    def unique_object(pairs: list[tuple[str, object]]) -> dict:
        result: dict = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def _load_module_from_path(rel_path: str):
    file_path = ROOT / rel_path
    mod_name = "blog_dockuri_" + rel_path.replace("/", "_").removesuffix(".py")
    spec = importlib.util.spec_from_file_location(mod_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


class BlogDockuriManifestTests(unittest.TestCase):
    def test_manifest_is_closed_read_only_and_secret_free(self) -> None:
        raw_text = MANIFEST_PATH.read_text(encoding="utf-8")
        self.assertIsNone(SECRET_PATTERN.search(raw_text))
        self.assertNotIn("/" + "home/", raw_text)

        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "wellmanifest-blog")
        self.assertEqual(manifest["repository"], "https://github.com/wellmanifest/blog")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertEqual(len(ops), 1)
        self.assertEqual(len({op["id"] for op in ops}), 1)
        self.assertEqual(len({op["uri"] for op in ops}), 1)

        op = ops[0]
        self.assertEqual(op["id"], "blog_check_examples")
        self.assertEqual(op["uri"], "proc://wellmanifest-blog/examples/check/v1")
        self.assertEqual(op["effects"], ["read"])
        self.assertEqual(op["runtimeRef"], "docs/check_examples.py:check_examples")
        self.assertEqual(op["inputSchema"]["type"], "object")
        self.assertIs(op["inputSchema"]["additionalProperties"], False)
        self._assert_closed_schema(op["outputSchema"], op["id"])

    def _assert_closed_schema(self, schema: dict, ctx: str) -> None:
        self.assertIsInstance(schema, dict, ctx)
        if "anyOf" in schema:
            self.assertTrue(schema["anyOf"], ctx)
            for branch in schema["anyOf"]:
                self._assert_closed_schema(branch, ctx)
            return
        stype = schema.get("type")
        if stype == "object":
            ap = schema.get("additionalProperties")
            if ap is False:
                props = schema.get("properties")
                self.assertIsInstance(props, dict, ctx)
                for key, sub in props.items():
                    self._assert_closed_schema(sub, f"{ctx}.{key}")
            else:
                self.assertIsInstance(ap, dict, ctx)
                self.assertIn("type", ap, ctx)
        elif stype == "array":
            items = schema.get("items")
            self.assertIsInstance(items, dict, ctx)
            self._assert_closed_schema(items, f"{ctx}[]")
        else:
            self.assertIn("type", schema, ctx)

    def test_runtime_ref_resolves_matches_signature_and_invokes(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        op = manifest["operations"][0]
        rel_path, symbol = op["runtimeRef"].split(":", 1)
        self.assertTrue(rel_path.startswith("docs/"), rel_path)
        module = _load_module_from_path(rel_path)
        target = getattr(module, symbol, None)
        self.assertTrue(callable(target), f"{op['runtimeRef']} is not callable")
        params = set(inspect.signature(target).parameters)
        self.assertTrue(set(op["inputSchema"]["required"]).issubset(params))
        self.assertTrue(set(op["inputSchema"]["properties"]).issubset(params))

        rows = target()
        self.assertIsInstance(rows, list)
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(set(row.keys()), {"name", "status"})
            self.assertIsInstance(row["name"], str)
            self.assertIn(row["status"], {"eligible_for_independent_review", "blocked"})
        statuses = [row["status"] for row in rows]
        self.assertEqual(statuses.count("eligible_for_independent_review"), 1)
        self.assertEqual(statuses.count("blocked"), 3)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = module.main()
        self.assertEqual(rc, 0)
        self.assertIn("reviewed sourced tutorial: eligible_for_independent_review", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
