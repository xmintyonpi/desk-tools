# desk-tools

Small, local-first utilities with a security-hygiene bias. No accounts, no
cloud, no telemetry — everything runs on your machine and stores data on your
machine.

| Tool | What it does |
|------|--------------|
| [`snippet-vault`](snippet-vault/) | Save code snippets to a local Markdown vault from a GUI popup or the terminal |
| [`secret-sweep`](secret-sweep/) | Inventory the secret/config files on a machine — redacted, never writes values |
| [`hf-model-finder`](hf-model-finder/) | Search the Hugging Face Hub and inspect GGUF file sizes from the CLI |

## Why "security-hygiene bias"

These tools came out of a simple habit: when something touches sensitive data,
make the safe path the easy path. The snippet vault git-ignores its secrets
folder by default and warns you not to paste secrets into ordinary snippets.
The secret sweep reports *that* a value exists, never *what* it is.

## Testing

`tests/` covers the pure logic of each tool (slugification, secret-candidate
detection, report rendering) — no network, no GUI required:

```bash
python -m pytest tests/ -q
```

## License

MIT
