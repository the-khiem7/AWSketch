---
baseline_schema: "3.0"
pack: "awsketch"
document: "hallucination"
status: "active"
updated: "2026-12-01"
code_ref: "c5652d4"
---

# awsketch - Decisions and Open Questions

## Entry index

| ID | About | Status | Related |
|---|---|---|---|
| AK-D1 | Where the skill source lives | decided | - |
| AK-D2 | How the diagram is produced | decided | AK-D3 |
| AK-D3 | Layout by explicit coordinates | decided | AK-D2 |
| AK-D5 | Font delivery | decided; export fonts added by AK-D48 | AK-D48 |
| AK-D6 | Drawing sheet colour in dark mode | decided | AK-D13 |
| AK-D7 | Public repo with redistributed AWS icons | decided | AK-Q1 |
| AK-D8 | Repo-scoped junction install | decided | AK-Q2, AK-D1 |
| AK-D10 | Icon files nested by kind and category | decided | - |
| AK-D12 | Vertical flows start and end at the hit box edge, not the icon | lesson; top end superseded by AK-D24 | AK-D24 |
| AK-D13 | Approved page shell layout | decided; hover tip removed by AK-D27; bar, Play and phone drawer replaced by AK-D38; Note removed by AK-D40 | AK-D6, AK-D14, AK-D15, AK-D27, AK-D38, AK-D40 |
| AK-D14 | Arrow ends come from the spec, not page geometry | decided | AK-D13, AK-D15 |
| AK-D15 | Optional `from` / `to` on spec edges | decided | AK-Q3, AK-D14 |
| AK-D16 | Records mode: sources and decisions files beside the spec, instead of a baseline pack | decided | AK-D17, AK-D18 |
| AK-D17 | Render warning for missing flow captions | decided | AK-D15 |
| AK-D18 | Records lint checks spec and routes against each other and gates stamp | decided | AK-D16 |
| AK-D19 | Byte order mark hid a source file's frontmatter from records | lesson | AK-D16 |
| AK-D20 | `ecs` group type | decided | AK-Q4, AK-D13 |
| AK-D21 | Warning for a group title and subtitle wider than the group | decided | AK-Q5, AK-D17 |
| AK-D22 | `render.py` source is ASCII-only | decided | AK-Q6 |
| AK-D23 | Page motion always runs, the OS reduced-motion setting is ignored | decided; Pause moved and walk step timer removed by AK-D38; extended to UI animations by AK-D50 | AK-D13, AK-D38, AK-D50 |
| AK-D24 | Renderer places arrow ends on nodes as centred, spread ports | decided | AK-D3, AK-D12, AK-D28 |
| AK-D25 | Dashed pattern stretched to fit the line | lesson | AK-D24 |
| AK-D26 | March animation starts from offset 0 | lesson | AK-D25 |
| AK-D27 | Hover keeps linked labels in a still box; no in/out tip | decided; `owner()` replaced by `attach()` in AK-D37 | AK-D13, AK-D37 |
| AK-D28 | Layout warnings for crowded, stacked or covered drawing | decided | AK-D21, AK-D24 |
| AK-D29 | No limit on the number of flows | decided | AK-D13, AK-D30 |
| AK-D30 | An edge may belong to no flow | decided | AK-D13, AK-D14, AK-D29 |
| AK-D31 | Connector ends are pulled onto the icon edge | decided | AK-D24 |
| AK-D32 | Each diagram lives in its own folder | decided | AK-D16 |
| AK-D33 | A target-architecture page draws planned flows as normal solid flows | decided | AK-D16 |
| AK-D34 | A component with no AWS icon takes a stand-in icon and a recorded reason | decided | AK-D16 |
| AK-D35 | A link-only source edit is reconciled by comparison, then stamped | decided | AK-D16, AK-D18 |
| AK-D36 | The chip row scrolls sideways past about five flows | lesson; threshold changed by AK-D38 | AK-D29, AK-D38 |
| AK-D37 | Labels and badges stayed put while routing moved their arrow | lesson | AK-D3, AK-D24, AK-D27, AK-D28 |
| AK-D38 | Floating player, slim chip bar and vertical rail view | decided; Note removed by AK-D40; rail switch and rail view replaced by AK-D46; Fit placement, tools and player content amended by AK-D61 | AK-D13, AK-D23, AK-D36, AK-D39, AK-D40, AK-D46, AK-D61 |
| AK-D39 | A blurred bar became the containing block of the fixed rail | lesson | AK-D38, AK-D51 |
| AK-D40 | Notes removed from the page | decided | AK-D13, AK-D38 |
| AK-D41 | Chip number and name without a separator | decided | AK-D38 |
| AK-D42 | Lucide SVG icons for every page control | decided | AK-D38 |
| AK-D43 | Player widens to the screen for a caption of 5 or more lines | decided; applies to step captions only, the intro left the player (AK-D61) | AK-D38, AK-D61 |
| AK-D44 | Scrubber shows a step counter, per-arrow ticks and takes arrow keys | decided; counter and ticks replaced by tip and dots (AK-D61); hint line deferred (AK-D62) | AK-D13, AK-D38, AK-D61, AK-D62 |
| AK-D45 | Phone flow chips become one button with a list opening below it | decided | AK-D38, AK-D54 |
| AK-D46 | Fit mode with zoom; the rail exists only in Fit | decided; rail and top tool row replaced by two floating columns (AK-D61) | AK-D38, AK-D55, AK-D61 |
| AK-D47 | Download of the drawn picture and a neutral-arrows switch | decided; highlight settled by AK-D53, Neutral scope by AK-D58 | AK-D6, AK-D53, AK-D58 |
| AK-D48 | Export fonts fetched in the browser at the first export and cached | decided; cache location in AK-D57 | AK-D5, AK-D47, AK-D57 |
| AK-D49 | Panels as tabs on desktop and accordion on phone, designed on a board first | decided; panel-kinds rejection reversed by AK-D60; tabs-only shape amended to three presentations by AK-D65 | AK-D17, AK-D60, AK-D65 |
| AK-D50 | New UI animations also ignore reduced-motion | decided | AK-D23, AK-D56 |
| AK-D51 | Shell regression tests in Playwright, outside the skill folder | decided | AK-D39 |
| AK-D53 | A download keeps a pressed flow's highlight | decided | AK-Q8, AK-D47 |
| AK-D54 | Phone player layout | decided; counter column removed by AK-D61 | AK-Q9, AK-D45, AK-D61 |
| AK-D55 | Fit mode on a phone | decided | AK-Q10, AK-D46 |
| AK-D56 | Light UI animations | decided; scope extended by AK-D69 | AK-Q11, AK-D50, AK-D69 |
| AK-D57 | Export font cache in Cache Storage | decided | AK-Q12, AK-D48 |
| AK-D58 | Neutral switch greys the drawing only, not remembered | decided | AK-Q13, AK-D47 |
| AK-D59 | Shell script written one statement per line | decided | AK-Q14, AK-D51 |
| AK-D60 | Panels board: 5 variants, panel shape and four panel kinds | decided; all 5 variants and the fixed panel kinds rejected by AK-D64 | AK-D49, AK-D64 |
| AK-D61 | Edge-free Fit layout, mouse-sized controls, step tip, dot milestones, intro under the title | decided; amends AK-D38, AK-D43, AK-D44, AK-D46 and AK-D54 where it differs; header return on a scroll up and the phone 2-line intro cut reversed by AK-D63; sticky header reversed by AK-D82 | AK-D38, AK-D39, AK-D43, AK-D44, AK-D46, AK-D54, AK-D55, AK-D63, AK-D82 |
| AK-D62 | First-visit hint deferred until the remaining phases are done | decided; amends the hint line of AK-D44 | AK-D44 |
| AK-D63 | Sticky header returns only at the top of the page | reversed by AK-D82; had reversed the scroll-up return and the phone 2-line intro cut of AK-D61 | AK-D61, AK-D39, AK-D82 |
| AK-D64 | Panels composed freely from an element template | decided; rejects the round-1 panel variants and fixed kinds of AK-D60 | AK-D60, AK-D65 |
| AK-D65 | Three panel presentations and phone-first design | decided; amends AK-D49 | AK-D49, AK-D64 |
| AK-D66 | No backward compatibility with `sections` | decided | AK-D64 |
| AK-D67 | Default first panel: architecture explanation from source documents | decided | AK-D64 |
| AK-D68 | Step numbers per arrow | decided; flow labels settled by AK-D72 | AK-D72, AK-D65 |
| AK-D69 | More animation, starting with the Fit transition | decided; extends AK-D56 | AK-D50, AK-D56 |
| AK-D70 | Design decks for the diagram title and description and for a footer | decided | AK-D64 |
| AK-D71 | Claude Sonnet 5.5 medium workers; plan briefed before dispatch | decided; Orca workers replaced by own subagents (AK-D89) | AK-D89 |
| AK-D72 | Flows take letters and arrows take letter-number steps | decided | AK-Q15, AK-D68 |
| AK-D73 | Animation variants as pages to open; boards use the e-commerce sample; panels round 2 has 3 variants | decided; animation count in AK-D87 | AK-D69, AK-D70, AK-D87 |
| AK-D74 | Panels round 2 pick: light cards with AWS icons | decided | AK-D64, AK-D65, AK-D77 |
| AK-D75 | Title pick: title left, main and sub description right | decided; presentation refined in AK-D78 | AK-D70, AK-D77, AK-D78 |
| AK-D76 | Footer pick: centred typographic signature linking the owner's repository | decided | AK-D70, AK-D77 |
| AK-D77 | Visual tells that read as AI-made are not used | decided | AK-D74, AK-D75, AK-D76 |
| AK-D78 | Title round 2 pick: open columns, optional facts field | decided | AK-D75, AK-D77, AK-Q16 |
| AK-D79 | Player caption carries no flow colour bar | decided | AK-D61, AK-D77, AK-Q17 |
| AK-D80 | Services count derived, with an optional facts.services override | decided | AK-D78 |
| AK-D81 | Scrubber pick: one coloured segment per flow | decided; All flows stepping settled by AK-D88 | AK-D61, AK-D79, AK-Q17, AK-D88 |
| AK-D82 | Header scrolls with the page; only the chip bar stays on screen | decided; reverses AK-D63 | AK-D61, AK-D63 |
| AK-D83 | Header column split and full-width description | decided | AK-D78, AK-D82 |
| AK-D84 | Hint line and spec `hint` field removed | decided | AK-D44, AK-D66 |
| AK-D85 | Panel element icons fetched from Lucide at render time with an offline fallback | decided | AK-D42, AK-D64, AK-D86 |
| AK-D86 | Board rounds for the header AZ icon and panels round 3 | decided; picks in AK-D91 and AK-D92 | AK-D65, AK-D74, AK-D77, AK-D85 |
| AK-D87 | Animation board variant count | decided | AK-D69, AK-D73 |
| AK-D88 | All flows stepping by arrow | decided | AK-D81 |
| AK-D89 | Work delegated to own subagents, not Orca workers | decided; amends AK-D71 | AK-D71 |
| AK-D90 | Header descriptions keep two text levels at any length | decided | AK-D78, AK-D83 |
| AK-D91 | AZ fact uses the AWS VPC group icon | decided | AK-D80, AK-D86 |
| AK-D92 | Panels follow rules; the agent picks a balanced grid or a title rail per panel | decided | AK-D74, AK-D77, AK-D85, AK-D86 |
| AK-D93 | A panel lead only when its paragraph is written first | decided; built | AK-D92, AK-Q18 |
| AK-D94 | The beside list followed scrolls the viewer did not make and pressed another flow | lesson | AK-D65, AK-D88 |
| AK-D95 | The phone header is bounded by its description cut, not by 30 percent of the screen | decided; built | AK-D78, AK-D90 |

