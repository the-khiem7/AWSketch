# Layout rules

The layout is a hand-placed column grid. Work out the columns first, then the rows, then route the flows through the gaps. All numbers are canvas units; the default canvas is 1480 by 830.

## Columns

Columns run left to right from the outside world to the innermost services. Use only the columns the architecture needs, in this order:

| Column | Holds | Typical x / width |
|---|---|---|
| External | users, partner or corporate systems, telco, inside a `corp` group when they share a network | 16 / 222 |
| Connectivity | Direct Connect, VPN, Transit Gateway, internet gateway, between the external column and the VPC | 234 to 450 |
| Public subnet | WAF, load balancers, NAT gateway, edge instances | 466 / 150 |
| Compute | cluster (`ecs` or `eks`) with its layer pools, or compute nodes | 630 / 336 |
| Private data subnet | databases, caches | 980 / 188 |
| Regional services | `services` group outside the VPC: S3, ECR, KMS, secrets, logging, AI services | 1196 / 244 |

Leave a gutter of at least 14 units between neighbouring columns; flows run in these gutters.

## Nesting

- An inner group starts 14 units right of its parent's left edge and ends 14 units before its right edge.
- The first row inside a group starts 28 units below the group's top edge, under the group title; a group nested directly in another one starts 30 units lower than its parent.
- Example chain: AWS Cloud at y 16, Region at y 48 (14 in), VPC at y 78, subnets and cluster at y 106.
- Groups in the same parent share the same top and bottom edge.
- The `highlight` group marks a pair or set of boxes that belong together (for example a private endpoint and the service behind it); give it 10 units of space around its boxes.

## Boxes

- Node width: 110 to 130 for a short label, 150 to 200 for a long one; the label must fit at about 7 units per character.
- Icon size: 44 for most nodes, 48 for a node that leads its column, 36 to 40 in a dense column, 60 for the one service the diagram is about.
- Keep at least 8 units between node hit boxes; the validator rejects any overlap.
- Pools inside a cluster: `x` 12 units inside the cluster, width the cluster width minus 24, 10 units between pools. Height: 44 plus 18 per line, plus about 12.
- Nodes inside a pool sit 28 units below the pool's top and 5 units in from its left edge, side by side, 6 units apart.
- Two nodes that sit in a vertical line in one column keep the same centre x.
- Leave about 60 units between rows (a row step of 160 for two-line nodes), so badges, labels and turns fit between them.
- Centre a node within its group: equal room left and right.
- A hub that joins three or more nodes in another column sits at their vertical middle; two hubs in a chain (for example a VPC origin above a load balancer) sit as a pair around that middle. The renderer warns when a hub sits more than 80 units off.
- Place a node in the first row of a group close beside the group title, not far from it: an arrow into its top that would cross the title is slid sideways by the renderer.

## Flows

- Every segment is horizontal or vertical. Route a flow along a box row, turn once into a gutter, run along the gutter, and turn into the target row.
- Take the shortest path: leave a node from the side that faces the target, including its top edge, instead of looping around below it.
- The renderer places every arrow end on its node; the spec only has to put each end on the right side, in the right order:
  - Ends on one side of a node are its ports, spread 20 units apart and centred on the icon (left, right, top) or the box (bottom), in the order the spec gives them. Ends at the same coordinate share one port, so a fan from one trunk stays one line.
  - A sideways end touches the icon's side, a downward end the icon's top, an upward end the box bottom under the label and sublines, each 2 units short so the arrowhead shows.
  - The corner next to a moved end moves with it. A straight two-point arrow moves as a whole, so place the node at its other end level with the port; the renderer warns when it cannot centre both ends.
  - An end segment that would cross a group title slides sideways until it clears the title by 4 units, as long as it still lands on the icon.
