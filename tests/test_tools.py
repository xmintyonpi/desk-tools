"""Pure-logic tests for desk-tools. No network, no GUI, no filesystem side effects
outside tmp_path."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------- snippet-vault
sv = load("snippet_vault", "snippet-vault/snippet_vault.py")


def test_slugify_basic():
    assert sv.slugify("Retry With Backoff!") == "retry-with-backoff"


def test_slugify_empty_falls_back():
    assert sv.slugify("   ") == "snippet"


def test_save_snippet_writes_markdown_with_header(tmp_path, monkeypatch):
    monkeypatch.setattr(sv, "ROOT", tmp_path)
    monkeypatch.setattr(sv, "SNIPPETS", tmp_path / "snippets")
    monkeypatch.setattr(sv, "SECRETS", tmp_path / "secrets")
    p = sv.save_snippet("My Snippet", "python", "app.py", "note", "print(1)")
    text = p.read_text(encoding="utf-8")
    assert text.startswith("---")
    assert "# title: My Snippet" in text
    assert "```python" in text
    assert p.suffix == ".md"


def test_vault_gitignores_secrets(tmp_path, monkeypatch):
    monkeypatch.setattr(sv, "ROOT", tmp_path)
    monkeypatch.setattr(sv, "SNIPPETS", tmp_path / "snippets")
    monkeypatch.setattr(sv, "SECRETS", tmp_path / "secrets")
    sv.ensure_vault()
    assert (tmp_path / ".gitignore").exists()
    assert "secrets/" in (tmp_path / ".gitignore").read_text(encoding="utf-8")


# ----------------------------------------------------------------- secret-sweep
ss = load("secret_sweep", "secret-sweep/secret_sweep.py")


def test_candidate_matches_env_and_keynames():
    assert ss.candidate(Path("x/.env"))
    assert ss.candidate(Path("x/credentials"))
    assert ss.candidate(Path("x/anything.json"))
    assert not ss.candidate(Path("x/script.py"))


def test_key_re_extracts_name_and_presence():
    m = ss.KEY_RE.match(" OPENAI_API_KEY=sk-xxxx ")
    assert m and m.group(1) == "OPENAI_API_KEY" and m.group(2).strip()


def test_sensitive_words_flag():
    assert ss.SENSITIVE_WORDS.search("MAIL_APP_PASSWORD")
    assert not ss.SENSITIVE_WORDS.search("WELCOME_MESSAGE")


def test_sweep_redacts_values(tmp_path):
    secret = tmp_path / ".env"
    secret.write_text("API_TOKEN=super-secret-value\nNOTE=hello\n", encoding="utf-8")
    findings = dict(ss.sweep(tmp_path))
    assert secret in findings
    joined = "\n".join(findings[secret])
    assert "super-secret-value" not in joined      # never writes the value
    assert "value present: yes" in joined
    assert "`API_TOKEN`" in joined


# -------------------------------------------------------------- hf-model-finder
hf = load("hfscan", "hf-model-finder/hfscan.py")


def test_human_units():
    assert hf.human(512) == "512 B"
    assert hf.human(2048) == "2.0 KB"
    assert hf.human(5 * 1024**3) == "5.0 GB"
