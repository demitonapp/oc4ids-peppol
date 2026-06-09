import unittest

from _support import EXAMPLES, INVALID

from oc4ids_peppol.project import load_package
from oc4ids_peppol.validate import validate_package


class TestValidExamples(unittest.TestCase):
    def test_all_top_level_examples_valid(self):
        for path in sorted(EXAMPLES.glob("*.json")):
            with self.subTest(fixture=path.name):
                result = validate_package(load_package(path))
                self.assertTrue(result.valid, f"{path.name} should be valid: {result.errors}")


class TestInvalidSuite(unittest.TestCase):
    # fixture stem -> substring expected in at least one error
    EXPECTED = {
        "bad-version": "version: must be '0.9'",
        "two-projects": "exactly one project",
        "missing-ocid": "OCID (ocds-... prefix) is required",
        "completion-cost-overrun": "non-schema field",
        "completion-missing": "requires a populated completion",
        "bad-nature": "contractNature",
    }

    def test_each_invalid_fixture_fails_with_expected_error(self):
        for stem, needle in self.EXPECTED.items():
            path = INVALID / f"{stem}.json"
            with self.subTest(fixture=path.name):
                self.assertTrue(path.is_file(), f"missing fixture {path}")
                result = validate_package(load_package(path))
                self.assertFalse(result.valid, f"{stem} should be invalid")
                self.assertTrue(
                    any(needle in e for e in result.errors),
                    f"{stem}: expected an error containing {needle!r}, got {result.errors}",
                )

    def test_unknown_engine_raises(self):
        with self.assertRaises(ValueError):
            validate_package(load_package(EXAMPLES / "oc4ids-progress.example.json"), engine="nope")


if __name__ == "__main__":
    unittest.main()
