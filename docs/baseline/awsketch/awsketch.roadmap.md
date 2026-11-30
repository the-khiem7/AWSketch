---
baseline_schema: "3.0"
pack: "awsketch"
document: "roadmap"
status: "active"
updated: "2026-12-01"
code_ref: "c5652d4"
---

# awsketch - Roadmap

## Status

| Phase | Subject | Depends on | Status |
|---|---|---|---|
| AK-P1 | Repo scaffold | - | complete |
| AK-P2 | Icon index and layout | AK-P1 | complete |
| AK-P3 | Official icon package importer | AK-P2 | complete |
| AK-P4 | Page shell | AK-P1 | complete |
| AK-P5 | Renderer and validator | AK-P3, AK-P4 | complete |
| AK-P6 | Browser verification | AK-P5 | complete |
| AK-P7 | Skill instructions and references | AK-P5, AK-P6 | complete |
| AK-P8 | Install and smoke test | AK-P7 | complete |
| AK-P9 | UI Shell enhancement | AK-P4, AK-P5 | complete |
| AK-P10 | Records mode | AK-P9 | complete |
| AK-P11 | Validator and group type follow-ups | AK-P10 | complete |
| AK-P12 | Motion ignores reduced-motion | AK-P9 | complete |
| AK-P13 | Arrow ports, label hover and layout warnings | AK-P11, AK-P12 | complete |
| AK-P14 | No flow limit, plain arrows, snapped connectors | AK-P13 | complete |
| AK-P15 | One folder per diagram | AK-P7 | complete |
| AK-P16 | Labels and badges follow routed arrows | AK-P13 | complete |
| AK-P17 | Floating player and two chip views | AK-P9 | complete |
| AK-P18 | Shell regression suite and source layout | AK-P17 | complete |
| AK-P19 | Notes removed, chip text, Lucide icons | AK-P18 | complete |
| AK-P20 | Desktop player width and scrubber | AK-P19 | complete |
| AK-P21 | Phone flow list and player | AK-P19 | complete |
| AK-P22 | Fit mode and zoom | AK-P20, AK-P21 | complete |
| AK-P23 | Download and neutral arrows | AK-P22 | complete |
| AK-P26 | Edge-free Fit layout, mouse-sized controls, step tip, dots, intro under the title | AK-P22 | complete |
| AK-P24 | Panels from an element template in three presentations | AK-P23 | complete |
| AK-P27 | Step numbers per arrow | AK-P26 | complete |
| AK-P28 | Diagram title and description design | AK-P26 | complete |
| AK-P29 | Page footer with logo and repository link | AK-P26 | complete |
| AK-P33 | Header scrolls with the page, column split, hint removed | AK-P28 | complete |
| AK-P34 | Header AZ icon and panels round 3 on the board, then the build | AK-P24, AK-P28 | complete |
| AK-P30 | Scrubber as one coloured segment per flow | AK-P28, AK-P33 | complete |
| AK-P25 | UI animations and transitions | AK-P24, AK-P27, AK-P28, AK-P29, AK-P30, AK-P34 | planned |
| AK-P31 | Examples and README refresh | AK-P25 | planned |
| AK-P32 | Independent review of the shell rework branch | AK-P31 | planned |

## Next action

The header fix is complete (AK-D63, code `e455bb0`). The owner answered the panels questions on 2026-11-29 (AK-D64 to AK-D71); the research of article kinds that sit beside a diagram is in `.temp/panels-research/article-kinds.md` (local, untracked). Next: the coordinator briefs the orchestration plan for AK-P24, AK-P27, AK-P28 and AK-P29 to the owner and dispatches workers only after the owner approves it (AK-D71); the owner approved the plan and settled flow letters (AK-D72) and the board rules (AK-D73); wave 1 is done: step numbers per arrow are built (AK-P27, code `eeb759a`) and the panels round 2 (3 variants), title (5) and footer (5) board pages are published; the owner picked panels variant B (AK-D74), title layout C (AK-D75, presentation open in AK-Q16) and footer C (AK-D76), and named the AI-made tells to avoid (AK-D77); wave 2 is approved; the panels are built in all three presentations (AK-P24) and the footer is built (AK-P29, code `bf3d6da`); the owner picked title round 2 variant A, open columns, with an optional spec `facts` field for region and AZs (AK-D78, closes AK-Q16); the title is built (AK-P28, code `91edbca`) with the player caption bar removed (AK-D79); a `facts.services` override of the derived count is built (AK-D80, code `eb8e6d9`); the owner picked flow segments for the scrubber (AK-D81, closes AK-Q17) with Next stepping by arrow under All flows (AK-D88); the owner's feedback of 2026-11-30 on the Atlantic page added AK-P33 (header scrolls with the page, AK-D82; column split, AK-D83; hint removed, AK-D84) and AK-P34 (header AZ icon and panels round 3 on the board, AK-D86, with element icons from Lucide, AK-D85); the owner approved the order on 2026-11-30: AK-P33 and the AK-P34 board run in parallel, the owner picks, the AK-P34 build, then the scrubber (AK-P30), the animations (AK-P25, 3 variants, AK-D87), the examples and README refresh (AK-P31) and an independent review of the branch (AK-P32), stopping only at the board picks, the animation pick and the review report; AK-P33 is built (code `0cb95a6`); the scrubber (AK-P30) was built while the owner reviewed the boards (code `35077e9`); the owner picked on the AK-P34 boards on 2026-11-30 (AZ fact with the VPC icon, AK-D91; panels as grid or rail per panel, AK-D92), asked for the header descriptions to keep two text levels (AK-D90) and moved the work from Orca workers to the coordinator's own subagents (AK-D89); AK-P34 is built (code `a35fb8f`, `e86a749`); the owner kept the author's element order with a lead only for a paragraph written first (AK-D93, code `bac7937`); the beside list pressing another flow by itself is fixed (AK-D94, code `9ba542f`); the phone header is bounded by its description cut instead of 30 percent of the screen (AK-D95, code `c5652d4`); next is the animation board (AK-P25); the first-visit hint is taken up after the remaining phases (AK-D62). On 2026-11-30 the local `.temp/` folder was cleaned at the owner's request: it keeps only the suite baseline, the panels research and one Atlantic example, `.temp/agentic-atlantic/`, which is also the suite's Atlantic spec and is re-rendered after each change; the shot folders cited as evidence in earlier phases were removed. Work runs through Orca workers on branch `rework/shell` with an annotated `awsk/*` tag at each checkpoint. Still open from before: the `README.md` screenshots and their alt text still show the AK-P9 bar with Play and the phone drawer; the two sample specs carry layout warnings from AK-D28 (warnings for crowded or covered drawing) and could be re-laid; the AWS icon terms text is still unverified (AK-D7, public repo with redistributed icons).

