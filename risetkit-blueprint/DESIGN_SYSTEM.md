# RisetKit — Design System

**Product feel:** modern SaaS workspace inspired by the clarity and density of Linear and Notion.  
**Important:** inspiration only; do not copy proprietary branding, exact layouts, icons, or assets.

## 1. Design principles

1. Calm and focused: research content is the hero, not decoration.
2. Evidence is visible: citations and provenance must be easy to inspect.
3. Dense but readable: support academic metadata without spreadsheet-like clutter.
4. Progressive disclosure: advanced settings stay out of the primary workflow.
5. Consistent states: loading, empty, error, partial, and success states are designed.
6. Accessible by default: keyboard navigation, semantic controls, contrast, and focus states.
7. Responsive: desktop-first; tablet supported; mobile remains usable for basic navigation and reading.

## 2. Brand direction

- Name: RisetKit
- Tagline: “Research smarter. Verify everything.”
- Personality: thoughtful, precise, trustworthy, approachable, developer-friendly.
- Avoid: childish AI mascots, excessive gradients, neon cyberpunk styling, fake academic seals, and visual claims of scientific authority.

## 3. Color tokens

Use semantic tokens, not hard-coded colors in components.

### Light theme
- `--rk-bg`: `#F8FAFC`
- `--rk-surface`: `#FFFFFF`
- `--rk-surface-muted`: `#F1F5F9`
- `--rk-border`: `#E2E8F0`
- `--rk-text`: `#0F172A`
- `--rk-text-muted`: `#64748B`
- `--rk-primary`: `#2563EB`
- `--rk-primary-hover`: `#1D4ED8`
- `--rk-success`: `#15803D`
- `--rk-warning`: `#B45309`
- `--rk-danger`: `#B91C1C`
- `--rk-info`: `#0369A1`

### Dark theme
- `--rk-bg`: `#0B1220`
- `--rk-surface`: `#111827`
- `--rk-surface-muted`: `#1F2937`
- `--rk-border`: `#334155`
- `--rk-text`: `#F8FAFC`
- `--rk-text-muted`: `#94A3B8`
- `--rk-primary`: `#60A5FA`
- `--rk-primary-hover`: `#93C5FD`
- `--rk-success`: `#4ADE80`
- `--rk-warning`: `#FBBF24`
- `--rk-danger`: `#F87171`
- `--rk-info`: `#38BDF8`

Color must not be the only way to communicate a status. Pair status colors with text and/or icons.

## 4. Typography

- UI font: Inter or system sans-serif fallback.
- Reading content: system sans-serif initially; optional serif reading mode later.
- Code/DOI/identifiers: ui-monospace.
- Page title: 24–30 px, semibold.
- Section title: 16–20 px, semibold.
- Body: 14–16 px, regular.
- Metadata/labels: 12–13 px.
- Long-form reading line height: 1.6–1.75.
- UI line height: 1.4–1.5.

Do not use many font weights. Prefer regular, medium, and semibold.

## 5. Spacing, radius, and elevation

Use a 4 px base spacing scale:
- 1 = 4 px
- 2 = 8 px
- 3 = 12 px
- 4 = 16 px
- 5 = 20 px
- 6 = 24 px
- 8 = 32 px
- 10 = 40 px
- 12 = 48 px

Radius:
- Small controls: 6 px
- Inputs/cards: 8 px
- Dialogs/popovers: 12 px
- Large workspace panels: 14–16 px

Elevation:
- Prefer borders and subtle surface contrast over heavy shadows.
- Use shadows only for floating menus, dialogs, and popovers.
- Avoid stacking multiple visible card borders.

## 6. Layout

Desktop shell:
- Left sidebar: 240–264 px, collapsible.
- Main content: flexible, max reading width around 1100 px.
- Optional right context panel: 300–360 px.
- Top bar: 56–64 px.
- Main content padding: 24–32 px desktop, 16 px tablet, 12–16 px mobile.

Primary navigation:
- Workspace / Projects
- Literature
- Documents
- Literature Matrix
- Settings

