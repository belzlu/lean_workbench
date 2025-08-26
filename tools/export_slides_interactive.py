#!/usr/bin/env python3
"""
Interactive wrapper for tools/export_slides.py
Prompts for deck file, format, client, preset, tags, selector, and scale, then exports slides.
"""
from __future__ import annotations

import os
import pathlib
import sys
import re
from typing import List


def find_html_files(root: pathlib.Path) -> List[pathlib.Path]:
    files: List[pathlib.Path] = []
    for p in root.rglob("*.html"):
        # Skip venvs or tool cache dirs
        if any(seg in {".venv", "node_modules", "dist", "build", "__pycache__"} for seg in p.parts):
            continue
        files.append(p)
    # Prefer top-level decks first
    files.sort(key=lambda p: (len(p.parts), str(p).lower()))
    return files


def prompt(msg: str, default: str | None = None, validator=None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        val = input(f"{msg}{suffix}: ").strip()
        if not val and default is not None:
            val = default
        if not validator or validator(val):
            return val
        print("Invalid value, please try again.")


def yesno(msg: str, default_yes: bool = True) -> bool:
    d = "Y/n" if default_yes else "y/N"
    ans = input(f"{msg} ({d}): ").strip().lower()
    if not ans:
        return default_yes
    return ans in {"y", "yes"}


def main() -> None:
    ws = pathlib.Path(os.getcwd())
    htmls = find_html_files(ws)
    if not htmls:
        print("No .html decks found in this workspace.")
        sys.exit(1)

    print("Select a deck to export:")
    for i, p in enumerate(htmls[:50], start=1):
        print(f"  {i:2d}. {p.relative_to(ws)}")
    print("  …") if len(htmls) > 50 else None

    def valid_idx(s: str) -> bool:
        return s.isdigit() and 1 <= int(s) <= min(len(htmls), 50)

    choice = prompt("Enter number (or path)", default="1")
    if valid_idx(choice):
        deck = htmls[int(choice) - 1]
    else:
        deck = pathlib.Path(choice)
        if not deck.is_absolute():
            deck = ws / deck
        if not deck.exists():
            print(f"Deck not found: {deck}")
            sys.exit(1)

    # Defaults
    deck_name = deck.stem
    client_default = re.sub(r"[^A-Za-z0-9]+", " ", deck_name).strip().title() or "Unknown"
    format_ = prompt("Format (png/pdf)", default="png", validator=lambda v: v in {"png", "pdf"})
    selector = prompt("Slide selector", default=".slide-deck-page,.page")
    scale = prompt("Scale (1.0–2.0)", default="2")
    client = prompt("Client", default=client_default)
    preset = prompt("Preset (optional)", default="")
    tags = prompt("Tags (comma-separated)", default="LLM,Review")

    out_dir = ws / "temp" / "exports"
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        from tools.export_slides import export_deck  # type: ignore
    except Exception as e:
        print("Playwright not available or import failed. Install first:\n  python3 -m pip install playwright && python3 -m playwright install chromium")
        sys.exit(1)

    manifest = export_deck(
        input_path=deck,
        output_dir=out_dir,  # exporter will add timestamped folder
        selector=selector,
        fmt=format_,
        client=client or None,
        preset=preset or None,
        user_tags=[t.strip() for t in tags.split(',') if t.strip()],
        scale=max(1.0, min(float(scale or 1.0), 3.0)),
    )

    slides = len(manifest.get("slides", []))
    print(f"Done. Exported {slides} slides. See: {out_dir}")


if __name__ == "__main__":
    main()
