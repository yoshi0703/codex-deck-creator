#!/usr/bin/env python3
import argparse
import pathlib
import sys

import yaml


REFERENCE_MODES = {
    "screenshot_reference_imagegen",
    "screenshot_lock_composite",
    "partial_screenshot_lock_composite",
    "evidence_lock_composite",
}


def targets_from_screenshot_block(ss):
    targets = ss.get("lock_targets") or ss.get("locked_regions") or []
    if targets:
        return targets
    if ss.get("asset_path"):
        return [{"name": "primary_screen", "asset_path": ss.get("asset_path")}]
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--reports", default="work/reports")
    parser.add_argument("--allow-missing", action="store_true")
    args = parser.parse_args()

    spec = yaml.safe_load(pathlib.Path(args.spec).read_text(encoding="utf-8"))
    reports = pathlib.Path(args.reports)
    failures = []

    for slide in spec.get("slides", []):
        sid = str(slide.get("id")).zfill(2)
        report_path = reports / f"slide_{sid}_worker_report.md"
        if not report_path.exists():
            message = f"slide {sid}: missing worker report {report_path}"
            if args.allow_missing:
                print(f"WARNING: {message}")
                continue
            failures.append(message)
            continue

        text = report_path.read_text(encoding="utf-8", errors="ignore")
        if "gpt-image-2.0" not in text and "Codex built-in image generation" not in text:
            failures.append(f"slide {sid}: report does not confirm gpt-image-2.0/Codex built-in image generation")

        ss = slide.get("screenshot") or {}
        mode = ss.get("mode", "none")
        if mode in REFERENCE_MODES:
            for target in targets_from_screenshot_block(ss):
                asset = target.get("asset_path")
                if asset and asset not in text:
                    failures.append(f"slide {sid}: report does not list input/reference asset `{asset}`")

    if failures:
        print("Worker report check failed:")
        for failure in failures:
            print(f"- {failure}")
        sys.exit(2)

    print(f"Worker report check passed for {args.spec}")


if __name__ == "__main__":
    main()