## AK-P1: Phase 1 - Repo scaffold

- Deliver: empty folders `awsketch/{references,assets/icons,scripts}`.
- Status: complete.
- Evidence: the three folders exist under `awsketch/`.
- Acceptance: the three folders exist.

## AK-P2: Phase 2 - Icon index and layout

- Deliver: the icon library layout and `awsketch/assets/icons/index.json` shape (AK-D10, files nested by kind and category).
- Status: complete.
- Evidence: every index entry carries `name`, `kind`, `category`, `path`, `viewBox`, `size`; ids are `[a-z0-9-]` only.

## AK-P3: Phase 3 - Official icon package importer

- Deliver: `awsketch/scripts/sync_aws_icons.py <zip-or-folder>` that globs `**/*.svg`, classifies by `Arch_` / `Res_` / group filename, writes each as a standalone `<svg>` that opens in a browser (the renderer converts it to a `<symbol>` when inlining), and regenerates `index.json` and `awsketch/references/icon-catalog.md`.
- Acceptance: run against a real downloaded AWS Architecture Icons package; every icon file parses as XML; a second run adds 0 icons; the generic icons exist (`res-user`, `res-users`, `res-server`, `res-servers`, `res-internet`).
- Gate: the package folder naming is verified against the real download, not assumed.
- Status: complete.
- Evidence: package layout read from the real zip (`Architecture-Service-Icons_<date>/Arch_<Category>/<size>/Arch_<Name>_<size>.svg`, `Resource-Icons_<date>/Res_<Category>/Res_<Name>_48.svg`, `Architecture-Group-Icons_<date>/<Name>_32.svg`; no license file inside). `sync_aws_icons.py` took the 64px service, 48px resource (including the General-Icons Light set) and group icons: 781 icons (302 service, 466 resource, 13 group); every file parses as XML; a second run adds 0 and the id set is `[a-z0-9-]` only; no dangling `url(#...)` reference.
- Risk: the package layout and download URL change between AWS releases.
- Source: the AWS Architecture Icons page lists `Icon-package_07312026.<hash>.zip` on `d1.awsstatic.com` (observed 2026-10-26, release date inferred from the file name). The page states no redistribution terms; a third-party source says the zip link shows terms to accept before download. The owner accepted the terms and approved the download on 2026-10-26.

## AK-P4: Phase 4 - Page shell

- Deliver: `awsketch/assets/shell.html` - the page CSS, a Google Fonts `<link>` (AK-D5, fonts by link), header, chips container, sheet, hint, `#detail`, sections slot and the interaction script, with `{{placeholders}}` for generated parts.
- Acceptance: the shell has no `@font-face` block, and the flow-colour variables and per-flow rules are placeholders.
- Gate: the filled shell passes the Artifact page contract checks (title, tokens, dark mode, body background, 16px gutter).
- Status: complete.
- Evidence: a filled shell gives a 116KB page; every contract check passed (non-empty title, viewport meta, `:root` tokens, guarded dark-mode media query, `[data-theme="dark"]` override, body background, 16px gutter, sheet scrolls horizontally, only Google Fonts hosts, no external script, no leftover placeholder).
- Placeholders: `{{title}}`, `{{intro}}`, `{{flow_vars}}`, `{{flow_rules}}`, `{{chips}}`, `{{svg}}`, `{{hint}}`, `{{sections}}`, `{{detail_map}}`.
- Risk: the Google Fonts link was not fetched.

## AK-P5: Phase 5 - Renderer and validator

- Deliver: `awsketch/scripts/render.py` with `render <spec> -o <html>`, `--check`, `--list-icons`; builders for groups, pools, nodes, edges, labels, badges, trunks, connectors, texts, the `D` map, chips and sections; validator per [awsketch.sourcecode.md](awsketch.sourcecode.md).
- Acceptance: a negative spec with an unknown icon, a diagonal edge segment and two overlapping nodes yields exactly 3 errors and a non-zero exit.
- Gate: stdlib only; `uv run` with no `--with` flags.
- Status: complete.
- Evidence: the negative spec yields exactly 3 errors and exit 1; a small valid spec renders with 0 warnings, exit 0, a well-formed SVG, no unfilled slot, only the used icons inlined, and escaped title and detail text; `uv run` ran it with no `--with` flags.

## AK-P6: Phase 6 - Browser verification

- Deliver: a rendered multi-group sample page checked in a browser; non-clickable layer boxes in the renderer for a box that only holds nodes.
- Acceptance: `render.py --check` reports 0 errors; a 1280px full-page screenshot shows the groups, icons, chips and panel; clicking chip 3 leaves only the third flow at opacity 1; clicking a node and pressing Enter on a focused node fill `#detail`; at 390px the page has no horizontal scroll and the sheet scrolls internally.
- Status: complete.
- Evidence: `render.py --check` gives 0 errors; in headless Chrome pressing chip 3 gives the third flow opacity 1 and the others 0.1, clicking a node and pressing Enter on a focused node fill `#detail`, and inside a 390px frame the page width is 375 while the sheet (1100 wide) scrolls inside its 341px box.
- Revisions: the shell's dim rule was after the per-flow highlight rules and won at equal specificity, so it moved before them; the renderer gained non-clickable layer boxes.
- Risk: only headless Chrome was used, because the Playwright tool blocks `file:` and localhost URLs; the 390px check ran in a 390px frame, not a 390px window, because headless Chrome's smallest window is about 500px; the offline fallback font look was not compared.

## AK-P7: Phase 7 - Skill instructions and references

- Deliver: `awsketch/SKILL.md` (triggers, 7-step procedure: gather, icons, lay out, write spec, render, look, publish; pitfalls); `awsketch/references/spec-format.md`; `awsketch/references/layout-rules.md`; `awsketch/references/icon-catalog.md`; repo `README.md` with install steps and the icon-terms note (AK-D7, public repo with redistributed icons, terms text still unverified).
- Acceptance: every spec field the renderer accepts is documented; ASCII hyphen only; no hard-wrapped paragraphs.
- Status: complete.
- Evidence: every field name `render.py` reads from a spec appears in `spec-format.md` (grep; the only unmatched name, `path`, is an icon index field); the minimal example in `spec-format.md` renders with 0 errors and 0 warnings; no en or em dash in the four files; no multi-line prose paragraph outside the YAML frontmatter.
- Risk: no agent has yet followed `SKILL.md` end to end; the README install steps are exercised in AK-P8.

## AK-P8: Phase 8 - Install and smoke test

