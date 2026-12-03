"""Include each country's tests in the repository-wide discovery command."""

from pathlib import Path
import unittest

from taxpaths.__main__ import COUNTRIES

ROOT = Path(__file__).resolve().parents[1]
COUNTRY_PACKAGES = ROOT / "taxpaths" / "countries"
CHECK_PATTERN = "checks_*.py"


class CountryContributions(unittest.TestCase):
    def test_registered_country_has_a_guide_and_tests(self):
        for code in COUNTRIES:
            with self.subTest(country=code):
                country = COUNTRY_PACKAGES / code.lower()
                self.assertTrue((country / "AGENTS.md").is_file(), f"{code} needs an AGENTS.md")
                test_dir = country / "tests"
                self.assertTrue((test_dir / "__init__.py").is_file(), f"{code} needs a tests package")
                tests = unittest.TestLoader().discover(str(test_dir), CHECK_PATTERN, str(ROOT))
                self.assertGreater(tests.countTestCases(), 0, f"{code} needs discoverable tests")


def load_tests(loader, suite, pattern):
    suite.addTests(loader.discover(str(COUNTRY_PACKAGES), CHECK_PATTERN, str(ROOT)))
    return suite
