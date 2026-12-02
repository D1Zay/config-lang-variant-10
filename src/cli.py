"""Command-line interface for educational config translator (variant 10)."""

import argparse
import sys
from src.translator import ConfigSyntaxError, translate_to_json

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser():
    """Create CLI argument parser accepting input file path."""
    parser = argparse.ArgumentParser(
        description="Translate educational config language to JSON."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Path to input configuration file",
    )
    return parser


def run_cli(argv=None):
    """Execute CLI translation and print JSON or error message."""
    args = build_arg_parser().parse_args(argv)
    try:
        with open(args.input, "r", encoding="utf-8") as handle:
            source_text = handle.read()
        print(translate_to_json(source_text))
        return EXIT_OK
    except (OSError, ConfigSyntaxError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_ERROR


def main():
    """Entry point for CLI execution."""
    sys.exit(run_cli())


if __name__ == "__main__":
    main()