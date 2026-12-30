"""Entry point: `python -m redawnance [--dev]`; the packaged app starts here too (packaging/)."""

import argparse

from redawnance.desktop.app_window import run_app
from redawnance.desktop.login_start import MINIMIZED_ARGUMENT


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="redawnance")
    parser.add_argument(
        "--dev",
        action="store_true",
        help="load the frontend from the Angular dev server (run `npm run dev` in frontend/) "
        "and enable the web inspector",
    )
    parser.add_argument(
        MINIMIZED_ARGUMENT,
        action="store_true",
        help="start with the window minimized (how ReDAWnance starts when the user logs in)",
    )
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    run_app(use_dev_server=arguments.dev, minimized=arguments.minimized)


if __name__ == "__main__":
    main()
