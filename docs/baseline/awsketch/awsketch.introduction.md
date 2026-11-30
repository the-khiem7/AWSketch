---
baseline_schema: "3.0"
pack: "awsketch"
document: "introduction"
status: "active"
updated: "2026-11-28"
code_ref: "d06b20c"
---

# awsketch - Introduction

## Callout Group: AWSketch Enhancement

Temporary. This table is a routing aid to the shell rework elements and not a source; read the element it points at before acting on it.

Delete this section when the roadmap shows AK-P33, AK-P34, AK-P30, AK-P25, AK-P31 and AK-P32 all complete.

Opened 2026-11-30. The labels are scoped to this group, follow the owner's three-stage plan of the shell rework on branch `rework/shell`, and are not pack identifiers.

| Label | Covers | Where |
|---|---|---|
| `stage1` | Page frame and player | roadmap AK-P18 to AK-P23, AK-P26 |
| `stage2` | Content and identity | hallucination AK-D63; roadmap AK-P27, AK-P24, AK-P29, AK-P28 |
| `stage2.6` | Header scrolls with the page, column split, hint removed | roadmap AK-P33; hallucination AK-D82, AK-D83, AK-D84 |
| `stage2.7` | Header AZ icon and panels round 3, element icons | roadmap AK-P34; hallucination AK-D85, AK-D86 |
| `stage3.1` | Scrubber as flow segments | roadmap AK-P30; hallucination AK-D81, AK-D88 |
| `stage3.2` | Animation board round | roadmap AK-P25; hallucination AK-D69, AK-D87 |
| `stage3.3` | Animation build | roadmap AK-P25 |
| `stage3.4` | Examples and README refresh | roadmap AK-P31 |
| `stage3.5` | Independent branch review | roadmap AK-P32 |
| `stage3.6` | First-visit hint question | hallucination AK-D62 |

- roadmap is `awsketch.roadmap.md`, hallucination is `awsketch.hallucination.md`, both beside this file.

## Scope

Build `awsketch`, an Agent Skill that produces interactive single-page AWS deployment diagrams from any architecture description, without the agent hand-writing SVG each time.

In scope: the skill folder (`SKILL.md`, references, assets, scripts), an icon library, a spec-to-HTML renderer with a validator, local install, a smoke test, and records mode for diagrams that must stay true to other documents.

Out of scope: auto-layout, non-AWS cloud icon sets, committing anything without explicit approval.

## Current truth

| Item | State |
|---|---|
| Repository | `AWSketch`, branch `main` |
| Skill code | built: renderer, validator, page shell, icon library, importer, instructions, references |
| Install | repo-scoped directory junction, machine-local |
| Records mode | built: `references/records.md`, `scripts/records.py`; first record set is a 26-node platform diagram drawn from six baseline packs (AK-D16) |
| Shell rework | planned as AK-P18 to AK-P25 from the owner's design review of the Atlantic page; not started |

## Page anatomy

| Part | Detail |
|---|---|
| Fonts | IBM Plex Sans and IBM Plex Mono from a Google Fonts `<link>` |
| Page CSS | Tokens on `:root` (radius `--r-s` 8px, `--r-l` 14px); dark mode under `prefers-color-scheme` guarded by `:root:not([data-theme="light"])` and again under `[data-theme="dark"]`; `main.wrap` 16px gutter, full width from 701px; centred title; sticky `#chipbar` under the title; `#bar` floating at the bottom; `.sheet` white drawing sheet with `min-width:1100px` and horizontal scroll; `details` sections |
| Diagram | One `<svg viewBox="0 0 W H">`; `<defs>` holds one `<symbol>` per icon used and one arrow `<marker>` per flow |
| Icons | Official AWS Architecture Icons: 64-viewBox service tiles, 48-viewBox resource icons, 40-viewBox group icons |
| Groups | AWS group boxes with the official stroke and fill colours, a 26px group icon at the top-left corner, `.gl` label plus optional `.gs` sublabel |
| Nodes | `g.node[data-id]` with `tabindex="0" role="button"`: transparent hit rect `rx=6`, `<use>` icon centred at `y+4`, `.nl` label at `icon_y+size+15`, `.ns` sublines every 13px |
| Pools | Layer boxes: `.poolbox` rect, 5px coloured left bar, coloured `.nl` title at `y+22`, `.ns2` lines from `y+44` every 18px; a pool may contain nodes and may itself be a node |
| Flows | Orthogonal paths written as `M x y H .. V ..`, ends placed on the icon as centred ports (AK-D24), classes `flow f-<id>`, optional dashes from a `7 5` pattern fitted to the line (AK-D25), `marker-start` for two-way flows; `.flabel` labels with a white `paint-order` halo, boxed when highlighted (AK-D27); numbered `.badge` circles; `.trunk` thick grey connector; dotted grey `<line>` connectors with ends snapped onto the icon edge (AK-D31); grey `.plain` arrows for an edge with no flow (AK-D30); any number of flows (AK-D29) |
| Interaction | As decided in AK-D13 (approved shell layout) and AK-D38 (floating player, two chip views): chips select a flow; a timeline with step 0 as overview walks arrows with Back and Next; hover or focus lights an icon's own arrows; a click or Enter/Space on a node opens a card from a `D` map of `[title, AWS service, text]`; Fit, Pause, Night, Neutral and Download at the end of the slim chip bar; Neutral greys the drawing's flow arrows, badges and labels and is off on every load (AK-D58); Download saves the drawing as shown as SVG, PNG or WebP with Plex embedded (AK-D47, AK-D53, AK-D57); Fit (AK-D46) hides the title, hint and panels, puts the chips in a left rail and scales the whole diagram into view, with zoom out, a zoom level and zoom in; on width up to 700px the player floats at the bottom with the caption on its own row (AK-D54), the chips become a flow button with a list under it (AK-D45), and Fit scales the diagram to the screen width (AK-D55) |
| Page sections | `header` (centred h1), `#chipbar` (chips shown as number and name, then `.tools`: view switch, Pause, Night, each a Lucide icon), `#bar` (Back / caption / Next, scrubber), sheet with the card popover, hint line, `<details>` sections |
| Artifact contract | Met: colour tokens, dark mode, explicit body background, 16px phone gutter, no page-level horizontal scroll |

## Target

- `awsketch/` skill installable from this repo, triggered by requests for an AWS architecture or deployment diagram page.
- The agent writes a JSON spec; `uv run awsketch/scripts/render.py` validates it and emits one HTML page with the geometry, colours, icons, chips, panel and sections described above.

## Constraints

- Python runs through `uv` only, stdlib only in the renderer.
- ASCII hyphen only in every file the skill emits or ships.
- No paragraph hard-wrapping in any shipped Markdown.
- Diagrams written while using the skill live in the user's own repository, never in this one.
- No commit or push without explicit approval. The repo is public (AK-D7).
- Standard Windows user, no elevation: install is a repo-scoped directory junction (AK-D8).

Decisions and their reasoning: [awsketch.hallucination.md](awsketch.hallucination.md). Phases: [awsketch.roadmap.md](awsketch.roadmap.md). Code shape: [awsketch.sourcecode.md](awsketch.sourcecode.md).
