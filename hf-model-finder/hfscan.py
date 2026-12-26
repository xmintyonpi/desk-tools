#!/usr/bin/env python3
"""Find models on the Hugging Face Hub and inspect their GGUF file sizes.

Usage:
    python hfscan.py --search "qwen3" [--top 20] [--gguf] [--repo OWNER/NAME]

Examples:
    python hfscan.py --search "llama 3.1" --top 10
    python hfscan.py --search "qwen3" --gguf          # list smallest GGUF packs
    python hfscan.py --repo "unsloth/Qwen3-4B-GGUF"   # inspect one repo's files
"""

import argparse
import json
import urllib.request

API = "https://huggingface.co/api"
UA = {"User-Agent": "hfscan/1.0 (model size scout)"}


def get(url: str):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024
    return f"{n:.1f} TB"


def search_models(term: str, top: int):
    d = get(f"{API}/models?search={urllib.parse.quote(term)}&sort=downloads&direction=-1&limit={top}")
    rows = [(m["id"], m.get("downloads", 0)) for m in d]
    print(f"=== HF models matching {term!r} (top {top} by downloads) ===")
    for mid, dl in rows[:top]:
        print(f"{dl:>12,}  {mid}")
    return [mid for mid, _ in rows]


def repo_files(repo: str):
    tree = get(f"{API}/models/{repo}/tree/main")
    return sorted((f.get("size", 0), f["path"]) for f in tree if f.get("type") == "file")


def show_gguf(candidates, count: int):
    for repo in candidates[:1]:
        print(f"\n=== GGUF files in {repo} ===")
        files = repo_files(repo)
        small = [(s, p) for s, p in files if p.lower().endswith((".gguf", ".bin"))]
        for s, p in sorted(small)[:count]:
            print(f"{human(s):>10}  {p}")
        print(f"...total files in repo: {len(files)}")


def main():
    ap = argparse.ArgumentParser(description="Scout Hugging Face models and GGUF sizes.")
    ap.add_argument("--search", help="search term for the Hub")
    ap.add_argument("--top", type=int, default=20, help="how many results to list (default 20)")
    ap.add_argument("--gguf", action="store_true", help="also show smallest GGUF files of the best match")
    ap.add_argument("--repo", help="inspect a specific OWNER/NAME repo instead of searching")
    ap.add_argument("--files", type=int, default=8, help="how many GGUF files to list (default 8)")
    args = ap.parse_args()

    if args.repo:
        files = repo_files(args.repo)
        total = sum(s for s, _ in files)
        print(f"=== {args.repo}: {len(files)} files, {human(total)} total ===")
        for s, p in sorted(files)[: args.files]:
            print(f"{human(s):>10}  {p}")
        return

    if not args.search:
        ap.error("give --search TERM or --repo OWNER/NAME")

    ids = search_models(args.search, args.top)
    if args.gguf:
        cands = [i for i in ids if "gguf" in i.lower()] or ids
        if cands:
            show_gguf(cands, args.files)


if __name__ == "__main__":
    import urllib.parse  # used only by search_models; imported late for clarity
    main()
