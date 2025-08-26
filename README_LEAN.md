# Lean Workbench

This folder is a curated copy of the repo with only the essentials to iterate on the current deck.

Included:
- Deck: proposal_36.html (or your chosen deck)
- Export tools: tools/export_slides.py, tools/export_slides_interactive.py, tools/export_deck_json.py
- QA tools: src/qa/qa_and_regen_deck.py, src/qa/audit_print_margins.py (requires Playwright Chromium)
- Styles: styles/
- VS Code tasks: .vscode/tasks.json (prompts enabled for export)

Quick start:
1) Ensure Playwright is installed in your venv:
   python3 -m pip install playwright
   python3 -m playwright install chromium
2) Open this folder in VS Code and run the export task, or:
   python3 tools/export_slides.py --input proposal_36.html --output-dir temp/exports --format png --selector ".slide-deck-page,.page" --scale 2

Notes:
- This is a copy; the original repo remains unchanged.
- Add/remove files here freely. You can regenerate the workbench anytime via tools/create_lean_workbench.py.