- On a path with three turns, put the middle segment near the start, so the last segment into the target is the long one and the arrowhead reads clearly.
- Two arrows that leave one side and turn in opposite directions (one up, one down) may turn at the same x; only arrows that turn the same way need their own lanes.
- Two flows that share a gutter run 14 to 16 units apart, never on top of each other; the renderer warns below 8.
- A flow that goes both ways uses `start` and `end`; a request and its reply are one edge, not two.
- Dash a flow for a path that is optional, a fallback, or crosses a trust boundary through published APIs.
- Put one badge on each flow, on its first segment, 10 units clear of any box.
- Put a label next to the segment it names, 6 units above a horizontal line or 6 units right of a vertical one. A horizontal label may sit centred across a vertical line, whose stroke the label's white halo covers; prefer that to widening a gutter for the label.
- Write labels and badges against the spec points, not against where the ports will land. The renderer moves each label and badge across with the segment it was written next to, so two arrows spread 20 apart onto ports keep a label above the upper one, a label below the lower one, and each badge on its own line.
- Keep a label clear of node text and group borders; leave a group's edge 14 units beyond a lane that carries a label. Do not shift whole columns to make room for one label.
- Use a `connector` for a box that fronts another in the same column, such as WAF above a load balancer, and a `trunk` for a physical link between the outside and AWS. A connector is written between the two boxes; the renderer moves each end that touches a node onto its icon edge, so the line leaves no gap.
- Give a link that carries no traffic of its own, but needs an arrowhead, an edge with no `flow`: it is a plain grey arrow, routed with ports like the others, always visible, and absent from the chips and the step walk.

## Target architecture

- A page that shows the target architecture draws planned components and planned flows as normal solid flows. A dash keeps its meaning (optional, fallback, trust boundary, replication stream); never dash or grey a flow because it is not live yet.
- List what is not live in the diagram's decisions record, so drift is found when each element goes live.

## Stand-in icons

- A component with no AWS icon (a Solace broker, Keycloak, Docker Hub) takes the closest official icon, with the real product name in the label.
- Record the stand-in and the reason in the decisions record.
- Never pick an icon that implies a managed AWS service the component is not.

## Chip row

- The slim chip bar under the title scrolls sideways when the flows do not fit; six flows with short names fit at 1100px. Order `flows` so the most important come first.
- Each chip reads as the flow letter and the flow name, for example `A Customer web`, in the flow colour; the two are separated only by the chip's gap, with no dot or other separator. Keep the label short, because the letter already says which flow it is. The letters run A, B, C in `flows` order (AA, AB after Z).
- Each flow arrow is labelled by its flow letter and its position in the flow (`A1`, `A2`, `A3`), in `edges` order, and its badge shows that label; a plain arrow has none. A badge widens for a longer label, so keep 12 units of line on each side of it.
- Every control on the page (Fit, zoom out, zoom in, Pause and Play, Night, Neutral, Download, Back, Next, the card close button) is an inline Lucide icon (ISC licence, with Feather icons under MIT), never a Unicode glyph or text character. Download opens a menu of SVG, PNG and WebP; the picture is built in the browser from the drawing as shown (overview, pressed flow, Night, Neutral), embeds the IBM Plex fonts fetched at the first export (kept in Cache Storage, none stored in the repository) and works with the system font offline; Neutral draws every flow arrow, badge and label in the plain-arrow grey and starts off on every load. The shell holds one hidden sprite of only the symbols it uses and the licence text in an HTML comment above it; keep both when editing the shell. The player is 980px wide while the caption is under 5 lines at that width and spans the free width from 5 lines; keep captions short enough for the narrow player unless the length is needed. The scrubber track is one segment per flow, in flow order, each as long as its flow's arrow count; the segment holding the thumb is thick, in the full flow colour up to the thumb and tinted after it, and the other segments are thin. A pressed flow is the track alone, with a step mark per arrow; under All flows the marks show only inside the thick segment and only when each step gets 9px or more of track (on a phone with 40 or more steps a finger cannot pick one step, and Back, Next, the keys and dragging reach every step). A tip over the thumb names the step (`A2 of 5`) while the pointer, focus or a drag is on it (and `aria-valuetext`), and Left and Right step one arrow at a time through the walk, under All flows through every flow in order. The `intro` text sits in the header, not in the player, and the player holds only the pressed flow's caption (or `All flows`). The caption has no coloured bar or tint at its left; the scrubber segments carry the flow colour. In Fit the flow chips float in a column at the left and the tools and zoom buttons in a column at the right, over the padding of a sheet that spans the whole window. Each button keeps its `aria-label` and `aria-pressed` because the icon is decorative.