- Deliver: directory junction `.claude/skills/awsketch` -> `awsketch/` at the repo root (AK-D8, repo-scoped junction install), created with `New-Item -ItemType Junction`.
- Acceptance: the skill appears in the skill list when Claude Code runs inside this repo; given "3-tier web app: ALB, ECS, RDS, S3", it produces a spec that passes `--check` and an HTML page whose screenshot shows no collisions.
- Status: complete.
- Evidence: junction `.claude/skills/awsketch` created with `New-Item -ItemType Junction` (no elevation), LinkType Junction, target `awsketch/`, and `SKILL.md` reads through it; the three-tier spec (users, ALB, ECS, RDS, S3, CloudWatch; three flows), written by following `SKILL.md`, passes `--check` with 0 errors and 0 warnings when run through the junction path; the first 1280px screenshot showed one flow crossing two node labels, fixed by rerouting it to the hit box edges and by a new layout rule (AK-D12, vertical flows use the box edge); the second screenshot shows no collisions.
- Evidence: after `/reload-skills` in this repo the skill list grew from 107 to 108 and `awsketch` appears in it with its description (2026-10-26).
- Risk: the junction is machine-local and must not be committed.

## AK-P9: Phase 9 - UI Shell enhancement

- Deliver: the shell layout approved in AK-D13: desktop overview-first timeline with flow chips, Back / Play / Next around the flow caption, scrubber on the bar edge, spotlight and neighbourhood animation, packets with one Pause switch, tooltips, Note / Night / vertical-rail switches on the left edge; phone bottom drawer. `render.py` emits `data-from` / `data-to` per flow path (AK-D14).
- Acceptance: validator still passes; the sample spec renders with every flow path carrying `data-from` / `data-to`; no page errors at 1280 and 390; desktop and phone layouts match AK-D13; axe reports no serious violation; every control reachable by keyboard with visible focus; reduced motion stops dashes and packets (last clause reversed by AK-D23, see AK-P12).
- Gate: AK-Q3 answered before the step order is called correct; closed by AK-D15 (optional spec `from` / `to`).
- Status: complete.
- Evidence: `render.py --check` on the 48-component sample gives 0 errors and 0 warnings; 31 of 31 flow paths carry `data-from` / `data-to`, 3 ends named by the ECS cluster boundary; an edge `to` naming an unknown id fails with exit 1; in Chrome at 1280 (light and dark) and at 390 with touch emulation there are no page errors; axe-core 4.10.2 reports no violations on load, with the card open, and at 390; Pay flow arrow 2 reads "Payment webhook queue to Payment confirmer"; clicking the pressed chip returns the scrubber to 0; a note is placed and kept. `SKILL.md`, `README.md`, `spec-format.md` and `layout-rules.md` describe the new shell.
- Risk: specs without `from` / `to` still name the node an arrow touches (AK-D15); on a phone the diagram stays a 1100px sheet panned sideways; no screen reader was run, only axe.

## AK-P10: Phase 10 - Records mode

- Deliver: `references/records.md` and `scripts/records.py` (records kept beside a spec drawn from other documents, AK-D16, with lint, AK-D18); `render.py` warning for missing flow captions and the caption rule in `spec-format.md` (AK-D17); `SKILL.md` procedure step 8 and a Records mode section; `README.md` rows and usage.
- Acceptance: the first records-mode diagram (a 26-node platform diagram) converts from its baseline pack to a record set with `lint` and `check` at 0 findings; a broken copy is caught by `lint` and refused by `stamp`; `init` writes both files and never overwrites; the two sample specs give no caption warning.
- Status: complete.
- Evidence: on the converted record set (71 routes, 32 source files, 2 watched folders) `lint` gives 0 findings and `check` exits 0 after `stamp`; on a copy with a renamed node, a wrong anchor and a duplicate identifier `lint` gives 5 findings and `stamp` refuses; `init` on a copy of `examples/platform-on-aws.json` wrote both files, a second `init` refused, `next-id` gave `PLT-D1`; `render.py --check` on both sample specs shows no caption warning; the moved page walked all 24 arrows of 6 flows with every chip caption and no page error in Edge.
- Risk: drift findings say a source changed, not whether the diagram must change; a source edit that does not touch a routed section or add an entry is not reported; the Source map and routes are maintained by hand.

## AK-P11: Phase 11 - Validator and group type follow-ups

- Deliver: `ecs` group type (AK-D20); group title overflow warning (AK-D21); ASCII-only dash check in `render.py` (AK-D22); `spec-format.md`, `layout-rules.md` and `sourcecode` updated.
- Acceptance: a spec with a narrowed group and an en dash in its title gets both warnings; the two sample specs gain no new warning; the first records-mode diagram renders with its cluster as `ecs` and 0 warnings; `render.py` holds no non-ASCII character.
- Status: complete.
- Evidence: the negative spec gave `group 'Private app': title and subtitle are wider than w=120` and the dash warning; `examples/platform-on-aws.json` kept its 2 earlier label warnings and `diagrams/ecommerce-on-aws.json` stayed at 0; the records-mode diagram first warned on its cluster title, then rendered with 0 warnings after the cluster became `ecs` with a shorter title, and the screenshot at 1280 showed the solid orange frame with the ECS icon and the title inside it; a scan of `render.py` found 0 non-ASCII characters.
- Risk: the width estimate is per character, so a title of wide glyphs can still overflow without a warning.

## AK-P12: Phase 12 - Motion ignores reduced-motion

- Deliver: `assets/shell.html` without the `prefers-reduced-motion` media block and the `RM` flag (AK-D23); `awsketch.sourcecode.md` motion row updated.
- Acceptance: with `prefers-reduced-motion: reduce` emulated, a pressed flow still carries the `march` animation and packets, and `#motion` is visible; no `RM` or `reduced-motion` text left in the shell or in a rendered page.
- Status: complete.
- Evidence: two sample specs and two Atlantic diagrams re-rendered with 0 occurrences of `reduced-motion` or `RM`; in Chrome under Playwright with `reducedMotion: reduce`, pressing chip 4 of a 4-flow diagram gave `.flow.on` animation `march`, 6 packets, `#motion` display `flex` and not hidden, 0 console errors.
- Risk: not run on a Windows machine with "Animation effects" off, only emulated; keyboard and axe checks of AK-P9 were not repeated.

## AK-P13: Phase 13 - Arrow ports, label hover and layout warnings