## Closed decisions

### AK-D1: Skill source lives in the standalone AWSketch repo

- Decision: `AWSketch` is the skill's own source repo; the skill folder is `awsketch/` at the repo root, same shape as `the-khiem7/aws-adr`.
- Why: installable with `npx skills add`, versioned on its own, and skill improvements are recorded here rather than in a project repo.
- Breaks if ignored: improvements land in whichever repo is open and drift apart.
- Rejected: `kait/skills/diagrams/` - kait's validator section and catalog rules add overhead and AWSketch would stay empty.

### AK-D2: JSON spec plus a stdlib Python renderer and validator

- Decision: the agent writes a JSON spec (groups, pools, nodes with x/y, flows as orthogonal waypoints, detail triples, sections); `uv run awsketch/scripts/render.py` validates it and emits the HTML, inlining only the icons the spec uses.
- Why: the page look depends on exact CSS, AWS group colours, marker definitions and about 90KB of icon SVG; a renderer makes that deterministic and keeps edits cheap.
- Breaks if ignored: hand-written SVG drifts on every diagram and costs tens of thousands of tokens per render.
- Rejected: frozen HTML shell plus layout rules with the agent hand-writing the SVG body - higher output variance and the agent must paste icon `<symbol>`s.

### AK-D3: Layout is explicit coordinates written by the agent

- Decision: the spec carries absolute x/y for every group, pool, node, edge waypoint, label and badge; the renderer derives only node height and icon/text placement.
- Why: the target look is a hand-laid column grid with flows routed through column gutters.
- Breaks if ignored: an auto-layout engine produces a different visual grammar.
- Rejected: Graphviz or ELK auto-layout - different look and an extra non-stdlib dependency.

### AK-D5: IBM Plex fonts load from Google Fonts

- Decision: load fonts through a Google Fonts `<link>` for IBM Plex Sans 400/500/600/700 and IBM Plex Mono 500, not embedded `@font-face` blocks.
- Why: output stays about 100-150KB instead of about 1.1MB, and the Artifact CSP allows Google Fonts stylesheets.
- Breaks if ignored: every diagram ships 1MB of font data.
- Rejected: embedding base64 - 1MB per file. Link by default with an embed flag - two font paths to maintain.

### AK-D6: The drawing sheet stays white in dark mode

- Decision: the `.sheet` and the SVG background stay `#FFFFFF` in both themes; only the page chrome follows the theme.
- Why: AWS icon tiles and group colours are designed for a white background.
- Breaks if ignored: dark-filled sheets make group strokes and resource icons illegible.
- Rejected: theming the SVG - AWS icon colours are fixed.
- Exception: the opt-in Night switch (AK-D13) darkens the sheet and puts every icon on a white tile, so icon colours still sit on white; system dark mode alone never darkens the sheet.

### AK-D7: The repo is public and ships the AWS icon SVGs

Closes AK-Q1.

- Decision: the repo is public and redistributes the extracted AWS Architecture Icons SVGs (and any added by `sync_aws_icons.py`).
- Why: the owner explicitly approved redistributing the icons in a public repo on 2026-10-26. AWS permits the icons for building architecture diagrams; whether the terms cover redistributing the raw SVGs was never verified, and the owner accepted that.
- Breaks if ignored: n/a for builds; if AWS terms forbid redistribution, the public repo carries the violation and the icons must be removed from it.
- Rejected: keeping the repo private until the terms are read - the owner declined the delay.
- Still unverified: the AWS icon terms text; the owner stated on 2026-10-26 that redistribution is allowed and the icons stay in the repo. `README.md` states that and links the AWS terms.

### AK-D8: Install by a junction inside the repo-scoped .claude

Closes AK-Q2.

- Decision: install with a directory junction `AWSketch/.claude/skills/awsketch` pointing at `AWSketch/awsketch`. It is repo-scoped, not user-scoped (`%USERPROFILE%/.claude/skills`).
- Why: no admin rights needed, edits show live, and the skill loads only when working inside this repo.
- Breaks if ignored: a user-scope install makes the skill load in every project and changes global state the owner did not choose.
- Rejected: user-scope junction - the owner chose repo scope. GitHub remote plus `npx skills add` - needs a push, and the skill is only needed here for now.
- Consequence: the junction is machine-local and the `skills` CLI creates mirror directories at install time, so it is never meant to be committed.

### AK-D10: Icon files are nested as `<kind>/<category>/<id>.svg`; the renderer finds them through `index.json`

- Decision: `awsketch/assets/icons/` holds `service/<category>/`, `resource/<category>/` and a flat `group/`; the category is the package's own folder name (slugged), and each `index.json` entry carries `category` and `path`.
- Decision: icon ids stay flat and unique (`res-` and `group-` prefixes already separate the kinds); the renderer resolves an id to a file only through `path`, never by building a path from the id.
- Why: 781 files in one folder are hard to browse, and the package already supplies the category folders.
- Breaks if ignored: code that builds `assets/icons/<id>.svg` finds nothing; the sync script's existence check must use `path`, or every run re-imports and rewrites all icons.
- Rejected: nesting by kind only - `service/` would still hold 302 files. Keeping the flat layout - the browsing cost stays and the category information in the package is thrown away.

### AK-D12: A flow leaving or entering a node from below uses the hit box edge, not the icon

- Decision: `references/layout-rules.md` tells the agent to enter or leave a node sideways at icon mid-height, and to start or end a vertical flow at the hit box bottom edge (`y + h`), never at the icon.
- Why: the node label and sublines sit between the icon and the box bottom, so a line from the icon's bottom crosses them.
- Lesson: in the three-tier smoke test the agent ended a flow at the S3 icon bottom and started one at the ECS icon bottom, which looked right in the spec because the coordinates were the icon edge, and the screenshot showed the line through both labels; the validator cannot see it because the line does not touch another node's hit box.
- Breaks if ignored: flows cross labels in every diagram that routes below a row, and only a screenshot catches it.
- Rejected: a validator check for a segment crossing a node's own label area - more code for a case a written rule plus the screenshot step already covers.

### AK-D13: Approved page shell layout

- Decision: the shell keeps the original horizontal flow chips in a sticky bar and adds, on desktop: rounded-rectangle shape on every container (chips and buttons 8px, bar, sheet and card 14px, no mono UI font); a timeline that is always on, where step 0 is the overview with every arrow shown, Play or Next starts at arrow 1, Back from arrow 1, Escape or any chip click (including the pressed one) returns to step 0; Back icon left of the flow caption, Play and Next icons right of it, scrubber on the bar's bottom edge in the flow colour; the hop text is screen-reader only; the diagram intro moves into the caption slot under All flows; a pressed flow lights its icons, marches its dashes and sends packets; hovering or focusing an icon lights its own arrows and ends with an "N in, N out" tip; one Pause switch stops dashes and packets; the service card is a popover next to the icon with Tab kept inside and Escape closing it; Note (inline form, kept in this browser), Night (dark blueprint sheet, icons on white tiles) and the vertical-rail switch are icon-only buttons on the left edge; tooltips on every control except flow chips, hidden by Escape and on touch screens.
- Decision (phone, max 700px): centred title; a bottom drawer holds Back / caption (2 lines, tap to open) / Play / Next / Pause, then the scrubber, then flows as numbered rounded squares scrolling sideways with Night pinned at the right; the service card floats above the drawer; Note and the rail switch are hidden; each step scrolls the current arrow into view.
- Why: overview first means nothing animates on load and no mode switch is needed; the drawer puts every phone control in thumb reach while the top of the screen stays diagram. Approved by the owner on 2026-11-02.
- Breaks if ignored: a step-through mode switch returns as an extra button; Pause missing fails WCAG 2.2.2 for the moving dashes and packets; a full-width bottom sheet on phone covers the drawer.
- Rejected: docked inspector or bottom drawer for the service card on desktop - the popover next to the icon keeps the eye on the diagram; vertical rail as the default selector - names hidden until hover; a separate Step through mode with a Done button - replaced by step 0; zoom, 3D and autoplay views - out of scope for this phase; tooltips on flow chips - removed by the owner.
- Constraint: the white tiles behind icons in Night must have no fill outside Night, or icons turn black after Night is switched off.

### AK-D14: Arrow ends come from the spec through the renderer's distance helpers

- Decision: `render.py` writes `data-from` / `data-to` on every `path.flow`, found by matching each edge's first and last point to the nearest node within 14px (`rect_dist`), then a clickable pool, else the nearest group boundary name (`edge_dist`) for the caption.
- Why: the shell's neighbourhood, spotlight and step features need edge endpoints, and the spec has none.
- Breaks if ignored: an arrow ending on a layer box is counted as the box instead of the task inside, so lit neighbours and hop captions are wrong.
- Rejected: inferring endpoints in the page from rendered path geometry - wrong on layer boxes and repeated on every page load.

### AK-D15: Spec edges take optional `from` / `to`; arrow order in `edges` is the walk order

Closes AK-Q3.

- Decision: an edge may name `from` and `to` (node or pool ids, validated); each missing end falls back to the nearest node, then pool (AK-D14). The timeline walks arrows in `edges` order, so the agent lists each flow's arrows in the order traffic moves; no `order` field.
- Why: geometry names the node an arrow touches, which is not always the logical source (an arrow that joins another line, or stops at a box edge).
- Breaks if ignored: step captions name the wrong source, and the agent has no way to correct them short of moving the drawing.
- Rejected: geometry only - wrong captions with no fix; a required `from` / `to` - breaks every existing spec; an `order` field - the list order already expresses it.

### AK-D16: A diagram that must stay true to other documents keeps two record files beside its spec, not a baseline pack