## Header

- Open columns, wide screen: a bold title at the left (46px, 30px above 44 characters), the main description (20px) and the muted sub description (15px) at the right, 72px apart, with no rule, panel, card or other element between them. The columns split 50/50; a main description above 220 characters makes it 40/60, and the description fills its whole column (no width cap). A header with no description keeps one column. The facts line sits under the title as plain text: an icon, a numeral or name and a label per fact. The two descriptions keep two text levels at any length: the main one is always ink, weight 500 and at least 2px larger than the muted sub one (15px); a main description above 220 characters steps down to 17px, never to the sub size, so a paragraph does not turn the header into a page.
- Facts: the services count is derived from the icons (rule in spec-format.md, Header) and shows with the AWS Cloud icon; region and Availability Zones come from the spec's `facts` and are two separate items in that order, the region with the Region icon and the zones with the VPC group icon; no `facts` means the services fact alone, and nothing to show means no facts line. In Night and on a dark OS theme each fact icon sits on a white tile with 2px padding (the treatment of panel icons), because the AWS Cloud icon is a dark tile that would sink into the dark page; in the light theme a thin ring is enough.
- Below 900px: one column in the order title, description, facts.
- Phone (390x800): the title is 28px (21px when long), the description is 15px and shows four lines, the sub description is 13px and shows two, and each opens on a tap when it is cut (the script makes a cut text a button with `aria-expanded`; a text that fits stays plain). The facts are one short row: the label `Availability Zones` becomes `AZs` (the full words stay for a screen reader). Target: at most 30 percent of 800px for the e-commerce short title; measured 28 percent, and 30 percent for the 84-character title.
- Behaviour: not sticky; the header is plain page content and scrolls away with the page on every width, never hiding or returning. The flow chip bar is the only element kept on screen, stuck at the top edge. Hidden in Fit. Never an all-caps text, a coloured bar at one side of a box, a dotted or grain ground, a highlighter mark, or an eyebrow or annotation line above the title.

## Panels

- The author picks the layout of each tabs or story panel with `layout`; no layout is imposed, and the author arranges the data and the illustrations. `grid` (the default): the lead paragraph spans the full width, the other elements flow in two equal columns row by row, a `callout`, `compare` or `facts` element (and any element left alone in its row) takes both columns, and blocks align to their start, so a short card keeps the height of its content and never carries empty space to match its row partner. `rail`: the lead opens the panel across the width, then each block is a row with its title and icon in a 232px column at the left and its content filling the right, rows set apart by hairlines; a block without a title takes the whole row.
- Choose `grid` when the elements are of similar weight and length (two lists, a list and a steps block, a few facts). Choose `rail` when a panel holds several titled blocks of differing length (a long list, a compare, a quote), where the rail keeps every title in one scannable column and nothing is stretched or lopsided.
- A `paragraph` written as the first element of a panel is the lead: set larger (20px in `grid`, 23px in `rail`, 18px on a phone) and spanning the full width, so it is the dominant element. Write the main idea of the panel in it. Elements always keep the order the author wrote; a paragraph written later is not moved up, shows as an ordinary paragraph, and `--check` warns, so the author decides whether it should open the panel.
- An element `title` is a heading, not a caption: 17px, weight 700, ink colour, led by a 32px icon tile (a white tile for an AWS icon, a soft one for a Lucide line icon). Give every titled element a `title_icon`: an AWS icon for an AWS service, a Lucide icon (`lucide:<name>`) for a concept. When a Lucide icon cannot be loaded the title shows without its tile and keeps its place; nothing empty is left.
- A beside panel is too narrow for either layout: it stacks with the title above its content whatever `layout` says. On a phone (700px and below) both layouts stack, the title above its content.
- Never: a title set small or sunk into the content (muted, under 15px, or without weight); content piled on one side of a two-column panel; a main paragraph that is not the lead; a titled element with no icon where one fits; and the visual tells the page rules out everywhere: all-caps text, a coloured bar at the left of a box or button, dotted or grain grounds, highlighter marks, an annotation line above a title.

