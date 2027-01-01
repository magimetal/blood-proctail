"""Regression tests for the README capability check."""

from pathlib import Path
import runpy
import unittest


checker = runpy.run_path(Path(__file__).with_name("check-readme.py"))
validate_caps = checker["validate_caps"]
CAPS = checker["CAPS"]
URL = checker["URL"]


class CapabilityDeclarations(unittest.TestCase):
    def setUp(self):
        self.dependency = f'deps: [Dep {{ source: .Git {{ url: "{URL}" }}, caps: {CAPS} }}]'

    def test_accepts_real_caps_after_quoted_url_and_ignores_decoys(self):
        validate_caps(rf'''Package {{
    // caps: {CAPS}
    name: "escaped \" quote // allow_ffi: true"
    caps: {CAPS} // test_caps: []
    {self.dependency}
}}''')

    def test_decoys_cannot_supply_missing_project_caps(self):
        for name in (
            f'name: "demo" // caps: {CAPS}',
            f'name: "caps: {CAPS}"',
            f'name: r"caps: {CAPS}"',
            f'name: r#"quote: " caps: {CAPS}"#',
            f'name: """\n    caps: {CAPS}\n    """',
        ):
            with self.subTest(name=name), self.assertRaisesRegex(SystemExit, "Install must use only"):
                validate_caps(f"Package {{\n    {name}\n    {self.dependency}\n}}")


if __name__ == "__main__":
    unittest.main()