- Decision: records mode keeps `<slug>.json`, `<slug>.html`, `<slug>.sources.md` and `<slug>.decisions.md` in `docs/diagrams/<slug>/`; sources carries repositories, a source map, routes from diagram elements to source sections with a fingerprint each, source files with `updated` and the highest entry identifier, watched folders with a file count, and a Verified table; decisions carries one Next line, decisions and open questions under one prefix; status is what `records.py check` computes. Format and workflow in `references/records.md`.
- Why: the first such diagram (a platform diagram of 26 nodes drawn from six packs in two repositories) was kept as a baseline pack with a router document; its phases and introduction repeated what the spec and `check` already say, every write required the pack contract, and `packtool.sh` never checked the router, which was the part that mattered. Section fingerprints rather than file hashes or `code_ref`: a whole-file hash flags every unrelated edit, and a pack's `code_ref` lagged a commit that changed the very value the diagram drew.
- Breaks if ignored: a later visit trusts a diagram whose source changed, or re-reads every source pack to find out.
- Rejected: a baseline pack with a router document (overhead above, router unchecked); routes inside the spec (each stamp churns the spec, and route fields must never reach a published page); a new baselinedocs-family skill (keeps the pack contract the mode exists to avoid); records for every diagram (most are drawn once, so the mode is opt-in).

### AK-D17: `render.py` warns when flows have no caption item

- Decision: warn when a spec has flows but no `ordered` section, or when the first ordered section has fewer items than flows; `spec-format.md` states the rule.
- Why: the shell captions a pressed chip with the item at the same index of the page's ordered lists, a rule that lived only in `assets/shell.html`; the first records-mode spec rendered with 0 warnings and empty captions.
- Breaks if ignored: a spec that follows the documentation ships chips with no caption, silently.
- Rejected: an error (blocks specs that want no captions); a `caption` field on each flow (changes the spec format and the shell for a rule a warning covers).

### AK-D18: `records.py lint` checks the spec and the routes against each other and gates `stamp`

- Decision: lint fails on a node or clickable pool with no route, a route naming an id or `section:` title absent from the spec, an unresolved source or anchor, a routed source missing from Source files, a duplicate or misfiled identifier, a `## Next` that is not one line, an en or em dash; `check` runs lint first and `stamp` refuses while it fails; `stamp` also writes the `render.py --check` result into `## Verified`.
- Why: renaming a node in the spec left its routes orphaned and nothing reported it; a stamp over an unresolved route would record a fingerprint of nothing.
- Breaks if ignored: drift on a renamed element is never reported, and a stamp hides broken routes.
- Rejected: lint as a separate optional step (it is skipped exactly when it matters, before a stamp).

### AK-D19: A byte order mark hid a source file's frontmatter from records, so records reads `utf-8-sig`

- Lesson: after a source file was rewritten with Windows PowerShell 5.1 `Set-Content -Encoding utf8`, which prepends a UTF-8 byte order mark, `records.py check` reported its `updated` as `-` and would have stamped `-`; the first line read as `﻿---`, not `---`.
- Why it looked fine: the file rendered and diffed normally, and the edit itself was a one-line date change.
- Fix: `records.py` reads every source as `utf-8-sig`, which drops a leading mark and reads plain UTF-8 unchanged; the mark was also stripped from the file.
- Breaks if ignored: every frontmatter-based signal (Updated, the stamped date) silently goes blank for that file, and a real `updated` change is never reported.

### AK-D20: The renderer has an `ecs` group type

Closes AK-Q4.

- Decision: group type `ecs` draws an orange tint (`#FFF7F0`) with a solid orange outline (`#ED7100`) and the `amazon-elastic-container-service` icon; `eks` keeps the dashed outline.
- Why: the first ECS-based diagram drew its cluster with the `eks` type and an icon override, so the frame kept the EKS dashed outline and read as another service; owner approved on 2026-11-03.
- Breaks if ignored: an ECS cluster frame reads as EKS.
- Rejected: keep `eks` plus `icon` and document the override (the dashed EKS styling stays).

### AK-D21: The validator warns when a group title and subtitle are wider than the group

Closes AK-Q5.

- Decision: warn when the label offset + 7 units per title character + 8 + 6.5 units per subtitle character exceeds `w - 6`.
- Why: three group titles overflowed on the first records-mode diagram (a subnet title with its CIDR range in a 150-unit subnet, an account frame subtitle) and rendered with 0 warnings; only the screenshot caught them. On that diagram the warning also flagged the cluster frame, whose subtitle the earlier screenshot showed touching the right edge.
- Breaks if ignored: clipped group titles ship whenever the screenshot step is skipped or skimmed.
- Rejected: leave it to the screenshot step (missed three times on one diagram).

### AK-D22: `render.py` writes the dash check with escapes, so the source is ASCII-only

Closes AK-Q6.

- Decision: `BAD_DASH` in `render.py` and `records.py` uses the escapes for U+2013 and U+2014 instead of the literal characters.
- Why: every shipped file uses the ASCII hyphen only (introduction constraints); the detector held the two characters literally.
- Breaks if ignored: a dash scan of the shipped files flags the renderer itself, and the constraint has an unmarked exception.
- Rejected: exempt the detector from the rule (an exception nobody can see in the file).

### AK-D23: Page motion always runs; `prefers-reduced-motion` is not read

- Decision: `assets/shell.html` has no `prefers-reduced-motion` media block and no `RM` flag; dashes, packets, smooth scrolling and the 1100 ms walk step always run, and the `#motion` Pause switch is always visible; no spec field or flag turns this off (owner, 2026-11-04).
- Why: with Windows 11 "Animation effects" off, Chrome reports `reduce`, so the page showed no moving dashes or packets and hid the Pause switch; Playwright's Chrome ignores the OS setting and showed them, so the same page looked different. The owner wants the diagram to move on every machine.
- Breaks if ignored: a viewer with the OS setting off sees a static diagram with no Pause switch and cannot tell why it differs from the author's screenshot.
- Cost: a viewer who turns animation off for comfort or health still gets moving dashes and packets; the Pause switch (WCAG 2.2.2) is the only control and does not remember its state between loads.
- Rejected: a spec field `motion: always` or a render flag (owner: always on, no switch); keep the media query and tell users to emulate `no-preference` in DevTools (temporary, per DevTools session); patch generated HTML by hand (lost on re-render).

### AK-D24: The renderer places every arrow end on its node as centred, spread ports

