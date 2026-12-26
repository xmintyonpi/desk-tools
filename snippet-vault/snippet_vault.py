#!/usr/bin/env python3
"""Tiny local snippet vault with a Tkinter popup and terminal commands."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


ROOT = Path(__file__).resolve().parent / ".agent_vault"
SNIPPETS = ROOT / "snippets"
SECRETS = ROOT / "secrets"


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return value or "snippet"


def ensure_vault() -> None:
    SNIPPETS.mkdir(parents=True, exist_ok=True)
    SECRETS.mkdir(parents=True, exist_ok=True)
    gitignore = ROOT / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("secrets/\n*.secret\n", encoding="utf-8")
    readme = SECRETS / "README.md"
    if not readme.exists():
        readme.write_text(
            "# Agent secrets\n\n"
            "Put local secret files here only when you understand the risk. "
            "This folder is git-ignored. Prefer environment variables or a password manager; "
            "never paste secrets into ordinary snippets.\n",
            encoding="utf-8",
        )


def save_snippet(title: str, language: str, target: str, notes: str, code: str) -> Path:
    ensure_vault()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    path = SNIPPETS / f"{stamp}-{slugify(title)}.md"
    payload = (
        f"---\n# title: {title}\n# language: {language or 'text'}\n"
        f"# target: {target}\n# created_utc: {datetime.now(timezone.utc).isoformat()}\n"
        "---\n\n"
        f"## Notes\n{notes.strip()}\n\n"
        f"## Code\n```{language or 'text'}\n{code.rstrip()}\n```\n"
    )
    path.write_text(payload, encoding="utf-8")
    return path


def popup() -> None:
    ensure_vault()
    root = tk.Tk()
    root.title("Agent Pad — save a snippet")
    root.geometry("820x650")
    root.minsize(600, 450)

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(1, weight=1)
    frame.rowconfigure(5, weight=1)

    fields = {}
    for row, label, default in [
        (0, "Title", ""),
        (1, "Language", "python"),
        (2, "Target file (optional)", ""),
    ]:
        ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=4)
        entry = ttk.Entry(frame)
        entry.insert(0, default)
        entry.grid(row=row, column=1, sticky="ew", pady=4)
        fields[label] = entry

    ttk.Label(frame, text="Notes for the agent").grid(row=3, column=0, sticky="nw", pady=4)
    notes = tk.Text(frame, height=4, wrap="word")
    notes.grid(row=3, column=1, sticky="nsew", pady=4)

    ttk.Label(frame, text="Code / command").grid(row=4, column=0, sticky="nw", pady=4)
    code = tk.Text(frame, wrap="none", undo=True)
    code.grid(row=5, column=0, columnspan=2, sticky="nsew", pady=4)

    def submit() -> None:
        title = fields["Title"].get().strip() or "untitled"
        if not code.get("1.0", "end-1c").strip():
            messagebox.showwarning("Missing code", "Add a snippet or command first.")
            return
        path = save_snippet(
            title,
            fields["Language"].get().strip(),
            fields["Target file (optional)"].get().strip(),
            notes.get("1.0", "end-1c"),
            code.get("1.0", "end-1c"),
        )
        messagebox.showinfo("Saved", f"Saved for agents:\n{path}")
        root.destroy()

    buttons = ttk.Frame(frame)
    buttons.grid(row=6, column=0, columnspan=2, sticky="e", pady=(8, 0))
    ttk.Button(buttons, text="Cancel", command=root.destroy).pack(side="right", padx=4)
    ttk.Button(buttons, text="Save snippet", command=submit).pack(side="right", padx=4)
    root.bind("<Control-Return>", lambda _: submit())
    root.mainloop()


def list_snippets() -> None:
    ensure_vault()
    files = sorted(SNIPPETS.glob("*.md"), reverse=True)
    if not files:
        print("No snippets yet. Run: python agent_pad.py new")
        return
    for path in files:
        first = path.read_text(encoding="utf-8").splitlines()
        title = next((line[9:] for line in first if line.startswith("# title: ")), path.stem)
        print(f"{path.stem}\t{title}")


def show_snippet(name: str) -> None:
    ensure_vault()
    matches = list(SNIPPETS.glob(f"*{name}*.md"))
    if len(matches) != 1:
        raise SystemExit(f"Expected one matching snippet, found {len(matches)}.")
    print(matches[0].read_text(encoding="utf-8"))


def copy_snippet(name: str) -> None:
    ensure_vault()
    matches = list(SNIPPETS.glob(f"*{name}*.md"))
    if len(matches) != 1:
        raise SystemExit(f"Expected one matching snippet, found {len(matches)}.")
    text = matches[0].read_text(encoding="utf-8")
    try:
        subprocess.run(["clip"], input=text, text=True, check=True)
        print("Copied snippet to the Windows clipboard.")
    except (OSError, subprocess.CalledProcessError):
        print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Save code snippets for later agent use.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("new", help="open the popup editor")
    sub.add_parser("list", help="list saved snippets")
    show = sub.add_parser("show", help="print one snippet")
    show.add_argument("name")
    copy = sub.add_parser("copy", help="copy one snippet to the clipboard")
    copy.add_argument("name")
    args = parser.parse_args()

    if args.command == "new":
        popup()
    elif args.command == "list":
        list_snippets()
    elif args.command == "show":
        show_snippet(args.name)
    elif args.command == "copy":
        copy_snippet(args.name)


if __name__ == "__main__":
    main()
