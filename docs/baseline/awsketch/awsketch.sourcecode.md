---
baseline_schema: "3.0"
pack: "awsketch"
document: "sourcecode"
status: "active"
updated: "2026-11-30"
code_ref: "e86a749"
---

# awsketch - Source Code

Built: `sync_aws_icons.py`, the icon library, `assets/shell.html`, `render.py`, `SKILL.md`, `references/spec-format.md`, `references/layout-rules.md`, `README.md`. Local only: the install junction `.claude/skills/awsketch`.

## Topology

```text
AWSketch/
  README.md
  docs/baseline/awsketch/             this pack
  awsketch/
    SKILL.md
    references/spec-format.md
    references/layout-rules.md
    references/icon-catalog.md        generated
    references/records.md             records mode format and workflow
    assets/shell.html
    assets/icons/<kind>/<category>/<id>.svg   group icons: assets/icons/group/<id>.svg
    assets/icons/index.json                   id -> {name, kind, category, path, viewBox, size}
    scripts/sync_aws_icons.py
    scripts/render.py
    scripts/records.py                records mode: init, lint, check, routes, show, next-id, stamp
```

## Execution flow

```mermaid
graph LR
  A[architecture description] --> B[agent writes spec.json]
  B --> C[render.py validate]
  C -->|errors| B
  C --> D[render.py build SVG + D map + chips + panels]
  I[assets/icons] --> D
  S[assets/shell.html] --> D
  D --> E[diagram.html in working repo]
  E --> F[Playwright screenshot check]
  F -->|collisions| B
  E --> G[optional Artifact publish]
```

## Spec format

```json
{
  "title": "Example platform on AWS",
  "intro": "One paragraph of header text.",
  "subintro": "Optional muted sub description.",
  "facts": {"region": "ap-southeast-1", "azs": 2},
  "canvas": {"w": 1480, "h": 830},
  "flows": [{"id": "web", "label": "Web and softphone", "color": "#2563EB"}],
  "groups": [{"type": "region", "x": 358, "y": 48, "w": 1094, "h": 762, "label": "AWS Region", "sub": "one region"}],
  "pools": [{"id": "l-exp", "x": 642, "y": 138, "w": 312, "h": 114, "color": "#2563EB", "title": "Control plane", "note": "", "lines": ["Web app + API"], "detail": ["Control plane", "EKS pods", "text"]}],
  "nodes": [{"id": "alb", "icon": "alb", "x": 476, "y": 224, "w": 130, "size": 44, "label": "Application LB", "sub": ["HTTPS 443"], "detail": ["Ingress", "Application Load Balancer", "text"]}],
  "edges": [{"flow": "web", "points": [[565, 250], [600, 250], [600, 196], [640, 196]], "dashed": false, "start": false, "end": true, "from": "alb", "to": "l-exp"}],
  "labels": [{"flow": "web", "x": 575, "y": 244, "text": "HTTPS", "anchor": "start"}],
  "badges": [{"flow": "web", "x": 205, "y": 142}],
  "trunks": [{"points": [[316, 432], [384, 432]]}],
  "connectors": [{"points": [[541, 174], [541, 226]]}],
  "texts": [{"x": 1318, "y": 218, "class": "ns2", "anchor": "middle", "text": "free text"}],
  "panels": [{"title": "Architecture explained", "presentation": "tabs", "elements": [{"type": "paragraph", "text": "text"}, {"type": "list", "items": [{"lead": "Edge.", "text": "text", "icon": "amazon-cloudfront"}]}]}]
}
```

## Group styles

| Type | Fill / stroke | Icon |
|---|---|---|
| `aws-cloud` | none / `#232F3E` | group-aws-cloud |
| `region` | none / `#00A4A6` dash 6 4, label `#007D7F` | group-region |
| `vpc` | none / `#8C4FFF` | group-virtual-private-cloud-vpc |
| `public-subnet` | `#F2F6E8` / `#7AA116` | group-public-subnet |
| `private-subnet` | `#E6F6F7` / `#00A4A6` | group-private-subnet |
| `eks` | `#FFF7F0` / `#ED7100` dash 3 3 | amazon-elastic-kubernetes-service (no group icon exists) |
| `ecs` | `#FFF7F0` / `#ED7100` solid | amazon-elastic-container-service (no group icon exists); AK-D20 |
| `corp` | none / `#7D8998` | group-corporate-data-center |
| `services` | `#F7F8FA` / `#C7CDD6` | none |
| `highlight` | `#F7F2FF` / `#8C4FFF` 1.6, rx 8 | none |

