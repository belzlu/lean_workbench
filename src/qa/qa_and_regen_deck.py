#!/usr/bin/env python3
"""
QA and regenerate slide decks to fix layout issues without violating no-inline-style rules.

Approach (lightweight):
- Detect paragraphs likely to overflow (heuristic by length) and apply a CSS class to shrink.
- Ensure a .qa-shrink rule is present in the deck <style>.
- Do not add inline style attributes.

Note: This is a heuristic pass. For precise layout, pair with the Playwright margin audit.
"""
import argparse
from pathlib import Path
from typing import Optional

from bs4 import BeautifulSoup


SHRINK_CLASS = "qa-shrink"
SHRINK_RULE = ".qa-shrink { font-size: 10pt !important; line-height: 1.4 !important; }"


def ensure_shrink_rule(soup: BeautifulSoup) -> None:
    head = soup.find("head")
    if not head:
        return
    style_tags = head.find_all("style")
    if style_tags:
        # Append to the last style tag if rule not present
        last = style_tags[-1]
        css = last.string or ""
        if SHRINK_RULE not in css:
            last.string = (css + "\n" + SHRINK_RULE).strip()
    else:
        new_style = soup.new_tag("style")
        new_style.string = SHRINK_RULE
        head.append(new_style)


def fix_overflow(file_path: Path, para_len_threshold: int = 500) -> int:
    """
    Analyzes and mitigates potential overflow by shrinking very long paragraphs.

    Returns the number of elements adjusted.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    ensure_shrink_rule(soup)

    adjusted = 0
    slides = soup.find_all(class_="slide-deck-page")
    for i, slide in enumerate(slides):
        paragraphs = slide.find_all("p")
        for p in paragraphs:
            if len(p.get_text(strip=True)) > para_len_threshold and SHRINK_CLASS not in (p.get("class") or []):
                print(f"[qa] Slide {i+1}: shrinking a long paragraph")
                classes = p.get("class") or []
                classes.append(SHRINK_CLASS)
                p["class"] = classes
                adjusted += 1

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(str(soup))
    return adjusted


def main():
    parser = argparse.ArgumentParser(description="QA and regenerate slide decks (non-inline fixes)")
    parser.add_argument("file", type=str, help="The HTML slide deck to process.")
    parser.add_argument("--threshold", type=int, default=500, help="Paragraph length threshold for shrink class")
    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.is_file():
        print(f"Error: File not found at {file_path}")
        return

    adjusted = fix_overflow(file_path, args.threshold)
    print(f"Finished processing {file_path}. Adjusted elements: {adjusted}.")


if __name__ == "__main__":
    main()