- Deliver: `route()`, `nudge_off_titles()`, `dash_fit()`, `owner()` and `layout_warnings()` in `render.py` (AK-D24 ports, AK-D25 dash fit, AK-D27 label ownership, AK-D28 warnings); `assets/shell.html` with `.flbox` label boxes, `fitLabels()`, linked labels in `nbOn()`, no `#nbtip`, and `march` from 0 (AK-D26); `layout-rules.md` and `spec-format.md` updated.
- Acceptance: the 35-node Atlantic diagram renders with 0 warnings and passes the owner's review; every dashed line has a dash at both ends; hovering a node keeps its arrows' labels; `render.py` stays ASCII-only.
- Status: complete.
- Evidence: the Atlantic combined diagram (35 nodes, 34 edges) renders with 0 warnings after four review rounds approved by the owner on 2026-11-05; in Chrome all 7 dashed lines put the back of the arrowhead 2.9 to 4.9 into a dash of about 7; hovering AWS IoT Core left exactly its 3 labels and badges 2 and 3 visible, with no `#nbtip` element; the "ECS cluster" title ends at x 1049.9 and the nudged arrow enters at 1054.4; `render.py` holds 0 non-ASCII bytes. The sample specs gained warnings: `awsketch/examples/platform-on-aws.json` 6 (2 earlier label warnings plus 4 new), `diagrams/ecommerce-on-aws.json` 2.
- Risk: label and title widths are estimates per character; `fitLabels()` runs only in a browser, so a screenshot tool without fonts sizes boxes from the fallback font; hub alignment checks one column only.

## AK-P14: Phase 14 - No flow limit, plain arrows, snapped connectors

- Deliver: `MAX_FLOWS` removed, `flow` optional on edges with `m-plain` markers, and `snap_connector()` in `render.py` (AK-D29 no flow limit, AK-D30 plain arrows, AK-D31 snapped connector ends); `spec-format.md`, `layout-rules.md`, `SKILL.md`, the sourcecode validator table and the introduction page anatomy updated.
- Acceptance: a spec with 8 flows renders with 8 numbered chips and 0 errors; an edge with no `flow` renders as a grey plain arrow and is absent from the chips; a connector written between two hit boxes ends on the icon edges; the two sample specs keep 6 and 0 warnings; `render.py` stays ASCII-only.
- Status: complete.
- Evidence: a test spec with 8 flows gave 9 chip buttons (All plus 8) and exit 0; its two edges with no `flow` gave two `class="plain"` paths with `m-plain` markers, one dashed with both ends; its connector from a 130-wide box at x 40 to one at x 340 gave x1 127 and x2 383, the icon edges, and a vertical connector ended on an icon top at y 334; `awsketch/examples/platform-on-aws.json` stayed at 6 warnings and `diagrams/ecommerce-on-aws.json` at 0; the six Atlantic record sets render with 0 errors and the combined one with 0 warnings and connector ends at 547, 651, 695, 823, 871 and 1908; a scan of `render.py` found 0 non-ASCII bytes; in Chrome under Playwright the 8-flow page showed 8 flow chips, and its 2 plain arrows kept opacity 1 on load, with chip 8 pressed, on the first walk step and while hovering a node.
- Risk: a plain arrow is not highlighted on hover and is not walked, by design; past ten flows the chip row only scrolls sideways; the phone drawer was not checked with more than six chips.

## AK-P15: Phase 15 - One folder per diagram

- Deliver: `SKILL.md` steps 4 and 5 and the `README.md` Use section write and render `diagrams/<slug>/<slug>.json` and `.html` (AK-D32).
- Acceptance: no `diagrams/<slug>.json` or `diagrams/<slug>.html` path is left in `SKILL.md` or `README.md`; the repo's own sample sits in `diagrams/ecommerce-on-aws/`.
- Status: complete.
- Evidence: a search of `SKILL.md` and `README.md` for `diagrams/<slug>.` finds nothing; three diagrams of another repository and the sample `ecommerce-on-aws` were rendered into `diagrams/<slug>/` with the unchanged `render.py`, the sample with 0 warnings.
- Risk: `/diagrams/` is excluded in `.git/info/exclude`, so the moved sample is local to this machine and the move is not part of any commit.

## AK-P16: Phase 16 - Labels and badges follow routed arrows

- Deliver: `attach()` in place of `owner()` in `render.py`, and two layout warnings, a label on an arrow line and a badge off its arrow (AK-D37, labels and badges left behind by routing); `layout-rules.md` Flows, `spec-format.md` Validation and the sourcecode renderer rules and validator table updated.
- Acceptance: on the GitLab OIDC diagrams `02-public-jwks` and `03-s3-copy`, with their specs unchanged, each request label sits above its line, each reply label below its line, and each badge on its own line; the two sample specs gain no warning; `render.py` stays ASCII-only.
- Status: complete.
- Evidence: the two GitLab OIDC diagrams render with 0 warnings, and in headless Chrome at 1600px the orange and pink lines at y 456 and 476 carry their own badges and labels, where before the badges sat at 466 and 500 and the labels at 458 and 516; `diagrams/ecommerce-on-aws/ecommerce-on-aws.json` stays at 0 warnings with unchanged label and badge output; `awsketch/examples/platform-on-aws.json` stays at 6 warnings after its "HTTPS" label moved to x 596 with anchor end and its "published APIs" label to x 152, the two labels the new check found on a line; its "LLM calls" label and badge 3 moved onto their line; `render.py` holds 0 non-ASCII bytes.
- Risk: label widths are still estimated at 6.6 per character, so the line check can miss or over-report by a few units; a badge is moved across its segment only, so a segment shortened past the badge is caught by the off-arrow warning, not fixed; `/awsketch/examples/` is excluded in `.git/info/exclude`, so the two example label moves are local to this machine.

## AK-P17: Phase 17 - Floating player and two chip views

- Deliver: `assets/shell.html` with the floating player, the slim chip bar with its tools and the committed vertical rail as a second view (AK-D38, AK-D39); `examples/ecommerce-on-aws/ecommerce-on-aws.html` re-rendered from it; `SKILL.md` motion pitfall and `layout-rules.md` Chip row updated.
- Acceptance: the shell re-renders the example with the same page the owner reviewed; no page error at 1440x900, 1100x800, 1280x600 and 390x800; Back, Next, Pause, Night and the view switch work; the rail matches the committed layout.
- Status: complete.
- Evidence: the shell was rebuilt from the reviewed example by putting each `{{slot}}` back where `render.py` had filled it in the committed page; a re-render differed from the reviewed page only in the indentation of five chip lines. In Edge under Playwright: at 1440x900 and 1100x800 the slim bar is 1064 wide with no sideways scroll and the player sits at y 820 to 884; in the rail view the switch is at (16, 16), the chips at y 276 to 644 and Note, Pause, Night at y 736 to 884; Pause sets `body.still`; the switch returns to the slim bar; the Tab order is All, 1 to 6, switch, Note, Pause, Night; at 390 the page has no sideways scroll and the chip bar is 366 wide; Night with the rail was checked on a screenshot; 0 page errors.
- Risk: below about 650px of height the rail chips overlap Note; no touch device or screen reader was used; the `README.md` screenshots are out of date.

