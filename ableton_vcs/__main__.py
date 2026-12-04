"""Entry point: `python -m ableton_vcs [--dev]`."""

import argparse

from ableton_vcs.desktop.app_window import run_app


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="ableton_vcs")
    parser.add_argument(
        "--dev",
        action="store_true",
        help="load the frontend from the Angular dev server (run `npm run dev` in frontend/) "
        "and enable the web inspector",
    )
    return parser.parse_args()


if __name__ == "__main__":
    run_app(use_dev_server=parse_arguments().dev)
