# Design Direction: Sistem Temu Balik Dokumen (Nazief & Adriani & VSM)

## Design Read
Reading this as: Academic Document Retrieval & Corpus Analysis Workbench for Indonesian computer science students and lecturers, in an Archival Editorial / Paper-and-Ink Index style, dial ENERGY 2 / RHYTHM 2 / MOTION 1.

## Three Dials
- **ENERGY 2 (Balanced)**: Confident editorial masthead with serif title, sharp hairline rules, and one deliberate vermilion index accent. No neon gradients, glows, or glassmorphism.
- **RHYTHM 2 (Consistent with intentional breaks)**: Asymmetric index-and-reading-sheet split on Tab 1; flat typographic vertical flow on Tab 2; live stemmer workbench plus trace ledger on Tab 3; prominent query bar plus ranked ledger and tabular matrices on Tab 4.
- **MOTION 1 (Calm)**: Hover, active, and focus states only, with zero looping animations and full `prefers-reduced-motion: reduce` support.

## Palette (2 core neutrals + 1 deliberate accent + 1 semantic status)
- **Light Mode (Default, Archival Paper)**:
  - Ground: `#F7F5F0` (warm paper reduces glare during document reading)
  - Surface: `#FFFFFF` (crisp reading sheet contrast)
  - Primary Ink: `#18181B` (17.72:1 on white)
  - Secondary Ink: `#52504A` (8.06:1 on white)
  - Control Border: `#878278` (3.82:1 non-text contrast on white)
  - Accent (Vermilion Index Ink): `#A63418` (6.72:1 on white)
  - Semantic Relevant (Deep Pine): `#16533D` on `#E8F3EE` (7.90:1)
- **Dark Mode (Warm Charcoal Ink, via toggle)**:
  - Ground: `#141311`
  - Surface: `#1E1D1A`
  - Primary Ink: `#F2EFE9` (14.69:1 on surface)
  - Secondary Ink: `#BDB8AD` (8.53:1 on surface)
  - Control Border: `#757168` (3.47:1 non-text contrast on surface)
  - Accent: `#F08365` (6.53:1 on surface, `#141311` text on accent = 7.20:1)
  - Semantic Relevant: `#8BE0BE` on `#162A22` (9.73:1)

## Typography
- **Headings & Document Titles**: `Georgia, "Palatino Linotype", "Book Antiqua", serif` (scholarly editorial authority suited to linguistic & document analysis).
- **UI Body & Tables**: `"Segoe UI", system-ui, -apple-system, sans-serif` (clean legibility at dense table sizes).
- **Tokens, Paths, Formulas & Matrices**: `"Cascadia Mono", Consolas, monospace` with `font-variant-numeric: tabular-nums` (aligned numerical comparison).

## Identity Motif
- Crisp 1px archival hairline rules, serif section headings paired with monospace document IDs (`D1`, `D2`, ...), and a restrained vermilion active underline / primary action ink.
