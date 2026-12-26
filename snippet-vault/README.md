# snippet-vault

A tiny snippet keeper for people who work with AI assistants. Save a snippet
once (GUI popup or terminal), find it later by name, copy it to the clipboard.

Snippets are plain Markdown files with a small YAML-ish header, stored in a
local vault — easy to grep, diff, and back up.

```bash
python snippet_vault.py save --title "retry with backoff" --language python
python snippet_vault.py list
python snippet_vault.py show retry-with-backoff
python snippet_vault.py copy retry-with-backoff   # Windows clipboard
python snippet_vault.py                            # opens the popup GUI
```

Security default: the vault's `secrets/` folder is git-ignored on creation,
with a README warning you not to paste secrets into ordinary snippets.
