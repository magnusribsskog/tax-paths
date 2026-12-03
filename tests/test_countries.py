"""Include each country's tests in the repository-wide discovery command."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_tests(loader, suite, pattern):
    return loader.discover(str(ROOT / "taxpaths" / "countries"), "checks_*.py", str(ROOT))
