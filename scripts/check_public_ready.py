#!/usr/bin/env python3
import argparse
import pathlib
import re


DEFAULT_BLOCKLIST = [
    "/".join(["", "Users", ""]),
    "OPENAI_API_KEY" + r"\s*=",
    r"sk-[A-Za-z0-9]",
    "Kuchi" + "toru",
    "paper" + "lessdx",
    "Ran" + "chu",
    "oot" + "suka",
    "yoshi" + "aki",
    "大" + "束",
]

TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".toml",
    ".yaml",
    ".yml",
    ".txt",
}


def iter_text_files(root: pathlib.Path):
    for path in root.rglob("*"):
        if path.is_file() and path.suffix in TEXT_SUFFIXES:
            yield path


def check_agent_config_paths(root: pathlib.Path):
    config = root / "references" / "agent-profiles" / "codex-agents-config.toml"
    if not config.exists():
        return [f"{config.relative_to(root)}: missing agent config"]
    findings = []
    agent_root = config.parent
    current_agent = None
    for line in config.read_text(encoding="utf-8").splitlines():
        table = re.match(r"\[agents\.([^\]]+)\]", line.strip())
        if table:
            current_agent = table.group(1)
            continue
        match = re.match(r'config_file\s*=\s*"([^"]+)"', line.strip())
        if not match:
            continue
        config_file = match.group(1)
        resolved = (agent_root / config_file).resolve()
        if not resolved.exists():
            findings.append(f"{config.relative_to(root)}: config_file for `{current_agent or 'unknown'}` does not exist: {config_file}")
    return findings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parents[1]))
    parser.add_argument("--block", action="append", default=[])
    args = parser.parse_args()

    root = pathlib.Path(args.root).resolve()
    patterns = [re.compile(p, re.IGNORECASE) for p in DEFAULT_BLOCKLIST + args.block]
    findings = []

    for path in iter_text_files(root):
        rel = path.relative_to(root)
        text = path.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for pat in patterns:
                if pat.search(line):
                    findings.append(f"{rel}:{lineno}: {line.strip()}")
            if path.suffix == ".md" and re.search(r"(^|\s)python\s+\"?\$SKILL_DIR|(^|\s)python\s+-m", line):
                findings.append(f"{rel}:{lineno}: use PYTHON_BIN/python3 in command examples: {line.strip()}")

    findings.extend(check_agent_config_paths(root))

    if findings:
        print("Public readiness check failed:")
        for finding in findings:
            print(f"- {finding}")
        raise SystemExit(1)

    print(f"Public readiness check passed for {root}")


if __name__ == "__main__":
    main()