- Decision: `route()` in `render.py` groups edge ends by node and side (side from the end segment's direction), merges ends at one coordinate into one port, spreads ports `PORT_GAP` 20 apart centred on the icon (left, right, top) or box (bottom) in spec order, moves the neighbouring corner along, slides an end segment that crosses a group title sideways while it still lands on the icon (`nudge_off_titles()`), then pulls each end onto the icon side, the icon top or the box bottom, `END_GAP` 2 short. A two-point straight edge moves as a whole; a conflict at its other end is a warning. Owner approved on 2026-11-05.
- Why: the hit box is wider than the icon, so an arrow at the box side left a gap once the hover outline was gone; hand-placed ends on the 35-node Atlantic diagram were 10 apart, off-centre on the NAT node, and crossed the ECS cluster title.
- Breaks if ignored: every spec must hand-compute icon edges and port spacing, and the drawing shows gaps and lopsided arrow groups.
- Rejected: validator warnings only, with the agent placing ends (owner wanted the centring automatic); jogging a straight edge whose two ends disagree (adds a step in a long line; the warning asks for the node to move instead); moving the nodes of a group to clear a title (unbalances the group, owner chose the sideways nudge).
- Supersedes the top-end half of AK-D12: a downward end now stops at the icon top; an upward end still uses the box bottom.

### AK-D25: A dashed line's pattern is stretched to fit a whole number of periods

- Lesson: a fixed `7 5` pattern ended in a gap on most lengths, so the arrowhead floated. The first fix set `stroke-dashoffset` so the line ended on a dash, but the last 10.5 units of the line sit under the arrowhead (marker `refX` 8 of 10 at width 6, stroke 2.2), so the visible gap moved to just behind the head; the second fix aimed a dash at the head's back but left the start in a gap, which read as the line starting at the box edge.
- Fix: `dash_fit()` scales dash and gap by at most half a period so the line starts on a dash and a dash is centred on the back of the arrowhead (`HEAD_BACK`); no offset.
- Breaks if ignored: dashed arrows look detached at one end.

### AK-D26: The march keyframes start from offset 0

- Lesson: once dashed lines carried a static `stroke-dashoffset`, the `march` animation (`to -16`) started from that value, travelled a distance that was not one period, and jumped at every loop, which read as lag.
- Fix: `@keyframes march{from{stroke-dashoffset:0}to{stroke-dashoffset:-16}}`, and the animation applies to `path.flow` only.
- Breaks if ignored: any per-path offset makes the moving dashes stutter.

### AK-D27: Hovering a node keeps its arrows' labels and badges, in a still box; the in/out tip is gone

- Decision: `render.py` gives each `path.flow`, label group `g.fl` and badge a `data-e` index; a label or badge belongs to the nearest arrow of its flow (`owner()`). `nbOn()` adds `.link` to them, and a linked, pressed or walked label shows a white box with a flow-coloured outline (`.flbox`, sized from the text's `getBBox()` after fonts load) instead of the dash animation. The "N in, N out" tip of AK-D13 is removed. Owner request on 2026-11-05.
- Why: the neighbourhood rule dimmed every `.flow` element, labels included, so hovering a node hid the very annotations of its arrows; labels inherited the marching dash and glow, which made text hard to read.
- Breaks if ignored: hover shows unlabeled arrows, and a highlighted label flickers.
- Rejected: keep the tip (owner removed it); estimate the box width in Python (wrong when the fallback font loads).

### AK-D28: The validator warns on drawings a person would redraw

- Decision: `layout_warnings()` warns on two arrows side by side under 8 apart, an arrow through a group title, a label over a node's icon or text, a label within 3 of a group border or over a group title, a hub joining 3 or more nodes in one column more than 80 off their middle, a straight edge that cannot be centred at both ends, and an end missing the icon. Group title width in these checks uses 6.4 per title and 5.6 per subtitle character, measured in Chrome (the AK-D21 overflow warning keeps 7 and 6.5).
- Why: on the Atlantic diagram each of these was found by the owner in a screenshot after a 0-warning render.
- Breaks if ignored: the same defects ship whenever the screenshot step is skimmed.
- Rejected: errors instead of warnings (each has legitimate exceptions, such as a label laid across a vertical line); shifting whole columns to clear a label (tried, widened empty space; the owner allowed a label across a vertical line instead).

### AK-D29: The renderer sets no limit on the number of flows

- Decision: `MAX_FLOWS` and its `more than 6 flows` error are removed from `render.py`; `spec-format.md`, `SKILL.md` and the sourcecode validator table no longer state a limit; the palette in `layout-rules.md` grows from six to ten colours. Owner, 2026-11-05.
- Why: the cap was a constant and a sentence with no decision behind it; the combined Atlantic diagram outgrew its six flows when the Event Mesh account was deepened. The chip row already scrolls sideways (`.chips{overflow-x:auto}`) and the phone drawer already scrolls its numbered squares.
- Breaks if ignored: unrelated paths are folded into one chip to stay under the cap, and their captions and walk order become wrong.
- Rejected: a higher cap (still arbitrary); a warning above six (the owner wants no limit).

### AK-D30: An edge may belong to no flow

- Decision: an edge with no `flow` renders as a plain arrow: stroke `#7D8998` 1.6 wide, its own `m-plain` marker, `start`, `end` and `dashed` as for any edge, routed by `route()` (ports, title nudge, layout warnings). It has no `data-from` / `data-to`, so it is outside the chips, the step walk and the hover highlight, and it is never dimmed. A label or badge still names a flow, and a named `flow` must exist (unknown flow stays an error). Owner, 2026-11-05.
- Why: the rule that every arrow names a flow came from the page being a flow walker (AK-D13) and was never recorded as a decision; a link that carries no traffic of its own, such as a gateway to the address it fronts, had only the arrowless dotted connector.
- Breaks if ignored: such links are drawn as invented flows (wrong colour, chip and caption) or as lines with no direction.
- Rejected: a neutral pseudo-flow with its own chip (a chip for lines that are not a flow); arrowheads on `connectors` (two points only, no routing); shell changes to walk plain arrows (they carry no traffic to narrate).

### AK-D31: Connector ends are pulled onto the icon edge

- Decision: `snap_connector()` moves each connector end within `END_REACH` of a node onto the icon side (a horizontal line meeting the icon's height) or onto the icon top or box bottom (a vertical line meeting the icon or box width), with no gap because the line has no arrowhead; an end touching no node stays where the spec put it.
- Why: a connector is written between two hit boxes, which are wider than the icons, so each end left 40 to 110 units of gap on the Atlantic diagram; arrows already had this fix (AK-D24).
- Breaks if ignored: every spec must compute icon edges by hand, and dotted lines read as stopping short of their boxes.
- Rejected: leave the gap and document it (read as a broken line); the agent computes the icon edges (the cost AK-D24 removed for arrows).

### AK-D32: Each diagram lives in its own folder, `diagrams/<slug>/`

- Decision: the agent writes `diagrams/<slug>/<slug>.json` and renders `diagrams/<slug>/<slug>.html` beside it, one folder per diagram, never loose files in `diagrams/`; `SKILL.md` steps 4 and 5 and `README.md` say so. Records mode keeps `docs/diagrams/<slug>/` (AK-D16), so both modes now use one folder per slug. Owner, 2026-11-09.
- Why: the owner wants a folder per diagram for better management [user]; a folder holds the spec, the page and anything the owner adds for that diagram, and a diagram moved into records mode gains the two record files without moving its spec [agent].
- Breaks if ignored: three or more diagrams in `diagrams/` leave six or more loose files whose pairs are told apart only by name.
- Rejected: flat `diagrams/<slug>.json` and `.html` (the rule before this entry; files of several diagrams mix) [user]; a folder only in records mode (leaves the common case flat) [agent].

### AK-D33: A page that shows the target architecture draws planned flows as normal solid flows

- Decision: planned components and flows are drawn like live ones; a dash keeps its meaning (optional, fallback, trust boundary, replication stream); what is not live is listed in the diagram's decisions record so drift is found when each element goes live; `references/layout-rules.md` section Target architecture says so. Owner, 2026-11-10.
- Why: the page is the target, and a dashed or greyed style turns it into a status board that goes stale as parts land; seen on the Solace PROD and UAT diagrams, where peering, the image pull from ECR and the AMQP consumer were not live [user].
- Breaks if ignored: a reader takes a dashed line as an optional path, or a later render silently drops the plan.
- Rejected: dashed or greyed planned flows (mixes two meanings of dash) [user]; a separate "planned" flow colour (the palette is spent on flow identity, and the status changes every release) [agent].

### AK-D34: A component with no AWS icon takes the closest official icon, a label with its real name, and a recorded reason

- Decision: a component without an AWS icon (a Solace broker, Keycloak, Docker Hub) uses the closest official icon, carries the real product name in its label, and the stand-in and the reason are recorded in the decisions record; never an icon that implies a managed AWS service the component is not; `references/layout-rules.md` section Stand-in icons says so. Owner, 2026-11-10.
- Why: the Solace diagrams needed an EC2 icon for the broker and an SQS icon for Solace queues, and without the label and the record a reader mistakes the EC2 icon for a managed broker [user].
- Breaks if ignored: the page reads as if SQS or a managed AWS broker were deployed.
- Rejected: shipping non-AWS brand icons in the icon set (the set is the official AWS package, redistributed under AK-D7) [agent].

### AK-D35: A source edit that only removes or repoints a link still shows as drift; it is reconciled by comparison, then stamped

- Decision: after such an edit `records.py check` reports DRIFT or UPDATED; `show` the node, compare with its `detail`, confirm nothing drawn changed, then `stamp`; never stamp before the comparison; `references/records.md` Workflow says so. Owner, 2026-11-10.
- Why: removing links to deleted diagrams from the Solace documents changed two routed sections and four source files in the check report, and no drawn fact [user].
- Breaks if ignored: stamping without the comparison makes real drift invisible.
- Rejected: teaching `records.py` to ignore link-only edits (it cannot tell a link edit from a fact edit in the same line) [agent].

### AK-D36: The chip row scrolls sideways when the flows do not fit at 1280px

- Decision: the shell is unchanged; `references/layout-rules.md` section Chip row says the row scrolls sideways past about five flows and tells the agent to order `flows` so the important ones come first. Owner, 2026-11-10.
- Why: the Solace UAT page with six flows hid the sixth chip off screen at 1280px [user].
- Breaks if ignored: a reader never sees the later flows' chips.
- Rejected: wrapping the chip row onto several lines (a shell layout change that AK-D13 approved otherwise) [agent].

### AK-D37: Labels and badges stayed at their spec coordinates while `route()` moved their arrow onto a port

- Lesson: two opposite arrows between the same two nodes (a request and its reply) were written 34 apart at y 466 and 500, with each label and badge placed against those lines; `route()` (AK-D24) spread both ends onto ports 20 apart, so the lines moved to 456 and 476 while labels and badges stayed where written. One label landed on its own line, the other 40 below it, and a badge sat between the two lines; on the GitLab OIDC diagrams the badge of one flow read as the other flow's [user]. The bundled example had the same defect on its "LLM calls" label and badge 3.
- Why it looked fine: the spec coordinates were correct against the spec points, and `layout_warnings()` checked labels against nodes and group borders but never against arrows, so the render gave 0 warnings.
- Fix: `attach()` in `render.py` replaces `owner()`; it matches each label and badge to the nearest segment of its flow in the spec points and moves it across by the distance routing moved that segment (y for a horizontal segment, x for a vertical one), and still returns the arrow index for `data-e`. `layout_warnings()` now warns on a label on the line of any arrow and on a badge more than 2 off its own arrow, both after the move. `references/layout-rules.md` Flows and `references/spec-format.md` Validation say so [agent].
- Breaks if ignored: any pair of arrows on one node side reads with crossed labels and badges, and nothing in the render output says so.
- Rejected: placing labels against the routed ports by hand (the agent must predict port positions, the cost AK-D24 removed for arrow ends) [agent]; a warning only (each spec still needs a manual fix after every routing change) [agent]; a `label` field on each edge (changes the spec format and every existing spec) [agent].

### AK-D38: The page has a floating player and two chip views, a slim bar and a vertical rail

- Decision: `assets/shell.html` centres the title; `#bar` floats at the bottom (16px from the edges, at most 980px wide) and holds only Back, the caption, Next and the scrubber, with round media-style Back and Next icons; Play and its 1100 ms walk timer are removed. The default chip view is `#chipbar`, a slim bar sticky under the title: each flow a rounded rectangle with number and name and its colour as the border, filled when pressed, then a divider and `.tools` (view switch, Note, Pause, Night, 32px). The view switch turns on the vertical rail, the committed rail kept as it was: numbered squares centred on the left that open to the name on hover, the switch top-left, Note, Pause and Night bottom-left. On a phone the player floats 8px from the edges and the chips stay under the title as numbered squares with Pause and Night; Note and the switch are hidden. The example page was edited first and reviewed by the owner, then turned back into the shell. Owner, 2026-11-13.
- Why: the player at the bottom frees the top for the diagram and reads like a media control; chips with names under the title show every flow without hovering; the owner kept the rail as a second view and wanted it exactly as before [user]. The tools sit with the chips because they are page settings, not playback, and that removes the 88px left gutter in the slim view [agent].
- Breaks if ignored: removing Pause leaves the moving dashes and packets with no stop (WCAG 2.2.2, AK-D23); moving the tools into the player crowds it again.
- Rejected: Pause removed with Play (fails WCAG 2.2.2) [user]; tools at the bottom-left in the slim view (keeps the 88px gutter and splits desktop from phone) [user]; the rail as the only wide view (names hidden until hover, the reason AK-D13 rejected it as default) [user]; tools pinned under the rail chips in one column (owner preferred the committed rail layout) [user]; falling back to the slim bar below 640px of height (dropped with the return to the committed rail; below about 650px the rail chips overlap Note) [user].
- Not verified: a real touch device, a screen reader, more than six flows in the slim bar.

### AK-D39: A blurred bar became the containing block of the fixed rail

- Lesson: rail chips stayed inside the bar and landed under the player instead of on the left edge. `backdrop-filter` on an element makes it the containing block of its `position:fixed` descendants, and the chips are descendants of the bar. The committed shell guarded this with `body.rail #bar{backdrop-filter:none}`, a line with no comment, which was removed during the redesign as if it were dead.
- Why it looked fine: the rule read as a style tweak, and the bug only shows with the rail switched on.
- Fix: in the rail view `body.rail .chiprow{display:contents}` drops the slim bar's own box, so nothing between the chips and the viewport carries a filter; the shell states the reason on that line.
- Breaks if ignored: any blur, filter or transform added to the chip bar again pulls the rail off the left edge.

### AK-D40: The page has no Notes

- Decision: remove the Note button `#nt`, the note form, the notes list, the `awsk-notes-<path>` storage key, the `pin` state and its Escape branch, and the note CSS from `assets/shell.html`. Owner, 2026-11-27.
- Why: the owner removed the feature from the design review [user]; it is the only page layer with its own pointer capture and stored data, so the shell loses a state every other feature had to check [agent].
- Breaks if ignored: `nbOn()` and the Escape handler keep checking a state no control can set.
- Rejected: hiding the button and keeping the code (dead code that the next change has to read) [agent].

### AK-D41: A chip shows its number and name with no separator

- Decision: drop the `.chip .n::after` middle dot; the number and the name are separated by the chip gap only. Owner, 2026-11-27.
- Why: the owner asked for the dot to go [user].
- Breaks if ignored: n/a.

### AK-D42: Every page control uses a Lucide SVG icon

- Decision: replace the Unicode glyphs of the page controls (rail, Pause, Night, close, and every control added later) with inline SVG icons from Lucide, in one sprite in the shell; Back and Next move to Lucide too. The page carries the Lucide ISC notice, and the MIT notice for the Feather-derived icons it uses (for example `moon`, `download`, `zoom-in`, `zoom-out`, `x`), in a comment beside the sprite. Owner, 2026-11-27.
- Why: the owner wants better icons across the app [user]; a Unicode glyph draws from whatever font the OS has, so it changes size and shape between machines, and Lucide's licence (ISC, plus MIT for icons derived from Feather) allows copying with the notice [agent].
- Breaks if ignored: controls look different on each OS; an icon shipped without its notice breaks the licence.
- Rejected: drawing the icons by hand (owner chose Lucide) [user].

### AK-D43: The player widens to the screen when the caption reaches 5 lines

- Decision: on a wide screen the floating player stays at its 980px width while the caption is under 5 lines; at 5 lines or more it widens to the full screen width less the edge gaps. The line count is measured from the rendered caption, again after fonts load, on resize and on every caption change. Owner, 2026-11-27.
- Why: a long intro (785 characters on the Atlantic diagram) fills about 6 lines at 980px and covers the drawing [user].
- Breaks if ignored: a long caption grows the player upward over the diagram.

### AK-D44: The scrubber shows a step counter and one tick per arrow, and the arrow keys walk

- Decision: show `h / N` beside the caption, draw one tick per arrow on the scrubber in its flow colour, and let Left and Right step back and forward when no field has focus; the tooltips name the keys. A first-visit hint is added only if the owner still finds the scrubber missed after seeing this. Owner, 2026-11-27.
- Why: a first-time viewer does not notice the scrubber and misses the walk [user]; a counter and ticks make the bar read as a timeline without adding a layer [agent].
- Breaks if ignored: the walk, the page's main feature, stays hidden from new viewers.
- Rejected for now: a first-visit hint pointing at Next (one more layer; kept as the fallback) [user].

### AK-D45: On a phone the flow chips become one button with a list that opens below it

- Decision: on a phone the chip row is one button showing the pressed flow's colour and name; tapping it opens the list of All and every flow, with number and name, directly below the button. The freed row holds every page tool. Owner, 2026-11-27.
- Why: the numbered squares hide the flow names and push tools out of the row [user]; a list that opens downward does not cover the floating player at the bottom [agent].
- Breaks if ignored: phone viewers pick flows by number only, and tools stay cut.
- Rejected: a bottom sheet (covers the player) [user].

### AK-D46: Fit mode shows the whole diagram, with manual zoom; the rail exists only in Fit

- Decision: a Fit control hides the header, the hint and the panels, moves the flow chips to the left rail, and scales the diagram so all of it fits the viewport; the floating player stays. Zoom in, zoom out and a zoom level let the viewer choose any scale, and Fit returns to the whole diagram. The separate rail switch `#railbtn` and the rail as a second view are removed. Owner, 2026-11-27.
- Why: a tall or wide diagram never fits on screen, and walking arrows is the main use when presenting [user]; one rail tied to Fit leaves two layouts to test instead of four combinations, and the rail combination is where AK-D39 broke [agent].
- Breaks if ignored: a large diagram can only be read in parts; a rail kept as its own switch doubles the layouts every later change must be checked in.
- Rejected: the rail as a separate view (AK-D38; owner folded it into Fit) [user]; Fit without the player (walking is the presenting use) [user].

### AK-D47: The page downloads the drawn picture, and a switch turns all arrows neutral

- Decision: a Download control saves the diagram as SVG, PNG or WebP, built in the browser from the page's SVG with no server. The picture carries every arrow, no packets, no hover or walk state, no card, and follows the page switches as shown, including Night. A Neutral switch on the page draws every flow arrow, badge and label in the plain-arrow grey, and a download taken while it is on is neutral. Owner, 2026-11-27.
- Why: a picture sent outside the page has no chips, so flow colours carry no meaning there, and the owner wants the download to be what the screen shows [user].
- Breaks if ignored: shared pictures carry colours nobody can decode, or a download differs from the screen the viewer approved.
- Rejected: neutral as a choice inside the Download menu (owner wants a switch and a download of what is shown) [user].
- Settled later: a pressed flow's highlight stays in the picture (AK-D53); Neutral greys the drawing only (AK-D58).

### AK-D48: Export fonts are fetched in the browser at the first export and cached

- Decision: the PNG and WebP exports embed IBM Plex fetched from Google Fonts in the browser when the viewer first exports, kept in a cache so later exports do not download again; no font file is stored in this repository or in a rendered page; without a network the export falls back to the system font. Owner, 2026-11-27.
- Why: an SVG drawn onto a canvas cannot load an external font, so without embedding the picture uses a fallback font and labels change width [agent]; shipping the fonts would bring back the 1MB pages AK-D5 rejected [user]. Measured 2026-11-27: the Latin subset is one variable file for Plex Sans (45,712 bytes, every weight) and one for Plex Mono 500 (14,904 bytes); Google Fonts sends `Access-Control-Allow-Origin: *` on the CSS and the files, and the files carry `max-age=31536000` [agent].
- Breaks if ignored: exported labels render wider than on screen and may overflow their boxes.
- Rejected: fonts packed in the repository or the page (AK-D5) [user].
- Settled later: the cache location (AK-D57).

### AK-D49: Panels show as tabs under the diagram on desktop and as an accordion on a phone, designed on a board first

- Decision: the panels under the diagram become tabs on a wide screen and stay an accordion on a phone. Their new shapes are drafted on the frontdoor design board for the owner to review before any code, and this work starts after the export phase. Owner, 2026-11-27.
- Why: today's panels are lists that read as walls of text, and the owner wants to see options before choosing [user].
- Breaks if ignored: panel shapes are built before the owner has seen them and redone.
- Rejected: building the panel kinds now from the agent's proposal (flows, status, table, compare, with node references) [user].

### AK-D50: New UI animations also run when the OS asks for reduced motion

- Decision: every UI animation added to the shell runs whatever `prefers-reduced-motion` says, as the diagram motion does (AK-D23). Owner, 2026-11-27.
- Why: one rule for all motion keeps the page the same on every machine [user].
- Breaks if ignored: a page half follows the OS setting and looks different from the author's screenshot again.
- Rejected: honouring `prefers-reduced-motion` for UI animation only (two rules for one page) [user].

### AK-D51: The shell has a regression suite in Playwright, kept outside the skill folder

- Decision: browser tests for the shell live under `tests/` at the repository root and run with `uv run --with playwright`; they render the sample specs and check every shell feature at desktop and phone widths, with no page error and no sideways scroll. They are written against the current shell before any shell change. Owner, 2026-11-27.
- Why: the AK-D39 break came from a line that looked dead and was only visible with the rail on, which a test of the rail position catches [agent]; outside `awsketch/` the tests never ship with the skill, and the renderer keeps its stdlib-only rule [agent].
- Breaks if ignored: a change for one feature breaks another and only a screenshot review catches it.

### AK-D53: A download keeps a pressed flow's highlight

Closes AK-Q8.

- Decision: when a flow is pressed, the downloaded picture shows it highlighted and the other flows dimmed, as on screen; the walk step, hover, the card and packets are never in the picture. Owner, 2026-11-28.
- Why: the viewer decides what the picture shows, so one flow can be sent as its own picture [user]. AK-D47 asked for the screen as shown and also for no interaction state, and a pressed flow is both [agent].
- Breaks if ignored: a picture of one flow cannot be made, or a walk step half-way through ends up in a picture sent outside.
- Rejected: always the overview with every arrow at full strength (takes the choice away from the viewer) [user].

### AK-D54: The phone player puts the caption on its own row above the controls

Closes AK-Q9.

- Decision: on a phone the caption fills a full-width row (tap to open, as now); below it one row holds Back, the scrubber with its step counter, and Next, the buttons 36px; reviewed on screen in AK-P21. Owner, 2026-11-28.
- Why: today Back and Next hold fixed columns on both sides of a 2-line caption, wasting width [user].
- Breaks if ignored: the caption keeps a narrow middle column and wraps into more lines.

### AK-D55: On a phone Fit scales the diagram to the screen width

Closes AK-Q10.

- Decision: on a phone Fit scales the diagram to the screen width, the flow list button stays at the top, and manual zoom is the browser's pinch plus the zoom buttons; there is no rail on a phone. Owner, 2026-11-28.
- Why: the rail is wide-screen only, and a 1100-wide sheet fitted whole to a 375 screen shrinks labels to about a third [agent].
- Breaks if ignored: a phone Fit that fits both dimensions makes labels unreadable, or a rail takes width the phone does not have.

### AK-D56: The light UI animations

Closes AK-Q11.

- Decision: the card fades and scales in over 150 ms, the caption cross-fades on a step change, the phone flow list slides open over 180 ms, panel tabs fade, Fit eases over 200 ms; no load animation, bounce or parallax; durations are CSS tokens; they run whatever the OS motion setting (AK-D50) and are reviewed on screen in AK-P25. Owner, 2026-11-28.
- Why: the owner wants light motion that does not cost usability [user]; each animation marks a change of state the viewer caused, and nothing moves on its own [agent].
- Breaks if ignored: motion added per feature drifts in speed and style, or decorative motion slows the page down.
- Rejected: a load animation, bounce, parallax (motion with no state change behind it) [agent].

### AK-D57: Export fonts are cached in Cache Storage, keyed by the font file URL

Closes AK-Q12.

- Decision: the export keeps each fetched font response in Cache Storage under the font file URL, so a new Google Fonts version is fetched once and replaces the old one; where `caches` is missing or throws, the fonts are kept in memory for the page load. Owner, 2026-11-28.
- Why: measured 2026-11-28 in Chrome and Edge under Playwright on a `file://` page: `isSecureContext` is true, `caches.open` works, and a second page load in the same profile found the cached Plex Sans file (45,712 bytes) with no request; an SVG built as a Blob and drawn onto a canvas without the font measured 357 wide for a test label and 367 with the font embedded as a data URL, so embedding takes effect; the canvas is not tainted and encodes PNG and WebP [agent].
- Breaks if ignored: every export downloads the fonts again, or an export with no network loses fonts it had already fetched.
- Rejected: memory only (downloads again on each page load) [agent]; `localStorage` as base64 (about 80KB of string in a store other pages share) [agent].
- Not verified: Firefox, and a published Artifact page.

### AK-D58: Neutral greys the drawing only and is not remembered

Closes AK-Q13.

- Decision: the Neutral switch greys every flow arrow, badge and label in the drawing; chips, scrubber ticks and the caption keep their flow colours; the switch starts off on every page load. Owner, 2026-11-28.
- Why: a viewer still picks a flow by colour while preparing a picture [agent]; a page that opens grey with no visible reason reads as broken [agent].
- Breaks if ignored: with grey chips the viewer cannot tell flows apart while choosing what to export.
- Rejected: remembering Neutral like Night (a page could open grey) [agent].

### AK-D59: The shell script is written one statement per line

Closes AK-Q14.

- Decision: in AK-P18, right after the suite passes on the current shell, the script in `assets/shell.html` is rewritten with one statement per line and indentation, nothing else, as its own commit; later edits keep that form. Owner, 2026-11-28.
- Why: the script packed several statements on one line, for example the whole `spot()` function on one line, so an edit anchored on text inside the line is easy to misplace and a one-word change shows the whole line in a diff [agent].
- Cost: the script grows from about 130 to an estimated 300 to 350 lines, and a rendered page no longer matches the previous page byte for byte, so AK-P18 compares the suite results and screenshots instead [agent].
- Breaks if ignored: edits to one statement keep landing beside it on the same line, and reviews of shell changes read whole functions to find one change.

### AK-D60: The panels design board shows 5 variants and covers the panel shape and the four panel kinds

- Decision: the panels board built before AK-P24 shows 5 variants and covers the panel shape (tabs on a wide screen, accordion on a phone) and the panel kinds flows, status, table and compare, with links to nodes. Owner, 2026-11-29.
- Why: the owner wants to see the panel kinds before choosing [user]. AK-D49 rejected building them from the agent's proposal and asked for the shapes to be drawn first; the board is that drawing [agent].
- Breaks if ignored: the owner picks a panel shape without having seen the kinds that fill it, and the kinds are redone after the pick.
- Rejected: a board with the shape only (the AK-D49 rejection of the panel kinds is reversed by the owner) [user]; fewer or more than 5 variants (the owner's number) [user].

### AK-D61: Fit has no edge strips, controls are mouse-sized, the step shows in a tip, milestones are dots and the intro sits under the title

- Decision: owner feedback on the Atlantic page in Fit at 1440x900, Owner, 2026-11-29. (1) On a wide screen every page control (tools, zoom group, rail chips, Back, Next) is about 32px with 16px icons; the phone keeps its touch sizes. (2) In Fit the sheet spans the viewport less a 4px gap and the controls float over its padding; the diagram is scaled into the sheet content box, so no control covers it at the whole-diagram zoom. (3) The flow chips are a column at the left; the tools (Fit, Pause, Night, Neutral, Download) and then the zoom group (zoom out, level, zoom in) are a column at the right; nothing sits along the top; the Download menu opens to the left of its button; the rail shrink rule stays and the right column fits 1280x600. (4) The h / N counter #ctr is removed as a fixed element, also on a phone; the step shows in a tip #stip over the scrubber thumb while the pointer, keyboard focus or a drag is on the scrubber, and ria-valuetext carries it. (5) The per-arrow ticks are 6px round dots in the flow colour, centred on the track at each arrow's thumb position, against a 16px thumb, also on a phone. (6) The overview intro moves from the player to the header under the title; the header is sticky, hides while the page scrolls down and shows again on scroll up; the player holds only step captions and the 5-line widening rule (AK-D43) applies to them.
- Agent placement choices [agent]: the player with no flow pressed shows All flows, a pressed flow shows its caption; Fit shows the intro nowhere (the header is not displayed, as before); sheet padding 56px left, 72px right, 8px top and player height plus 28px below, controls 12px from the left and 24px from the right (clear of the scrollbar of a zoomed diagram) and the player 76px from both sides at 20px from the bottom; the right column keeps the DOM order top to bottom with a 14px break before the zoom group; right column tips open to the left; rail chips shrink down to 24px; the dots carry a 1.5px ring in the card colour so they show on the filled track; the tip is 52px wide and clamped inside the player and Escape hides it; the chip bar sticks under the visible header through --hh; on a phone the intro is cut to 2 lines while the header is away from the top of the page (ody.scrolled), so the returning header does not fill the screen; the phone flow list is ox-sizing:border-box so its cap ends at the player.
- Why: the owner wants the diagram to have more space and no fixed strips [user]; a counter column beside the caption and a long intro inside the player waste width and height [user]. The padding approach keeps the controls off the drawing without a strip [agent].
- Breaks if ignored: a strip or a 44px control returns and the whole-diagram zoom shrinks; a blur, filter or transform on an ancestor of the fixed chips and tools pulls them off their edges again (AK-D39), which is why the header, not the chip bar, is the element that transforms and holds no fixed descendant.
- Rejected: keeping #ctr beside the caption (owner removed it) [user]; the intro shown in Fit (header hidden to give the diagram the space) [agent]; an empty caption with no step (leaves a gap between Back and Next) [agent]; a vertical page strip on the left or top for the controls (the feedback) [user].
- Amends: AK-D38 (tools and chips placement in Fit, player content), AK-D43 (the line count is of step captions, not the intro), AK-D44 (counter and ticks replaced by tip and dots), AK-D46 (rail plus top row replaced by two floating columns), AK-D54 (the phone second row has no counter column).
### AK-D62: The first-visit hint is deferred until the remaining phases are done

- Decision: the first-visit hint pointing at Next (the AK-D44 fallback, reviewed with AK-P20) is not decided now; the owner takes it up again after the remaining phases are complete. Owner, 2026-11-29.
- Why: the owner wants to judge the step tip and the dots of AK-D61 in use before deciding whether the scrubber still needs a hint [user].
- Breaks if ignored: a hint layer is added before the owner has seen whether the tip and dots make it unnecessary.
- Rejected: deciding the hint at the panels board gate (the date AK-P20 named) [user].

### AK-D63: The sticky header returns only when the page is back at its top

- Decision: the sticky header (title and intro) hides on a scroll down and returns only when the page is back at its top (scrollY 0), never on a scroll up; `body.scrolled` and the phone 2-line intro cut are removed. Owner, 2026-11-29.
- Why: the owner's design showed the header only on reaching the anchor at the top; returning on any scroll up was a misreading of the feedback and filled the screen mid-page [user]. The cut served only a header that returned mid-page [agent].
- Breaks if ignored: the header covers the page on every small scroll up, and the phone intro is clamped for a case that no longer exists.
- Rejected: returning on any scroll up (the first reading of the owner's feedback) [user].
- Amends: AK-D61 point (6) and its agent placement choice on `body.scrolled`; the rest of AK-D61 stands.

### AK-D64: Panels are composed freely from an element template, not from fixed panel kinds

- Decision: an author builds any panel from a template of elements (paragraph, list, steps, callout, facts, compare, quote, plus small visuals and icons); there is no fixed list of panel kinds in the spec. The article kinds researched beside a diagram (business story, how a request works, technical deep-dive, decisions and trade-offs, security, reliability, data, integrations, roadmap, glossary and others) are suggestions in the docs only. Sensitive content (project status and what is mocked, cost, risks, team) is simply left out of the suggestions: no hide flag, no `show` field, no `--check` warning. Owner, 2026-11-29.
- Why: a fixed kind list drifts from what a given page needs [user]; visuals and icons are allowed because they prevent walls of text, so the elements are not held to a strict less-text rule [user]; an author who wants status shown writes it, and naming a hiding mechanism only draws attention to it [user].
- Breaks if ignored: authors force content into kinds that do not fit, or the page advertises that parts are hidden.
- Rejected: the 5 round-1 board variants (flows, status, table and compare kinds with node links) - too much detail and presentation, hard to read, and highlighting a node from a panel is meaningless while the diagram is scrolled off screen [user]; a `kind` plus `show` field with default-off kinds removed from the HTML and a `--check` warning [user]; a strict 200-word cap per panel [user].

### AK-D65: Panels support three presentations, each for its own kind of content, and the phone is designed with the desktop

- Decision: the page supports three panel presentations: tabs below the diagram (independent content that needs no paired view), a continuous list with a table of contents (storytelling or grouped content), and a vertical panel list beside the diagram (content read together with the diagram), the screen split 1:3 panel to diagram with a draggable divider so the viewer can resize it. Every presentation is designed for the phone as a first concern, not fitted after the desktop. Owner, 2026-11-29.
- Why: each presentation suits a different reading scenario [user]; reading while seeing the diagram needs both on screen at once [user]; earlier work did best on the desktop and neglected the phone [user].
- Breaks if ignored: content meant to be read against the diagram is placed where the diagram is off screen, or the phone gets a squeezed desktop layout.
- Rejected: one presentation for every page (tabs only, the shape of AK-D49) [user].
- Amends: AK-D49 (tabs on desktop, accordion on phone) to three presentations.

### AK-D66: The new panels need no backward compatibility with `sections`

- Decision: the panel engine drops the old `sections` list (`title`, `items` with `lead` and `text`, `open`, `ordered`) without a compatibility path; an agent using the new engine re-crafts an old spec's content into the new elements. Owner, 2026-11-29.
- Why: any agent with the new engine can take the content and craft it again [user].
- Breaks if ignored: the engine carries a second, older rendering path that nothing needs.
- Rejected: reading an old `sections` entry as one list or steps panel [user]; keeping the old `<details>` rendering for old specs [user].

### AK-D67: The first panel by default is the architecture explanation, written from the user's source documents

- Decision: the default first panel is an architect's explanation of the architecture, written from the document files or sources the user gave when the diagram was first created (records mode is the main source). When the user has only the diagram HTML and no document, the agent tells the user that the explanation will rest on the diagram alone and continues only if the user accepts that risk. Owner, 2026-11-29.
- Why: the source documents hold the reasoning the diagram cannot [user].
- Breaks if ignored: the explanation is invented from the drawing and reads as fact.
- Rejected: generating the explanation from the spec's flows and component notes as a default [user].

### AK-D68: Steps are numbered per arrow

- Decision: the step number labels each arrow, not the whole flow, so a flow is walked arrow by arrow, paired with the panel beside the diagram for step-by-step inspection. Owner, 2026-11-29.
- Why: the step-by-step approach gives the viewer a deeper look at the progress of a flow [user].
- Breaks if ignored: a number names a whole flow and the viewer cannot point at one step of it.
- Rejected: one number per flow (the numbering until now) [user].

### AK-D69: The UI gets more animation, starting with the move into and out of Fit

- Decision: the shell gets more animation and transitions than the light set of AK-D56; the first named one: between the normal view and Fit, the flow chip bar slides into the top edge and the buttons of the two side columns move in one by one (and the reverse on leaving Fit). Owner, 2026-11-29.
- Why: the light set alone is not enough for the UI and UX the owner wants [user].
- Breaks if ignored: mode changes jump, and the page feels static.
- Rejected: AK-D56's light set as the complete animation scope [user].
- Amends: AK-D56 (extends its scope; its run-whatever-the-OS-setting rule of AK-D50 stands).

### AK-D70: The diagram title and description, and a page footer, each get their own design deck of 5 variants

- Decision: two new pages on the frontdoor design board, separate from the panels page, each with 5 variants: (1) the diagram title and description shown with researched visual treatment instead of plain text; (2) a footer with the awsketch logo on the left and the link to the awsketch GitHub repository on the right. Every new design consideration goes onto the board first, with the design-taste-frontend skill as art guidance. Owner, 2026-11-29.
- Why: the title and intro read as plain text today [user]; the owner wants to compare shapes before any code [user].
- Breaks if ignored: design choices are built before the owner has seen them and redone.
- Rejected: treating the title and description as a round of the panels page [user].

### AK-D71: Workers are Claude Code on Sonnet 5.5 medium, and the coordinator briefs its plan before dispatching

- Decision: work runs through Orca orchestration with workers on agent `claude`, model `claude-sonnet-5-5`, effort `medium`; the coordinator presents the orchestration plan to the owner before dispatching workers, and keeps the pack current through baselinedocs-save. Owner, 2026-11-29.
- Why: the owner moved the coordinator from Kiro to Claude and chose the worker model [user]; the owner wants to see the plan before workers spend effort [user].
- Breaks if ignored: workers start on a plan the owner has not seen, or run on a model the owner did not choose.
- Rejected: Kiro workers with the model from Kiro's own config (the setup until 2026-11-29) [user].

### AK-D72: Flows are labelled A, B, C and their arrows A1, A2, A3

Closes AK-Q15.

- Decision: a flow is labelled by a letter (A, B, C) on its chip, badge and player, and each of its arrows by the flow letter plus the arrow's number in the flow (A1, A2, A3). Owner, 2026-11-29.
- Why: with numbers on each arrow (AK-D68), a numbered flow read like a step [user]; a letter and a number never read as the same kind of label [agent].
- Breaks if ignored: a flow label and a step label look alike and the viewer cannot tell which one a badge names.
- Rejected: numbers for flows with steps as 1.1, 1.2 [user].

### AK-D73: Animation variants are pages the owner opens; design boards use the e-commerce sample; panels round 2 has 3 variants

- Decision: the animation variants of AK-D69 are built as HTML pages linked from the design board, which the owner opens to watch the motion, instead of still pictures; every design board page uses the public e-commerce sample, not a private work diagram; the panels round 2 has 3 variants, each showing the element template in all three presentations. Owner, 2026-11-29.
- Why: a still WebP cannot show motion [user]; the e-commerce sample is already public, so no project data reaches a board picture [user]; each variant already carries many pictures [agent].
- Breaks if ignored: motion is judged from stills, or private diagram content lands in design renders.
- Rejected: describing animations on the board and reviewing them only on the live page [user]; 5 panel variants [user].

### AK-D74: The panels take the light-card style with AWS icons

- Decision: the panels are built in variant B of panels round 2 on the design board - rounded corners, light cards, real AWS icons, elements set apart as clear blocks and buttons - in all three presentations, with sentence-case sub-titles instead of all-caps. Owner, 2026-11-29.
- Why: it was the clearest of the three, with rounded corners and elements set apart clearly [user]; all-caps sub-titles read as AI-made [user].
- Breaks if ignored: the built panels drift from the reviewed look.
- Rejected: variant A, editorial reading column - clean but a wall of text [user]; variant C, technical notebook - a dotted grain background and boxes and buttons with a coloured bar on the left read as AI-made, and the highlighter-marked nodes are hard to look at [user].

### AK-D75: The title sits on the left and the main and sub description on the right

- Decision: the header uses the layout of variant C of the title board page: the title on the left, the main description and a sub description on the right; its presentation is redone without an annotation line above the title, without a bar on the left and without a highlighter on the main description, and is refined on the board before it is built (AK-Q16). Owner, 2026-11-29.
- Why: the placement of the content fits; the presentation read as AI-made [user].
- Breaks if ignored: the header is built with the presentation the owner rejected.
- Rejected: variant A, facts row - the services and AZ counts are worth showing but the flow and component counts are not needed [user]; variant B, map and legend - a minimap is useless and a flow legend repeats the flow bar [user]; variant D, flow card - repeats the flow list [user]; variant E, split with stat strip - plain text with no icons, weaker than A [user].

### AK-D76: The footer is a centred typographic signature that links the owner's repository

- Decision: the footer follows variant C of the footer board page, a centred signature of the awsketch wordmark over the repository link, with no drawn logo mark: the branding stays typographic. The link points to the owner's repository `https://github.com/the-khiem7/AWSketch`. Owner, 2026-11-29.
- Why: the brand is typographic and no logo is to be added without the owner [user]; the link marks authorship [user].
- Breaks if ignored: an unapproved logo appears on every rendered page, or the authorship link points elsewhere.
- Rejected: a small dashed-flow logo mark drawn by the agent [user]; variants A, B, D and E [user].

### AK-D77: Visual tells that read as AI-made are not used

- Decision: designs avoid the tells the owner named as AI-made: all-caps sub-titles, a coloured bar on the left of a box or button, dotted or grain backgrounds, highlighter-pen marks on text or nodes, and an annotation line above a title. Owner, 2026-11-29.
- Why: they make the page read as generated rather than designed [user].
- Breaks if ignored: every new design round repeats the same rejected look.

### AK-D78: The title header uses open columns, and the spec gains an optional facts field

- Decision: the header follows variant A of title round 2 on the board, open columns: a bold title on the left that steps down in size with its length, the main description and a muted sub description on the right with no rule or panel between them, and one plain facts line of icon, numeral and label under the title; the spec gains an optional `facts` object with `region` and `azs`, which the facts line shows when present. Owner, 2026-11-30. Closes AK-Q16.
- Why: the refinement round drew the long title and the facts line that AK-D75 left open [agent]; A is the lightest and shortest header and its facts line drops cleanly when a spec has no facts [agent]; the AZ count on the board was counted from the drawing as a stand-in and must come from the spec, not be guessed [user].
- Breaks if ignored: the header is built with a presentation the owner did not pick, or the AZ and region figures are inferred from boxes in the drawing and can be wrong.
- Rejected: variant B, ledger - three hairlines read as a table and the stat row takes a whole line for two facts [agent]; variant C, tinted aside - the tallest header, and its large light title loses the effect when a long title steps down [agent]; building straight from AK-D75 without a refinement round - the rejected presentation and the long title were never drawn [agent].

### AK-D79: The player caption carries no flow colour bar

- Decision: the 4px flow-coloured bar on the left of the player caption (`#cap`) is removed with no replacement colour mark; the caption is text only. Owner, 2026-11-30.
- Why: a one-sided bar is one of the tells AK-D77 bans [user]; the scrubber dots already show the flow colour [user].
- Breaks if ignored: the player keeps the one-sided bar the owner rejected on every page.
- Rejected: a flow-coloured dot before the caption text, like the chip dot (agent's recommendation) - the scrubber dots already carry the colour [user]; keeping the bar because it sits in the player rather than a content box [user].

### AK-D80: The services count is derived from the drawing, and the spec may override it

- Decision: the header facts line counts distinct AWS services from the drawing's icons (group and general icons left out, resource icons merged into their service by name), and an optional spec field `facts.services`, a positive whole number, replaces that count when given; `render.py --check` warns when the given number differs from the derived one. Owner, 2026-11-30.
- Why: the derived count stays current with the drawing without author effort [agent]; an icon named unlike its service, or a service the drawing does not show, makes the derived count wrong, and the author needs a way to state the true figure [user].
- Breaks if ignored: a wrong services figure shows in every page header with no way to correct it, or an override silently drifts from the drawing.
- Rejected: the derived count alone, with no override [user]; dropping the services count and keeping only region and AZs [user].

### AK-D81: The scrubber track is one coloured segment per flow

- Decision: the scrubber follows variant A of scrubber round 1 on the board, flow segments: the track is one segment per flow in flow order, as long as its arrow count; the segment holding the thumb is thick, full colour up to the thumb and tinted after it; per-arrow step marks show in a pressed flow, and under All flows only inside the current segment when each step has 9px or more. Owner, 2026-11-30. Closes AK-Q17.
- Why: one dot per arrow of every flow crowds the track, 31 dots on the e-commerce page in a 256px phone track and 80 or more on larger specs [user]; segments keep the flow colour cue, which the scrubber alone carries since AK-D79, without a dot per arrow [agent].
- Breaks if ignored: the crowded dots return, or the player loses its only flow colour cue.
- Rejected: B, thinning dots - a thinned dot no longer means one arrow, and the picture changes on resize or press, which reads as a glitch [agent]; C, colour ribbon - no mark to aim at on the track at any width, and a pressed flow loses its step count [agent]; a scrubber that steps by flow, as its own variant - set aside before the round, with the by-arrow and by-flow stepping compared by a switch on each variant page [user]; keeping one dot per arrow [user].
- Known limits [agent]: at 390 wide a step gets 6.4px at 40 steps and 3.2px at 80, so a finger cannot pick one step on the track (Back, Next, the arrow keys and dragging with the tip do); a flow of 2 arrows is a short stub; the unwalked tints are pale in the dark theme. The board renders used the e-commerce sample and a labelled 80-step stand-in, never a private spec.

### AK-D82: The header scrolls with the page; only the chip bar stays on screen

- Decision: the header (title, facts, main and sub description) is a normal part of the page that scrolls away with it, on every width; it is not sticky, never hides and never returns; the flow chip bar is the only element kept on screen while scrolling, stuck at the top edge. Fit is unchanged. Owner, 2026-11-30.
- Why: the owner meant a header fixed into the page, not one that returns at the top; only the workflow bar is meant to stay on screen [user]. The sticky header slid out with a transform while the chip bar followed `--hh`, so mid-transition the drawing showed between them and a blank band sat above the chip bar (owner's screenshots of the Atlantic page) [agent].
- Breaks if ignored: the header keeps covering the drawing or leaving a blank band while the page scrolls.
- Rejected: a sticky header that returns only at the top of the page (AK-D63) [user]; a sticky header that returns on a scroll up (AK-D61 point 6) [user].
- Amends: AK-D61 point (6), the sticky header part; reverses AK-D63.

### AK-D83: The header columns split 50/50, or 40/60 for a long description, and the description fills its column

- Decision: on a wide screen the title column and the description column split 50/50; when the main description is long (over 220 characters, the same switch that already steps its font down) they split 40/60; the description fills its whole column with no character-width cap. The phone keeps one column. Owner, 2026-11-30.
- Why: a long description capped at 64 characters per line left an empty band on the right and made the header lopsided [user]; one switch for "long" keeps the font step and the split from disagreeing [agent].
- Breaks if ignored: a long description stays a narrow tall block beside a short title.
- Rejected: counting the main and sub description together against the threshold - a second "long" rule beside the font step [user].

### AK-D84: The hint line under the diagram is removed, with its spec field

- Decision: the hint line under the drawing (`p.hint`), the spec field `hint`, its default text and its row in the spec reference are removed; `render.py --check` warns that a spec still carrying `hint` is no longer read. Owner, 2026-11-30.
- Why: the owner asked for the line to go [user]; an old spec should learn the field is dead rather than fail or be silently ignored, and no compatibility path is kept, as with `sections` (AK-D66) [agent].
- Breaks if ignored: the line returns through the default text on every page.
- Rejected: dropping only the default and keeping an author-written hint [user].

### AK-D85: Panel element icons are Lucide icons fetched at render time, with an offline fallback

- Decision: a panel element may name a Lucide icon; `render.py` fetches it from a public CDN at render time and inlines it in the page, so the rendered page itself needs no network; when the machine is offline the render still completes. Owner, 2026-11-30.
- Fallback and safety [agent]: a fetched icon is cached per user outside the repository and the cache is used first; offline with no cached copy, the element renders without its icon and the render prints a warning naming each missing icon; the CDN URL pins an exact Lucide version; an icon name must match `[a-z0-9-]+`; a fetched file is parsed and only plain shape elements and their geometry attributes are inlined, so a changed or compromised CDN file cannot put script or links into a page.
- Why: titles of panel elements read as bare text without icons [user]; the client machine must not have to clone an icon package [user]; fetching keeps the skill folder free of a large icon set [user].
- Breaks if ignored: an offline render fails or produces a page that loads icons from the network, or unchecked SVG from a CDN lands in a page.
- Rejected: bundling the whole Lucide set in the skill folder (agent's recommendation) [user]; bundling a curated subset of about 150 icons [user]; only the AWS icons already shipped - no fitting icon for titles like "Why it has this shape" [user].

### AK-D86: The header AZ icon and panels round 3 are designed on the board, 3 variants each, in all three presentations

- Decision: the board gets a header page round with 3 variants of an icon for the Availability Zones fact, and panels round 3 with 3 variants that fix the panels feedback of 2026-11-30: content filling only the left side, a main paragraph that does not lead, block titles sunk in the content, and element titles with no icon (AK-D85); panels round 3 covers the tabs, story and beside presentations and the phone. Owner, 2026-11-30.
- Why: every new design question goes onto the board before code [user]; three presentations each have their own reading scenario (AK-D65) and the phone is a first concern [user]. The left-side-only content comes from `.pn-body` being CSS columns, which fill the left column first and leave the right empty when content is short [agent]; the AWS icon set has no Availability Zone icon, an AZ is drawn as a dashed box [agent].
- Breaks if ignored: the panels are rebuilt from the agent's guess, or fixed for tabs only and left broken in story and beside.
- Rejected: 5 variants [user]; tabs only [user].

### AK-D87: The animation board shows 3 variants

- Decision: the animation round of AK-P25 shows 3 full motion styles as openable pages (AK-D73). Owner, 2026-11-30.
- Why: the owner took the recommended count [user]; three styles (fast and tight, soft with stagger, expressive with a deeper Fit move) span the range without repeating one idea [agent].
- Breaks if ignored: the round is built with a count the owner did not pick.
- Rejected: 5 variants [user].

### AK-D88: Under All flows, Next steps one arrow at a time

- Decision: with no flow pressed, Back, Next and the arrow keys move one arrow at a time through every flow in order, as before the segmented scrubber (AK-D81). Owner, 2026-11-30.
- Why: the owner chose stepping by arrow [user]; the segments already show where one flow ends, so a by-flow step adds no information [agent].
- Breaks if ignored: the scrubber build changes the step size the owner kept.
- Rejected: Next moving one whole flow at a time under All flows [user].

### AK-D89: Work is delegated to the coordinator's own subagents, not Orca workers

- Decision: implementation and board work run through the coordinator's own Claude Code subagents (the Agent tool); Orca orchestration workers are no longer used. Each subagent gets a closed list of changes and reports any further change it thinks is needed instead of making it; the coordinator checks the diff against the brief before committing. Owner, 2026-11-30.
- Why: Orca workers changed things the owner did not ask for, W11 named as the example [user]. In W11's case the header showed one description level because the suite's machine-local Atlantic spec predates the `subintro` split, not because the worker merged the two levels; the worker did add an unrequested 8px strip and a beside-height handler, each reported but not asked for [agent].
- Breaks if ignored: unrequested changes land in commits the owner has to find and undo.
- Rejected: Orca workers on agent `claude`, Sonnet 5.5 medium (AK-D71) [user].
- Amends: AK-D71, the Orca part; the plan briefing before work stands.

### AK-D90: The header descriptions keep two clearly different text levels at any length

- Decision: the main description and the sub description always read as two levels, the main larger in ink and the sub smaller and muted, also when the main description is long; a long main description no longer steps down to body size. Owner, 2026-11-30.
- Why: the owner saw a single level and called it a wall of text [user]; the font step for a main description over 220 characters (an agent choice in AK-P28) set it to 15px, the sub description's size, so only colour told them apart [agent].
- Breaks if ignored: a long header reads as one block of text.
- Rejected: stepping a long main description down to body size (AK-P28 agent choice) [user].

### AK-D91: The Availability Zones fact uses the AWS VPC group icon

- Decision: the AZ count is its own fact item with the official AWS VPC group icon (`group-virtual-private-cloud-vpc`) in the same tile as the other facts. Owner, 2026-11-30.
- Why: the owner named the VPC icon [user]; it is an official AWS icon already shipped and the AZs are drawn inside the VPC, so no new colour or drawn mark is needed [agent].
- Breaks if ignored: the AZ fact gets an invented or third-party icon beside two official ones.
- Rejected: title round 3 variant A, Lucide `layers` (an icon from outside the AWS set) [user]; B, dashed box mark [user]; C, count pictogram [user].

### AK-D92: Panels follow rules, not one fixed layout; the authoring agent picks a balanced grid or a title rail per panel

- Decision: no single panel layout is imposed; for each panel the authoring agent picks variant B of panels round 3 (main paragraph full width as the lead, blocks in a two-column grid that fills both sides) or variant C (block titles with icons in a narrow left column, content on the right), and arranges the data and illustrations itself; the skill fixes only what must not happen: block titles small or sunk in the content, content piled on one side, a main paragraph that does not lead, element titles with no icon where one fits, and the visual tells of AK-D77. Owner, 2026-11-30.
- Why: the owner does not want the UI forced into one shape [user]; arranging the data and choosing illustrations is the authoring agent's job and creativity [user].
- Breaks if ignored: every panel is forced into one shape that suits some content and not other content, or a panel repeats the faults the owner already flagged.
- Rejected: one fixed layout for all panels [user]; variant A, reading column [user].

### AK-D93: A panel's lead is its paragraph only when the author wrote it first

Closes AK-Q18.

- Decision: a panel shows a lead only when its first element is a `paragraph`; elements keep the order the author wrote, and `render.py --check` warns when a panel holds a paragraph that is not its first element. Owner, 2026-12-01.
- Why: the page must not silently reorder content, and arranging the panel is the authoring agent's job (AK-D92) [user]; a paragraph written last is often a conclusion that would read wrong at the top [agent].
- Breaks if ignored: the page order differs from the spec and a closing paragraph opens the panel.
- Rejected: always moving the first paragraph to the top as the lead (an agent choice in the AK-P34 build) [user].

### AK-D94: The beside list followed scrolls the viewer did not make and pressed another flow

- Lesson: on the e-commerce page at 1440x900, 1280x600 and 1100x800, a chip press followed by Next and Back sometimes ended with flow `web` pressed instead of the chip pressed (the suite's `errors` scenario failed on a disabled Next). A logger caught an untrusted click on `#f-web` about 75ms after Next: the beside list's scroll spy had run `showStep` for the item at its reading line, and `showStep` presses the item's flow chip when the arrow is in another flow. The spy treated every scroll of the list as the viewer reading on, except during a 500ms window after a scroll of its own.
- Why it looked fine: the 500ms window covered a smooth scroll that brings an item into view on a quiet machine, and a direct test of one chip press never failed; the list also scrolls when it is resized under its position (player or header height changes) and when a smooth scroll outlasts the window, and neither had a test.
- Fix: the spy follows a scroll only when it starts within one second of the viewer's hand on the list (wheel, touch, press including the scrollbar, key); bringing an item into view clears that mark, so a press on a step chip in the list is not taken for reading on. The suite marks its scripted list scrolls with a wheel event and checks that a scroll with no hand leaves the walk alone. Three replays of the failing sequence after the fix pressed the right flow every time, against one to five wrong presses per replay before.
- Breaks if ignored: any scroll of the list the viewer did not make (a resize, a long smooth scroll) can move the walk and press another flow by itself [agent].
- Rejected: a longer fixed window after our own scroll (a resize scroll has no start of ours to time from) [agent]; skipping the spy while the list sits where we scrolled it (a mid-scroll stall still runs it) [agent].

### AK-D95: The phone header is bounded by its description cut, not by 30 percent of the screen

- Decision: on a phone the description shows at most four lines and the sub description at most two, each cut with an ellipsis and opened in full by a tap; the header may then pass 30 percent of the screen, and that share is checked only when neither description is cut. Owner, 2026-12-01.
- Why: the owner reviewed the cut and tap on the Atlantic page and found the behaviour good [user]; with a four-line description, a sub description and facts the header reaches 247px of 800 (30.9 percent), and no layout keeps all of that text and the facts under 30 percent [agent].
- Breaks if ignored: the suite fails on a header the owner accepted, or the descriptions are shortened further on a phone to meet the share.
- Rejected: tighter phone spacing to pull this header under 30 percent (a longer spec passes it again) [agent]; a fixed 33 percent when a sub description and facts are present (an arbitrary number in place of the real bound) [agent]; a one-line sub description with a more button (hides content behind a new control) [agent]; shortening the Atlantic text only (fixes one spec) [agent].
- Code: `c5652d4` (suite check).

## Open questions
