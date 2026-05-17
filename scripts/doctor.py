#!/usr/bin/env python3
import importlib.util
import pathlib


REQUIRED_MODULES = {
    "yaml": "pyyaml",
    "PIL": "pillow",
    "pptx": "python-pptx",
}

OPTIONAL_MODULES = {
    "playwright": "playwright",
}


def check_module(module, package):
    if importlib.util.find_spec(module):
        return f"OK {package}"
    return f"MISSING {package}"


def main():
    root = pathlib.Path(__file__).resolve().parents[1]
    print(f"codex-deck-creator doctor: {root}")
    for module, package in REQUIRED_MODULES.items():
        print(check_module(module, package))
    for module, package in OPTIONAL_MODULES.items():
        print(f"OPTIONAL {check_module(module, package)}")

    config = root / "references" / "agent-profiles" / "codex-agents-config.toml"
    print(f"OK agent config" if config.exists() else f"MISSING {config}")
    print("MANUAL REQUIRED subagent spawn capability")
    print("MANUAL REQUIRED slide-image-worker gpt-image-2.0/Codex built-in image generation capability")
    print("Use the runtime capability probe before final image production.")


if __name__ == "__main__":
    main()