Flow palette: `#2563EB`, `#E07A00`, `#7C3AED`, `#0E8F7E`, `#64748B`, `#DB2777`, then `#0891B2`, `#65A30D`, `#B45309`, `#BE123C`; no limit on the number of flows (AK-D29). Plain arrow and connector colour: `PLAIN_COLOR` `#7D8998`. Pool bar colours seen: `#2563EB`, `#059669`, `#7C3AED`, `#D97706`.

## Renderer rules

- Node height when omitted: `4 + size + 15 + 13*len(sub) + 8`.
- Icon at `(x + w/2 - size/2, y + 4)`; `.nl` at `icon_y + size + 15`; `.ns` sublines every 13px.
- Pool: title at `y + 22`, lines from `y + 44` every 18px, `note` as `.ns` at `x + 98` on the title row.
- Each flow generates a CSS variable, `.f-/.mk-/.c-/.b-` classes, one `<marker>` with `orient="auto-start-reverse"`, one chip and one `body[data-flow]` rule; `flow_letter()` letters flows A, B, ... AA by `flows` order and `step_labels()` labels each flow edge with its letter and its position in the flow (A1, A2), written as `data-step` on `path.flow` and shown in the badge, a 20-high pill from `badge_path()` that widens with its label; `layout_warnings()` warns when two badges overlap (AK-D68, AK-D72).
- Waypoints render as `M x y` then `H` or `V` per segment, after `route()` moves the ends: ports per node side, `PORT_GAP` 20 apart, centred on the icon (left, right, top) or box (bottom), corner moved along; `nudge_off_titles()` slides an end segment off a group title; ends then touch the icon side, icon top or box bottom, `END_GAP` 2 short (AK-D24).
- A dashed edge gets `stroke-dasharray` from `dash_fit()`: `7 5` scaled so the line starts on a dash and a dash sits on the arrowhead back, `HEAD_BACK` = 8 x 0.6 x 2.2 (AK-D25).
- Paths, label groups `g.fl` (an empty `rect.flbox` plus the `.flabel` text) and badges carry `data-e`, the edge index (AK-D27). `attach()` matches each label and badge to the nearest segment of its flow in the spec points and moves it across by the distance `route()` moved that segment, y for a horizontal segment and x for a vertical one (AK-D37).
- Every `path.flow` carries `data-from` / `data-to` from `edge_ends()`: explicit `from` / `to` first, else the nearest node within `END_REACH` (14) of each end by `rect_dist`, then a clickable pool; an end touching only a group boundary gets `data-from-group` / `data-to-group` with the group label (by `edge_dist`). The shell uses these for the neighbourhood highlight, the spotlight and the step captions (AK-D14).
- An edge with no `flow` is a plain arrow: `<path class="plain">` with inline grey stroke 1.6 and `marker-*` `m-plain`, routed by `route()` like any edge, carrying no `data-from` / `data-to`, so the shell's `path.flow` list, chips and walk never see it (AK-D30). Each connector goes through `snap_connector()`, which moves an end within `END_REACH` of a node onto the icon side, icon top or box bottom (AK-D31).
- Chips render as `<i>` colour dot, `.n` flow letter, `.t` label, with `aria-label="Flow A: label"`; the SVG root is `role="group"` because it holds focusable nodes.
- `assets/shell.html` is filled by plain string replacement of `{{title}}`, `{{intro}}`, `{{subintro}}`, `{{headlen}}`, `{{introlen}}`, `{{headsolo}}`, `{{facts}}` (from `build_facts()`: the services count from `service_count()`, which counts distinct services over node and service-bearing group icons with group and general icons left out, or `facts.services` when given (AK-D80), and the region and AZs only from the spec's optional `facts`, checked by `validate_facts()`), `{{flow_vars}}` (one `--<flow>:<colour>;` per flow), `{{flow_rules}}` (per flow: `path.f-`, `.mk-`, `.c-`, `.b-` and the `body[data-flow]` rule), `{{chips}}`, `{{svg}}` (the whole `<svg id="dia">` element), `{{panels}}` (from `build_panels()`: a hidden `p-` icon sprite and one group per presentation, `tabs`, `story` or `beside` (a list beside the sheet inside `.stage`, which is `display:contents` without one; items may carry a `step` that pairs with the walk); each tabs or story panel is laid out by its `layout`, `grid` (the first paragraph as a full-width lead shown first, the rest in two columns, wide types and lone elements spanning both, via `wide_blocks()`) or `rail` (titles in a left column), and beside and phone stack (AK-D92); element titles carry `title_icon`; a `lucide:<name>` icon comes from `load_lucide()`: the per-user cache (`lucide_cache_dir()`, `AWSKETCH_ICON_CACHE`), else `fetch_lucide()` from lucide-static 1.73.0 on jsdelivr unless `AWSKETCH_OFFLINE=1`, each file passed through `sanitise_lucide()` (size cap, no DOCTYPE or ENTITY, shape elements and geometry attributes only) before use and before caching, a missing icon a warning and the element shown without it, and the licence from `assets/lucide-license.txt` in a comment (AK-D85); after `validate_panels()`; a spec with `sections` is an error, AK-D66) and `{{detail_map}}`; each flow's player caption comes from its own `lead` and `caption` via `flow_caption()` (the `D` object literal); `{{intro}}` fills the caption slot, not the header; never `str.format`, because the shell script holds `${...}` and braces.
- Only icons referenced by groups or nodes are inlined into `<defs>`, each icon file (a standalone `<svg>`, located through its `path` in `index.json`) converted to a `<symbol>`.

## Page shell script

One block in `assets/shell.html`, state in `flow`, `walking`, `hops`, `h`. The script is written one statement per line (AK-D59); `<style>` and `<script>` each open with a section list, every script section has `// reads:` and `// writes:` lines, and every guard line carries its reason. Control icons are Lucide symbols in one hidden sprite after `<body>`, used as `<svg class="ic"><use href="#i-<name>"/></svg>`, with the Lucide ISC and Feather MIT notice in a comment above the sprite (AK-D42); only the symbols the shell uses are in it, so the diagram rule is `.sheet>svg`, not `.sheet svg`, which would also size the card close icon.

| Part | Behaviour |
|---|---|
| Chips | Set `body[data-flow]`, spotlight (`.on` arrows, `.lit` icons), caption, then `overview()` |
| Timeline | `overview()` is step 0; `paint()` draws step `h` of `hops` (pressed flow's arrows, or all); `#pv` / `#nx` / `#scrub` in the floating `#bar` drive `h`; no Play (AK-D38); Escape returns to step 0; `caption()` shows the pressed flow's section item, or `All flows` with no flow (the intro is `#intro` in the header, AK-D61); `showCount()` writes the step into the tip `#stip` (`stepName()`, for example `A2 of 5`, or `Overview` at step 0; the caption `#hop` reads `Arrow A2 of 5: from -> to`; shown over the thumb on hover, focus-visible and drag, no fixed counter element) and `--q` on `.scrubw`; `drawSegs()` fills `#segs` with one `.sg` segment per flow run, sized by its arrow count, with `--c` and `--fr`: the `.cur` one holding the thumb is 8px, full colour to the thumb and a 45 percent tint after, the others 4px; `.pd` step marks show for a pressed flow, and under All flows only in the current segment at 9px or more per step (AK-D81); under All flows a step is one arrow (AK-D88); the player width rule `fit()` counts lines of the caption at the 980px reference |
| Header | `header.hd` is plain page content that scrolls away with the page (AK-D82), set in open columns (AK-D78): the title and the facts line (`.hd-f`) at the left, `#intro` and the muted `#subintro` at the right; the columns split 1fr/1fr, or 2fr/3fr above 900px when `data-intro` is long, and `.hd-r` has no width cap (AK-D83); `data-len` steps the title down above 44 characters and `data-intro` the intro above 220; below 900px one column, and on a phone the intro clamps to 4 lines and the subintro to 2, each a tap-to-open button only when cut; the chip bar is the only element stuck at the top, and a fixed page-coloured `body::before` strip (8px, 6px on a phone, hidden in Fit) covers the gap above it so the drawing never shows there |
| Motion | `traffic()` adds `animateMotion` packets; `#motion` pauses them and the dash animation; always on, the OS reduced-motion setting is not read (AK-D23); `march` runs from offset 0 on `path.flow` only (AK-D26) |
| Neighbourhood | `nbOn()` on hover or focus lights the node's arrows and ends and the labels and badges with the same `data-e`; no tip (AK-D27) |
| Label boxes | `fitLabels()` sizes each `.flbox` from its text's `getBBox()` on load and after `document.fonts.ready`; the box shows for a linked, pressed or walked label |
| Card | `openPop()` positions `#pop` next to the icon (CSS pins it above the floating player on a phone); Tab stays inside; Escape closes |
| Night / tools | `localStorage` `awsk-night`; Night adds `.tile` rects once; `#fitbtn` (`scan`), `#motion` (`pause` / `play`), `#neon` (`moon-star`), `#neutral` and `#dl` sit in `.tools` inside `#chipbar`; `#neutral` toggles `body.neutral`, not stored |
| Download | `#dl` opens `#dlmenu` (SVG, PNG, WebP; WebP hidden where the canvas cannot encode it); `draw()` clones the svg into an offscreen `.sheet`, drops packets and the walk, hover and selection classes, inlines computed styles and adds the background (Night gradient included); `raster()` draws it at 2x onto a canvas; the export fonts section fetches the page's Google Fonts stylesheet and Latin files at the first export, keeps them in Cache Storage `awsk-fonts` (memory fallback) and embeds them as data URLs (AK-D48, AK-D57) |
| Footer | `footer.sf` is fixed in the shell, not a slot, as the last child of `main.wrap` after `{{panels}}`: the text wordmark (`aw` ink, `sketch` accent, no logo) over `.sf-gh`, a link to `https://github.com/the-khiem7/AWSketch` with an inline GitHub mark path (AK-D76); the room kept for the player is the bottom padding of `.wrap`, below the footer; on a phone with a beside panel `.stage.has-bs~.sf` adds 40px so the `Panels` launcher stays off the link; CSS only, no script |
| Fit and zoom | `#fitbtn` toggles `body.fit`, not stored (AK-D46); `body.fit` CSS hides the header, panels and footer, makes `.sheet` a fixed scroll area over the whole viewport (`inset:4px`) whose padding (56px left, 72px right, 8px top, player height + 28px below) holds the floating controls, floats the chips as a 32px column at the left and the tools and `#zoom` as a column at the right (Download menu and tips open to the left), and the player 76px from both sides (AK-D61), with `.chiprow{display:contents}` as the containing-block guard (AK-D39); `wholeScale()` fits the viewBox into the sheet content box (width only on a phone, AK-D55); `area()` is that box in viewport coordinates; `setZoom()` sets the svg size and `#zlevel`, steps 1.25 between 0.1 and 4 around the centre of the area; `#zoom` sits outside `#chipbar`; `follow()` and `openPop()` work inside the scrolled sheet; Escape leaves Fit last |
| Phone | `layout()` on the `(max-width:700px)` change makes the caption a tap-to-open button; `follow()` scrolls the current arrow into view between `#chipbar` and `#bar`; `--dh` holds the floating player's height; `#bar` is a grid with `#cap` on its own row above Back, `#scrub` and Next, with no counter column (AK-D54, AK-D61) |
| Flow list | On a phone `#flowbtn` replaces the chip strip and `.chips` (`#flowlist`) is the list under it, the same chip buttons and press handler (AK-D45); `syncFlowBtn()` copies the pressed chip's letter, name and `--c` into the button; `fitList()` ends the list above `#bar`; `setList()` opens and closes it on a pick, Escape, an outside tap or Tab out |

## Validator

| Check | Level |
|---|---|
| Unknown icon, duplicate id, unknown flow id (an edge may name none, a label or badge may not), invalid JSON | error |
| Edge segment not axis-aligned | error |
| Edge `from` / `to` that is not a node or pool id | error |
| Two node hit boxes overlap, or a node extends past the canvas | error |
| Label or subline wider than node `w` (7px per char at 13px, 6.2px at 11.5px) | warn |
| Edge endpoint more than 8px from any node, pool or group edge | warn |
| Clickable node without `detail` | warn |
| Non-ASCII dash in text | warn |
| Flows without an ordered section, or fewer first-section items than flows (AK-D17) | warn |
| Group title plus subtitle wider than the group: label offset + 7 per title char + 8 + 6.5 per subtitle char, against `w - 6` (AK-D21) | warn |
| `layout_warnings()`: arrows side by side under 8 apart, arrow through a group title, label over node icon or text, label on a group border or title, label on the line of any arrow and badge more than 2 off its own arrow after `attach()` (AK-D37), hub over 80 off the middle of 3 or more nodes, straight edge not centrable at both ends, end missing the icon (AK-D28) | warn |

## Records checker

`records.py` finds the record set from the one `.json` in a folder: `<slug>.sources.md` and `<slug>.decisions.md` beside it. Tables are read by `## <title>` heading; a cell splits on unescaped `|`. Fingerprint: first 12 hex of SHA-256 over a section from its heading to the next heading of the same or higher level, trailing spaces stripped and blank-line runs collapsed, or over every line a `code:` regex matches. Watermark: highest `<PREFIX>-<KIND><N>` per kind among a file's headings. Watched folders count `*.md` files whose last stem part is a baseline document name. Files are read as `utf-8-sig`, so a byte order mark does not hide frontmatter. `lint` runs before `check` and `stamp`; `stamp` runs `render.py --check` and writes its result into `## Verified` (AK-D18).
