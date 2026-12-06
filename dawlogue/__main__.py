"""Entry point: `python -m dawlogue [--dev]`; the packaged app starts here too (packaging/)."""

import argparse

from dawlogue.desktop.app_window import run_app


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="dawlogue")
    parser.add_argument(
        "--dev",
        action="store_true",
        help="load the frontend from the Angular dev server (run `npm run dev` in frontend/) "
        "and enable the web inspector",
    )
    return parser.parse_args()


def main() -> None:
    run_app(use_dev_server=parse_arguments().dev)


if __name__ == "__main__":
    main()
