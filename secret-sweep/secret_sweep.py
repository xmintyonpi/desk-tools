"""Create a redacted inventory of likely secret/config files.

This records paths, variable names, and whether a value appears present.
It never writes secret values to the report.

Usage:
    python secret_sweep.py [root-dir]

The root directory defaults to the user's home directory. Scanning a whole
home directory can take a while; pass a project folder for a faster sweep.
"""

from pathlib import Path
import re
import sys

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".cache", "AppData",
    ".npm", ".nuget", ".vscode", ".idea"
}
INTERESTING_NAMES = {
    ".env", ".env.local", ".env.production", ".env.development",
    "credentials", "credentials.txt", "secrets.txt", "keys.txt",
    "config.env", "secrets.env"
}
INTERESTING_SUFFIXES = {
    ".env", ".txt", ".secret", ".secrets", ".ini", ".cfg",
    ".conf", ".json", ".yaml", ".yml"
}
KEY_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_.-]{1,100})\s*(?:=|:|:)\s*(.*?)\s*$"
)
SENSITIVE_WORDS = re.compile(
    r"(key|token|secret|password|passwd|credential|auth|private|api|bearer|session)",
    re.I,
)


def candidate(path: Path) -> bool:
    name = path.name.lower()
    return name in INTERESTING_NAMES or path.suffix.lower() in INTERESTING_SUFFIXES


def inspect_file(path: Path):
    """Return a list of redacted findings for one file."""
    if path.stat().st_size > 2_000_000:
        return ["[skipped: file larger than 2 MB]"]
    text = path.read_text(encoding="utf-8", errors="replace")
    names = []
    for line in text.splitlines():
        match = KEY_RE.match(line)
        if match and (SENSITIVE_WORDS.search(match.group(1)) or path.name.startswith(".env")):
            names.append(
                f"`{match.group(1)}` - value present: {'yes' if match.group(2).strip() else 'no'}"
            )
    return sorted(set(names))


def sweep(root: Path):
    """Yield (path, findings) for every candidate file under root.

    Skip-dir rules apply to relative parts only, so sweeping a folder that
    happens to live under a skip-named ancestor (e.g. AppData) still works.
    """
    seen = set()
    for path in root.rglob("*"):
        rel_parts = path.relative_to(root).parts[:-1]
        if not path.is_file() or any(part in SKIP_DIRS for part in rel_parts):
            continue
        if not candidate(path) or path in seen:
            continue
        seen.add(path)
        try:
            rows = inspect_file(path)
        except (OSError, UnicodeError) as exc:
            rows = [f"[could not inspect: {type(exc).__name__}]"]
        yield path, rows


def main() -> None:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.home()
    report = Path.cwd() / "secret-inventory.md"
    lines = [
        "# Redacted secret/config inventory",
        "",
        f"Root: `{root}`",
        "Generated locally. Values are intentionally excluded.",
        "",
    ]
    rows = list(sweep(root))
    lines += [f"Found **{len(rows)}** candidate files.", ""]
    for path, names in sorted(rows, key=lambda item: str(item[0]).lower()):
        lines.append(f"## `{path}`")
        if names:
            lines.extend(f"- {name}" for name in names)
        else:
            lines.append("- No recognizable key names found; inspect manually if appropriate.")
        lines.append("")
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote redacted inventory to: {report}")


if __name__ == "__main__":
    main()
