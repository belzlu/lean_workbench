#!/usr/bin/env python3
"""
Export a comprehensive JSON description of a deck: document title, slide headers,
layout classes, component presence, bullets, KPIs, and footer text.

Usage:
  python3 tools/export_deck_json.py --input proposal_36.html \
    --output-dir temp/exports --selector ".slide-deck-page,.page"

Requires Playwright (python) and Chromium installed.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time
import re
from typing import Any, Dict, List, Set


def clean_text(s: str) -> str:
    s = (s or "").strip()
    s = re.sub(r"\s+", " ", s)
    return s


def main() -> None:
    ap = argparse.ArgumentParser(description="Export a rich deck JSON for narrative/design review")
    ap.add_argument("--input", required=True, help="Path to deck HTML file")
    ap.add_argument("--selector", default=".slide-deck-page,.page", help="CSS selector for slide elements")
    ap.add_argument("--output-dir", default="temp/exports", help="Directory for output JSON (timestamped folder)")
    args = ap.parse_args()

    input_path = pathlib.Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input not found: {input_path}")

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except Exception:
        raise SystemExit(
            "Playwright not available. Install with: python3 -m pip install playwright && python3 -m playwright install chromium"
        )

    ts = time.strftime("%Y%m%d-%H%M%S")
    out_root = pathlib.Path(args.output_dir)
    out_dir = out_root / f"{input_path.stem}-{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1100, "height": 1500}, device_scale_factor=1.5)
        page = context.new_page()
        page.goto(input_path.resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(150)

        deck_title = page.title()
        roots = page.locator(args.selector)
        count = roots.count()
        if count == 0:
            raise SystemExit(f"No slide elements found with selector '{args.selector}'")

        used_classes: Dict[str, int] = {}
        slides: List[Dict[str, Any]] = []

        for i in range(count):
            root = roots.nth(i)
            idx = i + 1

            # Root classes
            root_classes = (root.get_attribute("class") or "").split()
            for c in root_classes:
                if not c:
                    continue
                used_classes[c] = used_classes.get(c, 0) + 1

            # Header (prefer h1/.title else h2)
            header = None
            for sel in ["h1, .title", "h2, .page-title"]:
                loc = root.locator(sel).first
                if loc.count() > 0:
                    header = clean_text(loc.inner_text())
                    if header:
                        break

            # Layout classes inside slide
            layout_classes: Set[str] = set()
            for el in root.locator("[class*=layout-]").all():
                cls = (el.get_attribute("class") or "").split()
                for c in cls:
                    if c.startswith("layout-"):
                        layout_classes.add(c)
                        used_classes[c] = used_classes.get(c, 0) + 1

            # Components presence & counts
            comp_defs = {
                "lede_bullets": ".lede-bullets",
                "pillars": ".pillars",
                "kpis": ".kpis",
                "feature_list": ".feature-list",
                "data_table": "table.data-table",
                "stat_callout": ".stat-callout",
                "quote_block": ".quote-block",
                "process_steps": ".process-steps",
                "bullets": "ul.bullets, ul.bullets-large",
                "rule": "hr.rule",
                "footer": ".footer",
            }
            components: Dict[str, Any] = {}
            for name, sel in comp_defs.items():
                components[name] = root.locator(sel).count()

            # Bullets capture
            def bullets_for(sel: str) -> List[str]:
                items: List[str] = []
                for li in root.locator(f"{sel} li").all():
                    items.append(clean_text(li.inner_text()))
                return items

            bullets = {
                "lede_bullets": bullets_for(".lede-bullets"),
                "bullets": bullets_for("ul.bullets"),
                "bullets_large": bullets_for("ul.bullets-large"),
                "pillars": bullets_for(".pillars"),
                "feature_list": bullets_for(".feature-list"),
                "process_steps": bullets_for(".process-steps"),
            }

            # KPI capture
            kpi_items: List[Dict[str, str]] = []
            for k in root.locator(".kpis .kpi").all():
                val = clean_text((k.locator(".kpi-val, .val").first.inner_text() if k.locator(".kpi-val, .val").count() else ""))
                lbl = clean_text((k.locator(".kpi-label, .lbl").first.inner_text() if k.locator(".kpi-label, .lbl").count() else ""))
                if not val and not lbl:
                    txt = clean_text(k.inner_text())
                    kpi_items.append({"text": txt})
                else:
                    kpi_items.append({"value": val, "label": lbl})

            # Footer text
            footer_text = None
            f = root.locator(".footer").first
            if f.count() > 0:
                footer_text = clean_text(f.inner_text())

            # Text sample
            sample = clean_text(root.inner_text())[:280]

            slides.append({
                "index": idx,
                "header": header,
                "root_classes": root_classes,
                "layout_classes": sorted(layout_classes),
                "components": components,
                "bullets": bullets,
                "kpis": kpi_items,
                "footer": footer_text,
                "text_sample": sample,
            })

        doc = {
            "deck_file": str(input_path),
            "created_at": int(time.time()),
            "title": deck_title,
            "selector": args.selector,
            "slides": slides,
            "used_classes": used_classes,
        }

        out_path = out_dir / "deck.json"
        out_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")

        context.close()
        browser.close()

    print(json.dumps({"status": "ok", "output": str(out_path), "slides": len(slides)}, indent=2))


if __name__ == "__main__":
    main()
