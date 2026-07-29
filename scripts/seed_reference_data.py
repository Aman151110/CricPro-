from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from app import create_app  # noqa: E402
from app.seeders import (  # noqa: E402
    format_reference_seed_summary,
    seed_reference_data,
)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Insert or update CricPro reference data."
        ),
    )

    parser.add_argument(
        "--strict",
        action="store_true",
        help=(
            "Fail when a reference model listed in the seeder "
            "is not registered."
        ),
    )

    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    app = create_app()

    try:
        with app.app_context():
            summary = seed_reference_data(
                strict=arguments.strict,
            )

            print(
                format_reference_seed_summary(
                    summary,
                )
            )

    except Exception as exc:
        print(
            f"Reference-data seeding failed: "
            f"{exc.__class__.__name__}: {exc}",
            file=sys.stderr,
        )

        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())