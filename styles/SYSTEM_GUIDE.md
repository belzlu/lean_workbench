# Design System & Agent Operating Guide

This guide provides a top-to-bottom operating manual for creating flexible, dynamic, and cohesive proposal decks. It builds on the existing CSS and component blocks.

---

## A) Flexibility & Dynamic Combinations

### A1. Composable Primitives (what you mix)
- **Containers**: `.page--letter`, `.grid-12`, `.l-split`, `.l-split-rev`, `.l-stack`, `.two-col`.
- **Blocks**: Headline (H2), `.lede`, `.kpi-grid`, `.inline-callout`, `.table`, `.timeline`, `.figure` (image/SVG), `.refs`.
- **Surfaces**: `bg-plate`, `bg-subtle`, `has-gradient` + `bg-grad--*`, `.text-plate`.
- **Accents**: `.kicker`, `.text-good`, `.text-bad`, `.muted`.

### A2. Variation Knobs (how you create permutations)

For any slide, set 5 switches:
1.  **Orientation**: text-first vs visual-first
2.  **Ratio**: 60/40, 50/50, 40/60 (use `.l-split` for 60/40 and `.l-split-rev` to flip)
3.  **Density**: low (≤120 words), medium (150–200), high (≤250; only for tables/financials)
4.  **Surface**: plain, grad-soft (linear-3/6), grad-hero (linear-1), radial-1 (dividers)
5.  **Figure type**: none, bar, line, area, table, infographic, timeline

**Rule of rhythm**: Do not repeat the same orientation and surface back-to-back. Alternate at least one of: orientation, ratio, or surface every slide.

### A3. Permutation Shorthand (for codex/agents)

Use a short code to specify a layout:

`[Layout]-[Emphasis]-[Ratio]-[Surface]-[Figure]-[Density]`

**Examples**:
- `LS-T60-G6-BAR-M` → L-split, Text-first 60/40, Linear-6 gradient, Bar chart, Medium density.
- `TC-V50-PLAIN-TABLE-H` → Two-column, Visual-first 50/50, Plain surface, Table, High density.
- `HERO-T100-G1-KPI-L` → Hero cover, Text, Linear-1 gradient, KPI, Low density.

---

## B) Cohesiveness Rules (deck-wide)
1.  **Grid & spacing**: Use `.grid-12` for complex slides. Keep .18in gaps; never nest grids more than one level.
2.  **Type rhythm**: Max 3 text sizes on a slide (title + one subhead + body). Body line height 1.5; lede 1.6.
3.  **Color discipline**: Body text always dark on light. Use blue for emphasis, coral only for risks/contrast.
4.  **Gradient cadence**: Max 1 gradient every 3–4 slides. Avoid gradients behind `.table` or long lists.
5.  **Icons & callouts**: Consistent icon size; keep `.inline-callout` to ≤1 per slide.
6.  **Citations**: Superscript anchors `<sup class="fn">[n]</sup>` with a `.refs` list at the bottom.
7.  **Title hygiene**: Left-aligned, ≤14 words, sentence case. Do not repeat a title anywhere in the deck.
8.  **Numerical consistency**:
    - Currency: $12,345 (no cents unless critical).
    - Percent: 12% (one decimal only if needed).
    - Multipliers: 3.2× (use the × sign).
9.  **Rhythm pattern (suggested)**: Text-dominant → Visual-dominant → Table/Financial → Visual-dominant (repeat).

---

## C) Matching Design to Content (decision trees)

### C1. Slide layout decision
- If you have 1–2 short paragraphs + 3 KPIs → H2 + KPI row.
- If you need contrast between “Problem” and “Solution” → L-split text-first.
- If you have one major figure (chart or photo) → visual-first L-split or two-col.
- If you have 10+ numbers, assumptions, or fees → `.table` centered, plain surface.
- If you’re announcing a section/close → HERO with linear-3 (soft) or linear-1 (bold).

### C2. Data shape → Figure type
- Trend over time (≥6 periods): Line (add goal band).
- Category compare (≤8 categories): Bar (horizontal for long labels).
- Compositions with few parts (≤5): Stacked bar; only use donut if labels are very short.
- Distribution: Column or a simple strip plot.
- Ranges/uncertainty: Area with band or error whiskers.
- Before/after or ROI build: Waterfall.
- If table beats chart: more than 12 values, or precise reading required.

### C3. Optimization rules (print-safe)
- Axes start at zero (unless unavoidable; then mark break).
- Label series directly; minimize legends.
- Use Sword blue series as the primary; use coral only for comparator or risk.
- Stroke weights: 1.25–1.5pt lines; 8–12pt bar gaps; min text 10pt on figures.
- Export figures at 300 PPI; full-width figure = 2550 px on 8.5in page.

