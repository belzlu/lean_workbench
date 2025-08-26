#!/usr/bin/env python3
"""
Audit print margins and layout overflow for Sword slide decks.

Checks performed per HTML file:
- Each .slide-deck-page fits its content without vertical/horizontal overflow
  (scrollHeight/clientHeight and bounding boxes vs slide bounds).
- Inline style attributes are not used (enforces class-only styling).

Requires: playwright (Python)
Run once to install browser engines:
    python -m playwright install chromium

Usage:
    python tools/audit_print_margins.py path/to/deck.html
    python tools/audit_print_margins.py temp/*.html

Exit code: 0 if all files pass; 1 if any issues detected.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Any

from playwright.sync_api import sync_playwright


RESULT_OK = "OK"


def find_files(patterns: List[str]) -> List[Path]:
    files: List[Path] = []
    for p in patterns:
        pth = Path(p)
        if any(ch in p for ch in "*?[]"):
            files.extend(sorted(Path().glob(p)))
        elif pth.is_dir():
            files.extend(sorted(pth.rglob("*.html")))
        elif pth.is_file():
            files.append(pth)
        else:
            print(f"[warn] No match for: {p}")
    # De-dupe
    uniq = []
    seen = set()
    for f in files:
        if f.resolve() not in seen:
            uniq.append(f)
            seen.add(f.resolve())
    return uniq


def audit_file(browser, file_path: Path, selector: str) -> Dict[str, Any]:
    page = browser.new_page(viewport={"width": 960, "height": 540, "deviceScaleFactor": 1})
    url = file_path.resolve().as_uri()
    page.goto(url)

    # JS to evaluate on the page for slide checks
    # Pass selector dynamically (can be multiple comma-separated selectors)
    script = (
            "(() => {"\
            "const rawSel = " + repr(selector) + ";"\
            "const sels = rawSel.split(',').map(s=>s.trim()).filter(Boolean);"\
            "const nodeSets = sels.map(s=>Array.from(document.querySelectorAll(s)));"\
            "const slides = Array.from(new Set([].concat(...nodeSets)));"\
            "const results = [];"\
            "slides.forEach((slide, idx) => {"\
            "slide.scrollIntoView({block:'start'});"\
            "const rect = slide.getBoundingClientRect();"\
            "const clientW = slide.clientWidth;const clientH=slide.clientHeight;"\
            "const scrollW=slide.scrollWidth;const scrollH=slide.scrollHeight;"\
            "const inlineStyled = slide.querySelectorAll('[style]');"\
            "const elems = Array.from(slide.querySelectorAll('*')).filter(el => !(el instanceof HTMLStyleElement) && !(el instanceof HTMLScriptElement));"\
            "let spillCount=0;let spillSamples=[];const tol=1;"\
            "elems.forEach(el=>{const r=el.getBoundingClientRect();const over=r.bottom>rect.bottom+tol||r.top<rect.top-tol||r.left<rect.left-tol||r.right>rect.right+tol;if(over){spillCount++;if(spillSamples.length<5){spillSamples.push({tag:el.tagName.toLowerCase(),class:el.className,bbox:{x:r.x,y:r.y,w:r.width,h:r.height}});}}});"\
            "const hasOverflowY=scrollH>clientH+tol;const hasOverflowX=scrollW>clientW+tol;"\
            "results.push({index:idx+1,client:{w:clientW,h:clientH},scroll:{w:scrollW,h:scrollH},overflow:{x:hasOverflowX,y:hasOverflowY},spill:{count:spillCount,samples:spillSamples},inlineStyles:inlineStyled.length});"\
            "});return results;})();"
        )

    results = page.evaluate(script)
    page.close()

    issues = []
    for s in results:
        slide_issues = []
        if s["overflow"]["y"] or s["overflow"]["x"]:
            slide_issues.append(
                {
                    "type": "overflow",
                    "details": {
                        "client": s["client"],
                        "scroll": s["scroll"],
                        "overflow": s["overflow"],
                    },
                }
            )
        if s["spill"]["count"] > 0:
            slide_issues.append(
                {
                    "type": "spill",
                    "count": s["spill"]["count"],
                    "samples": s["spill"]["samples"],
                }
            )
        if s["inlineStyles"] > 0:
            slide_issues.append(
                {
                    "type": "inline-styles",
                    "count": s["inlineStyles"],
                }
            )
        issues.append({"slide": s["index"], "issues": slide_issues})

    has_any = any(len(s["issues"]) > 0 for s in issues)
    status = RESULT_OK if not has_any else "ISSUES"

    return {
        "file": str(file_path),
        "status": status,
        "slides": results,
        "issues": issues,
    }


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Audit slide deck print margins and overflow")
    parser.add_argument("paths", nargs="+", help="HTML files, directories, or glob patterns")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON instead of human-readable summary")
    parser.add_argument("--selector", default=".slide-deck-page,.page", help="CSS selector(s) for pages (comma-separated)")
    args = parser.parse_args(argv)

    files = find_files(args.paths)
    if not files:
        print("No files found to audit.")
        return 1

    exit_code = 0
    reports: List[Dict[str, Any]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for f in files:
                rep = audit_file(browser, f, args.selector)
                reports.append(rep)
        finally:
            browser.close()

    if args.as_json:
        print(json.dumps(reports, indent=2))
    else:
        for rep in reports:
            print(f"\nFile: {rep['file']}\nStatus: {rep['status']}")
            for slide in rep["issues"]:
                if not slide["issues"]:
                    continue
                print(f"  Slide {slide['slide']}: ")
                for iss in slide["issues"]:
                    if iss["type"] == "overflow":
                        ov = iss["details"]["overflow"]
                        cl = iss["details"]["client"]
                        sc = iss["details"]["scroll"]
                        print(f"    - Overflow (x:{ov['x']} y:{ov['y']}) client={cl} scroll={sc}")
                    elif iss["type"] == "spill":
                        print(f"    - Spilled elements: {iss['count']}")
                    elif iss["type"] == "inline-styles":
                        print(f"    - Inline styles present: {iss['count']}")

    if any(rep["status"] != RESULT_OK for rep in reports):
        exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