## AK-P18: Phase 18 - Shell regression suite and source layout

- Deliver: `tests/` at the repository root with a Playwright suite run by `uv run --with playwright` (AK-D51), rendering `examples/ecommerce-on-aws/`, a committed test spec with plain arrows, and the 9-flow Atlantic spec read in place from its own repository when present, never copied here; one scenario per shell feature: chips, Back / Next / scrubber, hover neighbourhood, card with Tab and Escape, Pause, Night, rail at the left edge, phone at 390. Then the script rewritten one statement per line in its own commit (AK-D59), then `assets/shell.html` cut into feature sections with read/write headers and a reason comment on every guard line, kept as one file.
- Acceptance: the suite passes on the current shell first; after the layout change and any reformatting the suite still passes, every sample page shows pixel-identical screenshots at 1440x900 and 390x800, and with no layout change every sample page renders byte-identical to the page from the current shell; 0 page errors, no sideways scroll.
- Status: complete.
- Evidence: `tests/shell_suite.py` (11 scenarios, 3 specs, 8 screenshot states per spec) gave 32 passed, 0 failed, 1 skipped on the unchanged shell with the Atlantic spec set through `AWSK_ATLANTIC_SPEC` (no default path, the repository is public) and 21 passed with it unset; the skip is `plain` on the ecommerce spec. Two `--baseline-compare` runs gave 24 of 24 shots the same. The script went from 129 to 424 lines, equal to the old shell after removing whitespace; the section headers, 37 guard reasons and read/write lines left the file equal after removing comments and whitespace; after each step the suite gave 32 passed and every shot matched the baseline. Commits `0b1409a`, `fa8e7dd` and `927611a`, tags `awsk/t1-suite`, `awsk/t3-reformat`, `awsk/p18-done`.
- Revisions: the suite asserts the shell as it behaves where the brief differed: `#cap` keeps the flow caption and `#hop` carries the step text, pressing the pressed chip keeps it pressed, Tab in the card stays on its close button, and the rail-view player is centred right of the 88px rail. Screenshots needed software raster flags, blocked font requests, pinned packets and a double capture to be stable; without them glyph and icon edges differed by 10 to 70 pixels between runs.
- Risk: only Edge (Chromium) runs the suite; `examples/ecommerce-on-aws/ecommerce-on-aws.html` is not re-rendered from the new shell yet.

## AK-P19: Phase 19 - Notes removed, chip text, Lucide icons

- Deliver: Notes removed (AK-D40); no dot between chip number and name (AK-D41); a Lucide sprite with its licence notices for every control (AK-D42); `SKILL.md`, `layout-rules.md` and `sourcecode` updated.
- Acceptance: no `#nt`, `.note`, `nform`, `awsk-notes` or `pin` left in the shell or a rendered page; no Unicode control glyph left; the suite passes with the note scenario removed.
- Status: complete.
- Evidence: the shell and a rendered ecommerce page hold none of `#nt`, `nform`, `.note`, `awsk-notes`, `pin` or the old glyph entities `&#8645;`, `&#10074;`, `&#9790;`, `&#9998;`; the sprite holds the 7 symbols the shell uses (`list`, `pause`, `play`, `moon-star`, `x`, `chevron-left`, `chevron-right`) with the Lucide `LICENSE` text once in a comment above it; button sizes unchanged at 1440x900 and 390x800; the suite (now with an `icons` scenario and without `notes`) gave 32 passed, 0 failed, 1 skipped; the screenshot compare before each baseline rewrite differed only in the chip bar, the player buttons, the rail tool stack and the card close button. Commits `3c7a024`, `786bb4e`, `40efe5d`, tags `awsk/t5a-notes`, `awsk/p19-done`.
- Revisions: the diagram rule became `.sheet>svg`, because `.sheet svg` also gave the card close icon `min-width:1100px` once the card held an `<svg>`.
- Risk: notes stored by readers of earlier pages stay in their browser storage, unread; `awsketch/examples/platform-on-aws.html` (local, outside git) still holds the Notes code until re-rendered.

## AK-P20: Phase 20 - Desktop player width and scrubber

- Deliver: the caption-length width rule (AK-D43); step counter, per-arrow ticks and Left / Right keys (AK-D44).
- Acceptance: on the Atlantic page the intro widens the player and a 2-line flow caption returns it to 980px, at 1440 and 1100 wide; ticks match the arrow count of the pressed flow; the owner reviews whether a first-visit hint is still needed.
- Status: complete; the owner reviewed it on 2026-11-29 and asked for AK-P26; the review of a first-visit hint is deferred until the remaining phases are done (AK-D62).
- Evidence: on the Atlantic page the player measures 1408px at 1440x900 and 1068px at 1100x800 with the 7-line intro (counted at the 980px reference), flow 1's caption is 5 lines and keeps it wide, and the `width` scenario returns it to 980 for a short flow caption with no oscillation over 10 frames; the ecommerce page stays at 980 content (2 lines). A 2x shot shows `3 / 6` and six ticks under the thumb positions at step 3 of flow 1; the Atlantic page shows `0 / 47` at load. Suite 44 passed, 0 failed, 1 skipped with the new `width`, `counter`, `ticks` and `keys` scenarios. Commit `dcf2ae3`, tag `awsk/p20-done`.
- Revisions: the scrubber thumb and track are drawn by CSS with a 16px thumb, because the browser's own thumb width is unknown and the ticks must sit under its centre; the lines are counted in a hidden clone at 980px, because counting at the current width would drop below 5 once the player widens and flip it back.
- Risk: the CSS thumb was checked in Edge only.

## AK-P21: Phase 21 - Phone flow list and player

- Deliver: the flow button and its list below it, the freed tool row (AK-D45); the caption on its own row above Back, the scrubber with its counter and Next (AK-D54).
- Acceptance: at 390 the list shows All and 9 named flows of the Atlantic page, opens below the button, never covers the player, closes on a pick, outside tap and Escape; every tool fits the row.
- Status: complete; the owner reviewed it on 2026-11-29 and asked for AK-P26, which drops the counter column from the phone row.
- Evidence: at 390x800 on the Atlantic page the button measures 265x40, the open list 364x490 with 10 rows (All and 9 flows, each with number, name and a dot in the flow colour) and its bottom at 649, above the player top at 691.6; Pause and Night are 36x36 inside the tool row, Back and Next 36x36, and the counter shows beside the scrubber. The new `phonelist` scenario covers pick, Escape, outside tap, second tap, Enter and Tab, Tab out and the button hidden on a wide screen. Before the baseline rewrite every desktop shot compared the same and only the 390x800 shots differed. Suite 47 passed, 0 failed, 1 skipped. Commit `4ee5571`, tag `awsk/p21-done`.
- Revisions: the chips themselves are the list rows, so a pick runs the one press handler used on wide screens; the All row uses the label font, because the monospace `All` in the 32px number column read as `All  flows`.
- Risk: checked in Edge under Playwright only, not on a touch device; the open list is not in the screenshot baseline.