Within a project:
- Overview
- Papers
- Documents
- Matrix
- Activity

Do not expose every future module in MVP navigation.

## 7. Core components

### Buttons
Variants:
- Primary: main action, one per major region where possible.
- Secondary: alternative action.
- Ghost: low-emphasis actions.
- Destructive: delete/remove only.

Rules:
- Include text labels for important actions.
- Loading state disables duplicate submission.
- Destructive action uses confirmation.
- Icon-only buttons require accessible labels and tooltips.

### Inputs
- Visible label, helper text, and validation message.
- Placeholder is an example, not a replacement for a label.
- Preserve user input on recoverable errors.

### Cards and panels
- Use for meaningful groups, not every field.
- Prefer flat surfaces with a subtle border.
- Avoid excessive nested cards.

### Tables
- Sticky header for long literature matrices.
- Truncate long abstracts with expand/read action.
- Keep DOI and source links accessible.
- Support horizontal overflow on smaller screens.
- Evidence status must include text, not color alone.

### Badges
Use for:
- Processing status.
- Evidence verification status.
- Source/provider labels.
Do not use badges as decoration.

### Dialogs and drawers
Use dialogs for confirmation and short focused tasks. Use drawers for contextual details such as evidence excerpts or paper metadata.

### Toasts
Use for brief confirmations and recoverable errors. Persistent job failures belong in the relevant page.

## 8. Research-specific UX patterns

### Evidence citation
Display:
- Claim text.
- Status: Verified / Partially verified / Unverified.
- Document title.
- Page number.
- Short exact excerpt.
- Action to open document at the referenced page.

Do not label a claim “scientifically proven” solely because a passage was found.

### Paper result
Show:
- Title.
- Authors.
- Year and venue if available.
- DOI.
- Source attribution.
- Abstract preview.
- Metadata completeness indicator.
- Save-to-project action.

Never render missing fields as guessed values.

### PDF reader
- Main reading area with page navigation.
- Evidence panel with source excerpts.
- Highlight only when extracted coordinates are available and accurate.
- Make extracted text selectable.
- Show parsing warnings for scanned or malformed PDFs.

### Literature matrix
- Fixed first column for paper title.
- Consistent field columns.
- Per-cell evidence affordance.
- “Not found in source” as an explicit value.
- User edits visually distinguishable from AI-extracted values.

### Agent activity
Show:
- Task name and status.
- Selected model/provider.
- Documents included in scope.
- Progress steps.
- Result and evidence.
- Retry action for recoverable failures.
Do not expose hidden chain-of-thought. Show concise execution summaries and evidence, not private reasoning.

## 9. Localization

- English is the default.
- Indonesian is the second supported locale.
- Use translation keys, not inline ternaries scattered across components.
- Dates and numbers use locale-aware formatting.
- Research content (paper titles, abstracts, quotations) remains in its original language.
- Do not automatically translate quotations or metadata without labeling the translation.

## 10. Accessibility

- Target WCAG 2.2 AA where practical.
- Keyboard access for navigation, dialogs, menus, tables, and evidence panels.
- Visible focus ring.
- Correct semantic headings and labels.
- Do not rely on color alone.
- Respect reduced-motion preferences.
- Provide adequate hit targets for touch use.
- Announce async job status changes accessibly.

## 11. Motion

- Use short, subtle transitions (120–180 ms) for hover, focus, and panel changes.
- Avoid decorative animation in research reading flows.
- Respect reduced motion.
- Use skeletons only when they improve perceived loading; otherwise use clear progress text.

## 12. Do / Don't

### Do
- Prioritize document content and evidence.
- Use whitespace to separate workflow stages.
- Make source provenance obvious.
- Keep tables readable.
- Reuse components and semantic tokens.
- Design empty states that explain the next useful action.

### Don't
- Use random gradients as backgrounds.
- Put every item in a card.
- use color-only verification indicators.
- Invent charts or research metrics from missing data.
- Add decorative AI sparkles to every button.
- Copy Linear/Notion logos, assets, or exact visual identity.