---

## D) Dynamic Permutation Matrix (by narrative section)

- **1. Title / KPI opener**: `HERO-T100-G1-KPI-L` | Alt: `HERO-T100-G3-KPI-L`
- **2. Decision in one line**: `STD-T100-PLAIN-NONE-L` | Alt: `LS-T60-G6-BAR-M`
- **3. MSK cost problem**: `TC-T50-PLAIN-BAR-M` | Alt: `LS-V60-PLAIN-LINE-M`
- **4. Drivers of ROI**: `LS-T60-PLAIN-NONE-M` | Alt: `LS-V40-G5-INFO-L`
- **5. Sword vs. Hinge**: `TC-T50-PLAIN-TABLE-H` | Alt: `LS-T60-PLAIN-BAR-M`
- **6. Financial case**: `STD-T100-PLAIN-TABLE-H` | Alt: `LS-V60-G6-LINE-M`
- **7. Trust in numbers**: `LS-T60-PLAIN-NONE-M` | Alt: `TC-T50-PLAIN-INFO-M`
- **8. Member experience**: `LS-V60-G5-IMAGE-M` | Alt: `TC-T50-PLAIN-NONE-M`
- **9. Clinical evidence**: `TC-V50-PLAIN-LINE-M` | Alt: `TC-V50-PLAIN-BAR-M`
- **10. Guarantees & SLAs**: `STD-T100-PLAIN-NONE-M` + `.inline-callout` | Alt: `LS-T60-PLAIN-TABLE-M`
- **11. Implementation**: `STD-T100-PLAIN-TIMELINE-M` | Alt: `LS-T60-PLAIN-INFO-M`
- **12. Pricing**: `STD-T100-PLAIN-NONE-M` | Alt: `TC-T50-PLAIN-TABLE-H`
- **13. Scenario planning**: `TC-V50-G6-AREA-M` | Alt: `LS-V60-PLAIN-LINE-M`
- **14. Scope you buy**: `GRID-T100-PLAIN-NONE-M` | Alt: `TC-T50-PLAIN-INFO-M`
- **15. Close**: `HERO-T100-G3-NONE-L` | Alt: `STD-T100-PLAIN-NONE-L`

---

## E) Chart & Figure Playbook

- **Compare ROI**: Horizontal bar, label on bars.
- **Sensitivity**: Line with markers, label each point.
- **Financial build**: Waterfall (fees neutral, net blue, gap coral).
- **Outcomes pre/post**: Grouped bar, show deltas.
- **Risk avoidance**: Column with target band.
- **Table instead**: >12 values, mixed units, or precision needed.

---

## F) Additional Utilities

```css
/* Additional lightweight utilities */
.two-col { columns: 2; column-gap: .4in; }
.figure { margin-top: .18in; }
.figure--wide img { width: 100%; }
.figure--half { max-width: 48%; }
.badge { display: inline-block; padding: 4px 8px; border: 1px solid var(--sword-gray-300); border-radius: 12px; font-size: 10pt; }
.icon-list li { display: flex; gap: 8px; align-items: flex-start; }
```

---

## G) Gradient Usage

- **Linear-1 (bold)**: Cover, major section opener, "why now" slide.
- **Linear-3 (soft)**: Section open/close, final close.
- **Linear-5 (veil)**: When copy sits on a gradient (use with `.text-plate`).
- **Linear-6 (subtle blue)**: Analytical pages with charts.
- **Radial-1**: Divider/ambience behind a single image or quote.

---

## H) Agent Selection Pseudo-logic

**INPUTS**: `word_count`, `bullets`, `has_table`, `has_kpis`, `has_figure`, `figure_kind`, `comparator`, `section_role`

1.  `surface` = (`section_role` in `{cover, close, divider}`) ? `GRAD_SOFT` : `PLAIN`
    - if `cover` → `GRAD_HERO`
2.  if `has_kpis` and not `has_table`:
    - `layout` = `HERO` or `STD`; add KPI row; `density` = `LOW-MED`
3.  else if `has_table`:
    - `layout` = `TWO_COL` or `STD`; `surface` = `PLAIN`; `density` = `HIGH`
4.  else if `has_figure`:
    - `layout` = `L_SPLIT`; `emphasis` = `VISUAL_FIRST` if figure is strong; `ratio` = `60/40`
5.  else:
    - `layout` = `STD`; `density` = `MED`
6.  `figure_type` = choose by data shape:
    - trend -> `LINE`; compare -> `BAR`; composition -> `STACKED`; waterfall -> `WATERFALL`
7.  Enforce rhythm: don’t repeat `{layout, surface}` with previous slide.
8.  Run title checks: ≤14 words, unique, sentence case.