## AK-P22: Phase 22 - Fit mode and zoom

- Deliver: Fit, zoom in, zoom out and a zoom level (AK-D46); `#railbtn` and the separate rail view removed; on a phone Fit to the screen width with pinch and the zoom buttons (AK-D55).
- Acceptance: at 1440x900 and 1280x600 Fit shows the whole Atlantic diagram with no scroll and the rail at the left edge; the card opens next to its node at any zoom; the walk runs in Fit; leaving Fit restores the page.
- Status: complete; the owner reviewed the Fit layout on 2026-11-29 and asked for AK-P26, which replaces the rail plus top tool row.
- Evidence: on the Atlantic page Fit shows the whole diagram at 29 percent at 1440x900 (svg 616x686, tools row y 12-56, rail chips 64-576, player 764-884) and at 16 percent at 1280x600, with no scroll; zoom steps by 1.25 around the view centre and the level button returns to the whole diagram; at 49 percent a walk of flow 2 keeps the current arrow on screen and a card opens next to its node inside the view; at 390x800 the svg is 363.8 wide in a 364 sheet and the zoom group ends at 680 above the player top at 692. The new `fit` scenario replaces `rail`. Before the baseline rewrite the shots differed only inside the chip bar, where the Fit button replaced the rail switch. Suite 47 passed, 0 failed, 1 skipped; the baseline compare is all same. Commit `1efceee`, tag `awsk/p22-done`.
- Revisions: Fit is not stored across reloads, the zoom group shows only in Fit, the wide tools sit in a row at the top-left above the rail chips (which shrink down to 28px high when 10 do not fit), on a phone the zoom group floats above the player, and Escape leaves Fit after the list, card and walk; these placements are the agent's and the owner reviews them at the design board gate.
- Risk: at 1280x600 the Atlantic diagram fits at 16 percent and its labels need zoom to read; pinch and touch were not tried on a device; the worker saw one `counter` timeout on the Atlantic page that did not recur in four runs.

## AK-P23: Phase 23 - Download and neutral arrows

- Deliver: Download as SVG, PNG and WebP of the picture as shown, and the Neutral switch (AK-D47); a pressed flow kept highlighted in the picture (AK-D53); Neutral greying the drawing only, off on every load (AK-D58); export fonts fetched at the first export (AK-D48) and kept in Cache Storage (AK-D57).
- Acceptance: each format opens in a browser and an image viewer with Plex labels; a second export makes no font request; offline export completes with the system font; Neutral and Night are visible in the picture.
- Status: complete; opening the files in an image viewer outside the browser was not done.
- Evidence: on the Atlantic page the exports are 4260x4740 (2x the 2130x2370 viewBox): SVG 323,150 bytes with 81,072 bytes of embedded Plex (Sans 400 to 700 and Mono 500 as 2 rules, because Google serves one variable file per family), PNG 1,855,339, WebP 885,002, PNG with flow 2 pressed 1,712,506 with the other flows dimmed, Night PNG 10,113,145, Neutral PNG 1,852,384 with grey arrows. Font requests: 3 at the first export (stylesheet and 2 files), 0 at the second, 0 after a reload; an offline fresh context completes with the system font, and with Cache Storage removed the fonts stay in memory. New `download` and `neutral` scenarios; before the baseline rewrite the shots differed only inside the chip bar, or in Fit inside the tool row and zoom group. Suite 53 passed, 0 failed, 1 skipped; the baseline compare is all same. Commit `d06b20c`, tag `awsk/p23-done`.
- Revisions: the picture is a clone of the drawing with the computed page styles written in as inline styles, so it carries no stylesheet; the file name is the title slug plus the pressed flow's id; Download and Neutral sit after Night in the tool row, which moves the Fit zoom group to 280px.
- Risk: Safari has no WebP encoder for a canvas, so the WebP choice is hidden where unsupported; Firefox and a published Artifact page were not tested, and an Artifact's content security policy may block the font fetch, which then falls back to the system font; the Night PNG is about 5 times the light PNG because its gradient background compresses poorly.

## AK-P26: Phase 26 - Edge-free Fit layout, mouse-sized controls, step tip, dots, intro under the title

- Deliver: the owner's feedback 1 to 6 of 2026-11-29 (AK-D61) in `assets/shell.html`: wide-screen controls of 32px with 16px icons; Fit with a sheet that spans the viewport and floating controls in its padding (chips left, tools and zoom group right, nothing on top, Download menu to the left); `#ctr` removed and the step shown in the tip `#stip` and `aria-valuetext`; 6px round dots instead of ticks; the intro under the title in a sticky header that hides on scroll down and, after AK-D63, returns only at the top of the page, with the player showing only step captions. The suite scenarios `fit`, `counter`, `ticks`, `width`, `phone`, `download` changed and `header` is new; the wording of `awsketch/SKILL.md` and `references/layout-rules.md` follows.
- Acceptance: in Fit at 1440x900 and 1280x600 the sheet reaches the viewport edges within the gap; the left chips, the right column, the player and the diagram do not overlap; nothing sits along the top; every wide control is under 40px; no fixed counter; dots are round, 6px, one per arrow in its flow colour; the intro is under the title and not in the player; the header hides after a scroll down and shows only when the page is back at its top (AK-D63); no page error and no sideways scroll at 1440x900, 1100x800 and 390x800.
- Status: complete; the owner has not yet reviewed the result on screen.
- Evidence: Atlantic page in Fit at 1440x900: sheet 4,4 1432x892, left chip column 12,12 32x374, right column 1380,12 36x306 (every control 32x32, the level button 36x32), player 219,826 1002x54, diagram 352.6,13.1 718.9x799.9 at 34 percent; at 1280x600 the same columns and the diagram at 21 percent (449.2x499.8). Suite 56 passed, 0 failed, 1 skipped (`plain` on ecommerce) on all three specs. Baseline compare before the rewrite: 24 of 24 shots differed (Fit shots by 525,006 pixels on ecommerce, 355,356 on plain-arrows and 586,628 on Atlantic, all within x 4-1439 y 4-899; every other shot changed height because the header grew and the player shrank); after `--baseline-write` the compare is all same. Shots in `.temp/shots-t10a/`.
- Revisions: the phone flow list is `box-sizing:border-box` so its cap ends at the player (it ended 2px under it once the header became sticky); the `width` scenario reads the load player as the short one-line player.
- Risk: checked in Edge under Playwright only; the sticky header on a phone moves the chip bar when it shows, and the 2-line intro cut was removed by AK-D63; the tip does not show on a touch tap alone.
## AK-P24: Phase 24 - Panels as tabs and accordion

