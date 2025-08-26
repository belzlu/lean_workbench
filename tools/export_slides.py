#!/usr/bin/env python3
"""
Export each slide in an HTML deck to individual PNG or PDF files and generate a JSON manifest
with deck metadata and tags. Designed for drag-and-drop into ChatGPT/Gemini for visual review.

Usage:
  python3 tools/export_slides.py --input temp/ascension_case_deck.html \
    --output-dir temp/exports --format png --selector ".slide-deck-page,.page" \
    --client "NorthRiver" --preset "narrative" --tags "CFO,ROI,Guarantee"

Notes:
  - Requires Playwright. If not installed, run:
      python3 -m pip install playwright && python3 -m playwright install chromium
  - Default selector matches both .slide-deck-page and .page per repo conventions.
  - PNG is recommended for drag-and-drop into LLM chat tools; PDF also supported.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import pathlib
import re
import sys
import time
from typing import List, Dict, Any

try:
    from playwright.sync_api import sync_playwright, Page, Locator
except Exception as e:
    print("Playwright not available. Install with:\n  python3 -m pip install playwright && python3 -m playwright install chromium", file=sys.stderr)
    raise


@dataclasses.dataclass
class SlideMeta:
    index: int
    filename: str
    title: str | None
    classes: List[str]
    text_sample: str | None
    tags: List[str]


KEYWORD_TAGS: Dict[str, str] = {
    r"\bROI\b": "ROI",
    r"\bPMPY\b": "PMPY",
    r"\bguarantee|guaranteed\b": "Guarantee",
    r"\bDPT\b": "DPT",
    r"\bThrive Pad|tablet|BYOD\b": "Hardware",
    r"\bclaims\b": "Claims",
    r"\bsensitivity|scenario\b": "Sensitivity",
    r"\bappendix\b": "Appendix",
}


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\-\s_]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text[:60] or "slide"


def ensure_dir(path: pathlib.Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def auto_tags(text: str) -> List[str]:
    tags = set()
    for pattern, tag in KEYWORD_TAGS.items():
        if re.search(pattern, text, re.IGNORECASE):
            tags.add(tag)
    return sorted(tags)


def extract_title_text(root: Locator) -> str | None:
    for sel in ["h1", "h2", ".title", ".page-title"]:
        el = root.locator(sel).first
        try:
            if el.count() > 0:
                t = (el.inner_text() or "").strip()
                if t:
                    return re.sub(r"\s+", " ", t)
        except Exception:
            continue
    return None


def extract_text_sample(root: Locator, max_len: int = 240) -> str | None:
    txt = (root.inner_text() or "").strip()
    txt = re.sub(r"\s+", " ", txt)
    return txt[:max_len] if txt else None


def export_deck(
    input_path: pathlib.Path,
    output_dir: pathlib.Path,
    selector: str,
    fmt: str,
    client: str | None,
    preset: str | None,
    user_tags: List[str],
    scale: float,
) -> Dict[str, Any]:
    ensure_dir(output_dir)
    manifest: Dict[str, Any] = {
        "deck_file": str(input_path),
        "created_at": int(time.time()),
        "client": client,
        "preset": preset,
        "format": fmt,
        "selector": selector,
        "scale": scale,
        "slides": [],
        "tags": user_tags,
    }

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1100, "height": 1500}, device_scale_factor=scale)
        page = context.new_page()
        url = input_path.resolve().as_uri()
        page.goto(url, wait_until="load")
        page.wait_for_timeout(200)  # small settle

        # Use a single Locator with a union selector (comma) which is already de-duplicated by the engine
        roots = page.locator(selector)
        count = roots.count()
        if count == 0:
            raise SystemExit(f"No slide elements found with selector '{selector}'")

        for i in range(count):
            root = roots.nth(i)
            # Scroll into view to ensure rendering
            root.scroll_into_view_if_needed()
            bbox = root.bounding_box()
            classes = (root.get_attribute("class") or "").split()
            title_text = extract_title_text(root)
            sample = extract_text_sample(root)
            idx = i + 1
            base = f"{idx:02d}-{slugify(title_text or 'slide')}"

            if fmt == "png":
                out_file = output_dir / f"{base}.png"
                page.screenshot(path=str(out_file), clip=bbox)  # type: ignore[arg-type]
            else:  # pdf
                out_file = output_dir / f"{base}.pdf"
                # Render only the element by temporarily wrapping with a print layout
                # For simplicity, emulate by screenshot + single-page PDF fallback
                png_tmp = output_dir / f"{base}.png"
                page.screenshot(path=str(png_tmp), clip=bbox)  # type: ignore[arg-type]
                try:
                    # Optional: convert PNG to PDF if img2pdf available
                    import img2pdf  # type: ignore
                    with open(out_file, "wb") as f:
                        f.write(img2pdf.convert(str(png_tmp)))
                    png_tmp.unlink(missing_ok=True)
                except Exception:
                    # Fallback: keep PNG if conversion not available
                    out_file = png_tmp

            # Tagging
            tags = sorted(set(user_tags) | set(auto_tags(sample or "") + auto_tags(title_text or "")))

            manifest["slides"].append(dataclasses.asdict(SlideMeta(
                index=idx,
                filename=str(out_file),
                title=title_text,
                classes=classes,
                text_sample=sample,
                tags=tags,
            )))

        context.close()
        browser.close()

    # Write manifest
    with open(output_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    # Optional zip bundle
    try:
        import zipfile
        zip_path = output_dir.with_suffix(".zip")
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for s in manifest["slides"]:
                z.write(s["filename"], arcname=pathlib.Path(s["filename"]).name)
            z.write(output_dir / "manifest.json", arcname="manifest.json")
        manifest["zip"] = str(zip_path)
    except Exception:
        pass

    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description="Export slides to images with manifest for LLM review")
    ap.add_argument("--input", required=True, help="Path to deck HTML file")
    ap.add_argument("--output-dir", default="temp/exports", help="Directory for exported slides")
    ap.add_argument("--selector", default=".slide-deck-page,.page", help="CSS selector for slide elements")
    ap.add_argument("--format", choices=["png", "pdf"], default="png", help="Export format")
    ap.add_argument("--client", default=None, help="Client name (for manifest)")
    ap.add_argument("--preset", default=None, help="Preset or deck type (for manifest)")
    ap.add_argument("--tags", default=None, help="Comma-separated tags to apply to all slides")
    ap.add_argument("--scale", type=float, default=1.0, help="Device scale factor for crisper PNGs (1.0–2.0)")
    args = ap.parse_args()

    input_path = pathlib.Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input not found: {input_path}")

    ts = time.strftime("%Y%m%d-%H%M%S")
    deck_name = input_path.stem
    out_root = pathlib.Path(args.output_dir)
    output_dir = out_root / f"{deck_name}-{ts}"

    tags = [t.strip() for t in (args.tags.split(',') if args.tags else []) if t.strip()]

    manifest = export_deck(
        input_path=input_path,
        output_dir=output_dir,
        selector=args.selector,
        fmt=args.format,
        client=args.client,
        preset=args.preset,
        user_tags=tags,
        scale=max(1.0, min(args.scale, 3.0)),
    )

    print(json.dumps({"status": "ok", "output_dir": str(output_dir), "slides": len(manifest.get("slides", [])), "zip": manifest.get("zip")}, indent=2))


if __name__ == "__main__":
    main()
