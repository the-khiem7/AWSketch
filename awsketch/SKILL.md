---
name: awsketch
description: Draw an interactive single-page AWS deployment diagram - official AWS Architecture Icons on a white drawing sheet, nested account / region / VPC / subnet / cluster boxes, lettered colour-coded flows that a chip row highlights and a timeline walks arrow by arrow, and a card that explains each component on click. Use when the user asks for an AWS architecture diagram, an AWS deployment overview page, a picture of how a system runs on AWS, or wants an existing AWS diagram page changed. Produces an HTML file from a JSON spec through a stdlib Python renderer; not for generic flowcharts, non-AWS clouds, or data charts.
---

# awsketch

Write a JSON spec that places every box by explicit coordinates, then run the renderer. The renderer validates the spec, inlines only the icons it uses, and fills a fixed page shell, so every page has the same look and behaviour. Never hand-write the SVG or paste icon markup.

`<skill-dir>` below is the folder this SKILL.md sits in. Read `references/spec-format.md` before writing a spec and `references/layout-rules.md` before placing anything, every time; both are short and the renderer rejects what they forbid.

## Procedure

1. Gather. Collect the components, their containment (external side, AWS account, region, VPC, public and private subnets, cluster), the external actors, the flows the picture needs (each becomes a chip lettered A, B, C by its order in `flows`, with its own colour, and its arrows are labelled A1, A2, A3 by their order in `edges`; a line that belongs to no flow is a plain arrow with no `flow`), and for every component a detail triple: title, AWS service, one or two sentences on its role. Ask the user only for what is missing.
2. Icons. Run `uv run <skill-dir>/scripts/render.py --list-icons` and pick an id per component; `references/icon-catalog.md` holds the same list with categories. Prefer a 64px service icon for a service, a `res-` resource icon for a specific resource (load balancer type, NAT gateway, instance) or a generic actor (`res-users`, `res-server`). When nothing fits, use the closest icon and tell the user which one stands in.
3. Lay out. Follow `references/layout-rules.md`: columns run left to right from outside to inside, groups nest with fixed padding, and flows run orthogonally through the gutters between columns. Sketch the column x positions and widths first, then the rows.
4. Write the spec into the user's working repository, one folder per diagram: `diagrams/<slug>/<slug>.json` (records mode: `docs/diagrams/<slug>/<slug>.json`). Never loose files in `diagrams/`, never inside `<skill-dir>`. List each flow's edges in the order traffic moves, and give every flow a `caption` (and a bold `lead`): the page walks arrows in `edges` order and shows the caption while that flow's chip is pressed. Write the panels under the drawing as described in step 4a.
4a. Panels. The spec's `panels` hold the explanation: each panel is a title and a free list of elements (`paragraph`, `list`, `steps`, `callout`, `facts`, `compare`, `quote`), shown as `tabs`, as a `story`, or as a `beside` list next to the diagram whose items may name an arrow with `step` so the diagram follows the list (references/spec-format.md, Panels and Beside panels). The first tab is always `Architecture explained`, an architect's explanation of the architecture: what the system is, how a request works, why it has this shape. Write it from the source documents the user gave when the diagram was created (records mode: the files in `<slug>.sources.md` and the reasoning in `<slug>.decisions.md`), and take every statement from them or from the drawing. Never invent a fact, a number, a rejected alternative or a reason that no source or drawn element carries. When the user gave only the diagram and no document, say so before writing: the explanation will rest on the diagram alone and may miss what the diagram does not show; continue only after the user accepts that risk, and stop if they do not. Add further tabs or story panels only when the sources hold more to say.
5. Render: `uv run <skill-dir>/scripts/render.py diagrams/<slug>/<slug>.json -o diagrams/<slug>/<slug>.html`. Fix every error; fix a warning unless it is a known false positive of the width estimate and the screenshot shows the text fits.
6. Look. Take a full-page screenshot at 1280px wide and check for boxes that collide, labels crossing icons or lines, arrowheads hidden under a box, and flows that cross a box instead of running in a gutter. Press a chip, press Next to walk its arrows, and click a node to confirm the highlight, the step order and the component card; if a step names the wrong source, set `from` / `to` on that edge. Iterate on the spec, never on the HTML.
7. Publish only when asked: the HTML is a self-contained page (fonts from Google Fonts) and can be published as an Artifact from its repo path.
8. Records, only in records mode: `uv run <skill-dir>/scripts/records.py lint <dir>`, write the screenshot and walk results under `## Verified`, then `stamp` and `check`, which must exit 0.

## Records mode

Use it when the diagram is drawn from other documents (baseline packs, design notes, Terraform) and must stay true to them: the spec then lives in `docs/diagrams/<slug>/` beside `<slug>.sources.md` (where each drawn fact comes from, with a fingerprint per source section) and `<slug>.decisions.md` (why it is drawn this way, what is open, the next step). Read `references/records.md` before creating or editing either file, every time. On a return visit run `records.py check <dir>` before touching the spec, and reconcile every finding before `stamp`. The `Architecture explained` panel is written from these two files and the sources they route to: re-read both, and every source named in `## Source files`, before writing or revising it, and revise it whenever `records.py check` reports drift in a node it describes. Skip records mode for a diagram drawn once from a conversation.

## Pitfalls

- The drawing sheet stays white in dark mode on purpose: the AWS icon colours are designed for a white background.
- Flow labels carry a white halo (`paint-order: stroke`); place them over empty sheet next to their line, not on top of an icon.
- Every edge segment must be horizontal or vertical. A diagonal is an error.
- Page motion always runs: the shell does not read `prefers-reduced-motion`, and the Pause button (an icon button, with Night, Neutral and Download: at the end of the slim chip bar, or in the column at the right edge in Fit) is the only way to stop it. Do not re-add the media query, and do not remove the Pause button.
- The page ends with a footer: the awsketch wordmark over a link to the owner's repository, fixed in the shell and hidden in Fit. It is not a spec field; do not add a logo or change the link.
- The sheet keeps a minimum width of 1100px and scrolls sideways on a phone. Do not shrink the canvas to fit a phone.
- Node ids are the keys of the component card; a node without `detail` is clickable but shows nothing, which the validator warns about.
- A layer box that only groups other boxes takes `"clickable": false`.
- Use the ASCII hyphen in every text; the validator warns on an en or em dash.
- To add icons from a newer AWS package, run `uv run <skill-dir>/scripts/sync_aws_icons.py <package.zip>`; existing icons are never overwritten.