- Deliver: round 2 of the panels page on the frontdoor board, built from the element template (AK-D64) in the three presentations - tabs below the diagram, a continuous list with a table of contents, and a panel list beside the diagram at 1:3 with a draggable divider (AK-D65) - for desktop and phone; then the chosen design in the shell and renderer, with the architecture explanation as the default first panel (AK-D67) and no `sections` compatibility path (AK-D66).
- Acceptance: the owner picks from the board before code; every presentation works at 1440x900 and 390x800; the round-1 variants and fixed panel kinds were rejected (AK-D64).
- Status: complete (code `e742878` tabs and story, `e3e70ca` beside); the owner picked variant B (AK-D74) and has not yet reviewed the built panels on screen.
- Evidence: tabs and story: suite 71 passed, 0 failed, 1 skipped (scenarios `panels`, `captions`, `check`, `phonepanels`), baseline differences only from the top of the panels down. Beside: suite 76 passed, 0 failed, 5 skipped (new `beside`, `phonebeside`, `records`; they skip on specs with no beside panel, and `records` runs on the first spec only), baseline differences only on the e-commerce page, which gained a beside panel; shots `.temp/w5a/`, `.temp/w5b/`.
- Agent choices [agent]: Fit hides the beside list, divider and phone launcher; the divider width is remembered per page; a step-paired item is allowed only in a beside panel; `records.py` routes `panel:<id or title>` and reports an old `section:` route as a finding naming the fix.
- Risk: the e-commerce Architecture explained text rests on the spec alone and one rejected option in it is inferred from a node card; commit `e742878` carries `!` without a `BREAKING CHANGE:` line (the removal of `sections` is the breaking change).

## AK-P27: Phase 27 - Step numbers per arrow

- Deliver: each arrow carries its own step number and a flow is walked arrow by arrow (AK-D68); flows are labelled A, B, C and arrows A1, A2, A3 (AK-D72).
- Acceptance: the owner reviews it on screen; the suite passes.
- Status: complete (code `eeb759a`); the owner has not yet reviewed it on screen.
- Evidence: suite 59 passed, 0 failed, 1 skipped on three specs (new `labels` scenario); the baseline compare differed in 23 of 24 shots and a re-shoot with chip letters, badges, caption and tip hidden was 0 px on all 24, so the baseline was rewritten; `render.py --check` warnings unchanged per spec; shots `.temp/w4/` (flow B, step B2, 1440x900 and 390x800).
- Risk: a longer label widens its badge and can overlap a neighbour (now warned by `--check`); the README screenshot alt texts still say numbered flows.

## AK-P28: Phase 28 - Diagram title and description design

- Deliver: a new page on the frontdoor board with 5 variants of the diagram title and description shown with researched visual treatment instead of plain text (AK-D70), desktop and phone; then the chosen one in the shell.
- Acceptance: the owner picks from the board before code.
- Status: complete (code `91edbca`); the owner picked round 1 layout C (AK-D75) and round 2 variant A, open columns, with an optional `facts` spec field (AK-D78), and has not yet reviewed the built header on screen; the player caption bar was removed in the same build (AK-D79).
- Evidence: suite 82 passed, 0 failed, 5 skipped on three specs (`header` rewritten, new `title`, `check` extended); header height at 1440x900 179.7 px (20 percent) for a short or an 84-character title, at 390x800 225.8 px (28.2 percent) short and 236.6 px (29.6 percent) long; baseline compare before the rewrite: Fit shots differed only at the caption bar, other shots in the header and what its height moved; after the rewrite clean; `render.py --check` clean on all specs; shots `.temp/w8/`.
- Agent choices [agent]: the services count merges resource icons into the longest service whose name begins theirs and VPC features into Amazon Virtual Private Cloud, leaving group and general icons out (e-commerce counts 28); the sub description is a separate optional `subintro` field rather than a split of `intro`; a main description over 220 characters steps down to body size; on a phone the intro clamps to 4 lines and the subintro to 2, each opening on a tap when cut; the e-commerce sample states `azs` 2 and no region, because its spec names none.
- Risk: an icon named unlike its service counts as its own service; the phone header with a long title is just under the 30 percent target.

## AK-P29: Phase 29 - Page footer with logo and repository link

