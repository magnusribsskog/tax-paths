"""Offline tax-path experiments, selected by country."""

import argparse

from .core import OutOfModel
from .countries.no import cli as norway

COUNTRIES = {"NO": norway}
DEFAULT_COUNTRY = "NO"


def main(argv=None):
    selector = argparse.ArgumentParser(prog="taxpaths", add_help=False, allow_abbrev=False)
    selector.add_argument("--country", type=str.upper, choices=sorted(COUNTRIES),
                          default=DEFAULT_COUNTRY, help="country module (default: %(default)s)")
    selection, _ = selector.parse_known_args(argv)
    country = COUNTRIES[selection.country]

    parser = argparse.ArgumentParser(prog="taxpaths", parents=[selector], allow_abbrev=False)
    country.configure_parser(parser)
    args = parser.parse_args(argv)
    try:
        return country.run(args)
    except OutOfModel as err:
        parser.exit(1, f"out of model: {err}\n")


if __name__ == "__main__":
    main()