## Beside panels

- A page with a `beside` panel splits a wide screen (701px and up) into the panel list, a 12px draggable divider and the drawing, 1:3 at load. The list takes the height between the chip bar and the player, scrolls on its own and sticks under the chip bar while the page scrolls past a tall drawing. The drawing may shrink to 760px wide inside its narrower sheet; below that the sheet scrolls sideways as it does today.
- The divider is a vertical `separator`: drag it, or focus it and press Left, Right, Home or End. It stays between 220px and half the width and is remembered per page in `localStorage` (a double click restores 1:3).
- Fit hides the beside list, the divider and the phone launcher, and the drawing then spans the window as in any Fit. Reason: Fit puts the flow chips in a column at the left and the tools at the right over the sheet padding, and a list at the left would sit under them; hiding it is simpler than moving the controls and keeps every Fit rule as it was. Entering Fit on a phone closes an open sheet. The player and the walk work in Fit as always; the list is simply not shown, so no item is marked there.
- A page with no `beside` panel has no list, divider or launcher, and the wrapper around the sheet adds no box: the layout is the one without this feature.
- On a phone the drawing stays and a `Panels` button above the player opens the list as a bottom sheet above the player, at most 46% of the screen high, so Back, the scrubber and Next stay reachable. One chip per stepped item (A1 ... A6) sits under the sheet title; a chip or an item shows its arrow, and the page scrolls the arrow into the band between the chip bar and the sheet.
- Write the items of a beside list to name the arrows (`step`), one item per arrow when the panel tells a flow; text that is not about an arrow goes in an item without `step` or in a paragraph, which leave the drawing alone.

## Footer

- The last part of the page, under the stage and the panels and full width (a `beside` list ends above it): the awsketch wordmark centred over a link to the repository `https://github.com/the-khiem7/AWSketch`. The link is fixed in the shell and is not a spec field, because it marks authorship.
- The wordmark is typography only, in the page's own fonts: `aw` in the ink colour and `sketch` in the accent. Never add a logo or mark beside it. The link carries the GitHub mark (an inline monochrome `currentColor` path, `aria-hidden`) and the text `the-khiem7/AWSketch`.
- The link is a 44px tap target with a visible focus ring; on hover its underline draws and its colour steps from the muted to the ink colour. No all-caps text and no bar at one side of a box.
- Fit hides the footer with the header and the panels. The room kept for the floating player is the bottom padding of the page, which lies below the footer, so the player never covers it at the end of the page. On a phone with a `beside` panel the footer keeps 40px more room under it, because the `Panels` launcher floats above the player and would otherwise sit over the link on a narrow screen.

## Palette

Flow colours in order: `#2563EB` blue, `#E07A00` orange, `#7C3AED` purple, `#0E8F7E` teal, `#64748B` slate, `#DB2777` pink, then `#0891B2` cyan, `#65A30D` green, `#B45309` brown, `#BE123C` crimson. The renderer sets no limit on flows; past ten, pick colours that stay apart on a white sheet. Pool bar colours: `#2563EB`, `#059669`, `#7C3AED`, `#D97706`. Give each flow the colour of the pool it mostly serves when that helps the reader link them.

## Text

- Group titles are short nouns; put a qualifier in `sub`.
- A node label names the component; its sublines give a port, a size, or a role in at most about 24 characters each.
- Free `texts` explain a box in up to four lines of about 26 characters each, centred under it.
- The component card text is one or two sentences: what the component does in this system, not what the AWS service is in general.