- Deliver: a new page on the frontdoor board with 5 variants of a footer with the awsketch logo on the left and the GitHub repository link on the right (AK-D70), desktop and phone; then the chosen one in the shell.
- Acceptance: the owner picks from the board before code.
- Status: complete (code `bf3d6da`); the owner picked variant C, a centred typographic signature with no drawn logo and the link fixed to the owner's repository (AK-D76), and has not yet reviewed the built footer on screen.
- Evidence: suite 79 passed, 0 failed, 5 skipped on three specs (new `footer` scenario); baseline compare before the rewrite differed only at the page end (footer text at x 640-799, page height e-commerce 2568 to 2682, plain-arrows 1179 to 1293, Atlantic 3360 to 3474 at 1440 wide; e-commerce 3706 to 3816 at 390x800) plus 3 pixels of one colour level at the phone chip bar corners, Fit shots identical; after the rewrite the compare is clean; shots `.temp/w7/`.
- Agent choices [agent]: the footer is the last child of the page, so the player room (the page's bottom padding) lies below it; a phone page with a beside panel keeps 40px more room under the footer for the floating `Panels` launcher; the link is the last Tab stop, its underline draws on hover and focus.
- Risk: one full suite run had a click timeout in the `errors` scenario on a different spec each re-run, which passed on re-run and in the final run; the README lists no page parts, so it does not mention the footer.

## AK-P30: Phase 30 - Scrubber as one coloured segment per flow

- Deliver: the scrubber of AK-D81 in the shell: one segment per flow in flow order, as long as its arrow count; the segment holding the thumb thick, full colour up to the thumb and tinted after it; per-arrow step marks in a pressed flow, and under All flows only inside the current segment when each step has 9px or more; Back, Next, the arrow keys, the tip and the 44px phone tap target kept; under All flows each step is one arrow (AK-D88).
- Acceptance: the suite passes with the dot scenarios rewritten for segments; the baseline differs only in the player track; at 390 wide no sideways scroll.
- Status: complete (code `35077e9`, tag `awsk/p30-scrubber`); the owner has not yet reviewed it on screen.
- Evidence: suite 82 passed, 0 failed, 5 skipped on three specs (`ticks` replaced by `segs`); baseline compare before the rewrite differed only inside the player track (y 871-880 at 1440, y 760-769 at 390), clean after; at 390 wide the Atlantic page gives 5.45px per step (47 steps over 256px) and the e-commerce page 8.26px, so neither shows step marks under All flows; shots `.temp/w14/`.
- Agent choices [agent]: the first segment runs from step 0 to half a step past its last arrow and the last ends at the final step, as in the board render, so only the middle segments are exactly proportional; walked segments stay thin in full colour; the dark-theme tint mix is unchanged because it stays visible.
- Risk: the `errors` scenario failed 4 times in a row on the e-commerce page, then passed 8 of 8 re-runs and also passes on the previous shell, and one chip press at 1100 and 1280 wide once showed another flow; a flaky chip click is suspected, not proven, and is left for the branch review (AK-P32).

## AK-P33: Phase 33 - Header scrolls with the page, column split, hint removed

- Deliver: the header as a plain part of the page with only the chip bar stuck at the top (AK-D82), the hide-and-return script and `--hh` removed; the 50/50 and 40/60 column split with a full-width description (AK-D83); the hint line and spec field removed with a `--check` warning for an old `hint` (AK-D84); `spec-format.md`, `layout-rules.md`, `SKILL.md` and the suite follow.
- Acceptance: at 1440x900, 1100x800 and 390x800 the header scrolls away with the page and the chip bar stays at the top with no gap and no drawing showing above it; no page error and no sideways scroll; the suite passes.
- Status: complete (code `0cb95a6`, tag `awsk/p33-header`); the owner has not yet reviewed it on screen.
- Evidence: suite 82 passed, 0 failed, 5 skipped on three specs (`header` rewritten to prove the header leaves the viewport after a 600px scroll and no sheet shows above the chip bar, `title` checks the split, `check` the hint warning); baseline compare before the rewrite differed on every non-Fit shot from the header down (pages 56 to 120px shorter, hint gone) and on no Fit shot, clean after the rewrite; header columns at 1440 wide 534.4 / 801.6 for the Atlantic page (long intro) and 668 / 668 for the e-commerce page; shots `.temp/w11/`.
- Agent choices [agent]: a fixed page-coloured `body::before` strip of 8px (6px on a phone, hidden in Fit) under the stuck chip bar, because without it the drawing scrolls through the gap above the bar; the beside list height uses `--bt`, the list's current top set on scroll and resize, because before it sticks it starts below the header and otherwise ran under the player.
- Risk: one transient walk failure on the first full run passed on every re-run; checked in Edge under Playwright only.

## AK-P34: Phase 34 - Header AZ icon and panels round 3

- Deliver: on the frontdoor board a header round with 3 Availability Zone icon variants and panels round 3 with 3 variants for the 2026-11-30 panels feedback, in tabs, story and beside and on the phone (AK-D86); then the owner's picks in the shell and renderer: the AZ fact with the AWS VPC group icon (AK-D91), the header descriptions kept at two text levels (AK-D90), panels laid out per panel as a balanced grid or a title rail chosen by the authoring agent under fixed prohibitions (AK-D92), with element icons fetched from Lucide at render time (AK-D85).
- Acceptance: the owner picks from the board before code; an offline render completes and warns on each missing icon; the suite passes.
- Status: complete (code `a35fb8f` header text levels and AZ icon, `e86a749` panels, tag `awsk/p34-panels`); the lead fix of AK-D93 is built (code `bac7937`); the owner has not yet reviewed the build on screen.
- Evidence: header: suite 82 passed, 0 failed, 5 skipped; main description 20px over a 15px sub for a short one and 17px over 15px for a long one at 1440, 15px over 13px at 390; baseline differences only in the header area; shots `.temp/w15/`. Panels: suite 91 passed, 0 failed, 5 skipped with no network (new `layouts`, `fallback`, `lucide` scenarios on a fixture icon folder that includes an unsafe SVG); element titles 17px bold ink, lead 20px in grid and 23px in rail at 1440, 18px at 390; every baseline difference starts at the panels and Fit shots are unchanged; shots `.temp/w16/`.
- Agent choices [agent]: in grid, callout, compare and facts elements and any element alone in its row span both columns; the Lucide licence appears once for the shell control icons and once for panel icons; the first paragraph was moved to the top as the lead, which the owner rejected (AK-D93).
- Evidence (AK-D93 and AK-D94): full suite 90 passed, 1 failed, 5 skipped on 2026-12-01; the failure is the Atlantic phone header at 247px of 800, over the 30 percent check, after the spec gained a subintro and three facts, which the owner accepted (AK-D95, header scenario 3 passed after the check changed); the beside list no longer presses another flow by itself (AK-D94, code `9ba542f`).
- Risk: in a dark OS theme without Night, AWS line-art icons in the beside list are hard to see (older); one suite run in each build had a failure that did not repeat, and the e-commerce one was the beside list following a scroll the viewer did not make (AK-D94).

## AK-P25: Phase 25 - Light UI animations

- Deliver: the animations of AK-D56 and the wider set of AK-D69, first the move into and out of Fit (the chip bar slides into the top edge, the side-column buttons move in one by one), running whatever the OS motion setting (AK-D50); first as openable variant pages on the frontdoor board, then the owner's pick in the shell.
- Acceptance: the owner picks from the board before code and reviews the build on screen; the suite passes.
- Status: planned.

## AK-P31: Phase 31 - Examples and README refresh

- Deliver: `examples/ecommerce-on-aws/ecommerce-on-aws.html` and the local `awsketch/examples/platform-on-aws.html` re-rendered from the final shell; the README screenshots retaken and their alt text corrected (it still says numbered flows).
- Acceptance: every example renders from the current shell with `render.py --check` clean of errors; the README images show the current page in light and dark.
- Status: planned.

## AK-P32: Phase 32 - Independent review of the shell rework branch

- Deliver: one read-only review of the whole `rework/shell` branch against `main` by a reviewer that did not build it, reporting defects with file and line; then the deferred first-visit hint question back to the owner (AK-D62).
- Acceptance: the owner reads the report and rules on each finding before any fix.
- Status: planned.

## Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Offline view falls back to Segoe UI | Labels render wider and may overflow | Text-fit warning uses Plex metrics plus 5% headroom |
| Icon terms text unverified | Public repo may have to drop the icons if AWS terms forbid redistribution | AK-D7 |
| Icon package layout varies | Importer misclassifies files | AK-P3 gate |
