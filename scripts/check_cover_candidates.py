#!/usr/bin/env python3
import argparse
import pathlib
import sys


EXPECTED = [
    "01_editorial_rich.png",
    "02_product_experience.png",
    "03_business_story.png",
    "04_bold_campaign.png",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--covers", default="generated/cover_candidates")
    parser.add_argument("--reports", default="work/reports")
    parser.add_argument("--require-reports", action="store_true")
    args = parser.parse_args()

    cover_dir = pathlib.Path(args.covers)
    reports_dir = pathlib.Path(args.reports)
    failures = []

    for filename in EXPECTED:
        path = cover_dir / filename
        if not path.exists():
            failures.append(f"missing cover image: {path}")
        elif path.stat().st_size <= 0:
            failures.append(f"empty cover image: {path}")

        if args.require_reports:
            report = reports_dir / f"cover_{filename.removesuffix('.png')}_worker_report.md"
            if not report.exists():
                failures.append(f"missing cover worker report: {report}")
            else:
                text = report.read_text(encoding="utf-8", errors="ignore")
                if "gpt-image-2.0" not in text and "Codex built-in image generation" not in text:
                    failures.append(f"cover report lacks gpt-image confirmation: {report}")

    if failures:
        print("Cover candidate check failed:")
        for failure in failures:
            print(f"- {failure}")
        sys.exit(2)

    print(f"Cover candidate check passed: {cover_dir}")


if __name__ == "__main__":
    main()
