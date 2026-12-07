# Spec format

A spec is one JSON object. Coordinates are SVG user units on the canvas; `x`, `y` are the top-left corner of a box. Every text is plain text and is HTML-escaped by the renderer.

## Top level

| Field | Type | Default | Meaning |
|---|---|---|---|
| `title` | string | `AWS diagram` | Page title and heading |
| `intro` | string | empty | Main description, at the right of the title (see Header) |
| `subintro` | string | empty | Muted sub description under the main one; without it the right column holds `intro` alone. Write the two as separate texts; the renderer never splits `intro` |
| `facts` | object | none | `{"region": "ap-southeast-1", "azs": 2}`: the region name and the number of Availability Zones for the facts line, and an optional `services` count that replaces the derived one (see Header) |
| `canvas` | `{w, h}` | `{1480, 830}` | Size of the drawing |
| `flows` | list | empty | As many as the picture needs; order gives the chip and badge letters (A, B, C, ... AA) |
| `groups` | list | empty | Account, region, VPC, subnet, cluster and other frames |
| `pools` | list | empty | Layer boxes with a coloured bar and text lines |
| `nodes` | list | empty | Icon boxes |
| `edges` | list | empty | Flow arrows, and plain arrows that belong to no flow |
| `labels` | list | empty | Flow-coloured text on the sheet |
| `badges` | list | empty | Flow step badges (A1, A2, ...) |
| `trunks` | list | empty | Thick grey link, for a physical connection |
| `connectors` | list | empty | Thin dotted grey line between two boxes, no flow; an end that touches a node moves onto the node's icon edge |
| `texts` | list | empty | Free grey text |
| `panels` | list | empty | Panels of explanation under or beside the drawing, each composed from elements; see Panels |

`sections` is gone: a spec that still carries it fails validation with an error that asks for it to be re-crafted into panels.

## Header

The page opens with the title at the left, the `intro` (larger) and the `subintro` (muted) at the right, and one facts line under the title. All of it comes from `title`, `intro`, `subintro`, `facts` and the drawing.

```json
{"title": "E-commerce platform on AWS",
 "intro": "Customers reach a Fargate-based commerce platform through Route 53, CloudFront and an Application Load Balancer.",
 "subintro": "Payments arrive by webhook, data flows to Aurora and an analytics lake, and a Bedrock agent answers assistant questions.",
 "facts": {"region": "ap-southeast-1", "azs": 2}}
```

| Part | Rule |
|---|---|
| Title size | Steps down above 44 characters; an `intro` above 220 characters is set smaller (17px) but stays above the `subintro` in size, weight and colour |
| Column split | Wide screen: title and description columns are 50/50; an `intro` above 220 characters makes it 40/60. The description fills its column. No `intro` and no `subintro`: one column |
| Services fact | Derived unless `facts.services` is given: the number of distinct AWS services the icons of the nodes (and of a group that carries a service icon, such as an ECS or EKS cluster) stand for, shown with the AWS Cloud icon. Not counted: `group` icons (AWS Cloud, Region, VPC, subnet, account, Auto Scaling group and the like, from the icon index `kind`), generic actors (the `general-icons` category: user, users, server, internet). A `service` icon is its own service; a `res-` resource icon belongs to the service whose name begins its name (an S3 bucket and S3 Vectors are one service, Amazon Simple Storage Service), a VPC feature to Amazon Virtual Private Cloud, else to its first two name words. Each service counts once |
| Region and zones facts | Two separate items, region then zones, from `facts` only; the region shows with the Region group icon and the zones with the VPC group icon (the icon set has no Availability Zone icon). Either shows alone when the other is absent. Never infer them from boxes in the drawing, and never guess them: take them from the source documents |
| No `facts` | Only the services fact shows; with no service icon and no `facts` there is no facts line |

`facts` takes `region` (non-empty string), `azs` (positive whole number) and `services` (positive whole number, optional); any other key is an error. `services` replaces the derived services count, for a drawing whose icons count wrong (an icon named unlike its service, or a service the drawing does not show); take it from the source documents, never infer it. `--check` warns when it differs from the derived count, naming both numbers, so the override is confirmed as intended.

## flows

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Lowercase CSS identifier, `[a-z][a-z0-9-]*`, unique |
| `label` | yes | Chip text after the number, shown as `1 Label` |
| `color` | yes | Hex colour of lines, labels, badges and the chip border and pressed fill |
| `caption` | no | One or two sentences the player shows while the flow's chip is pressed; empty when left out (the validator warns) |
| `lead` | no | Bold first words of the caption, such as `Payments.` |

## groups

| Field | Required | Meaning |
|---|---|---|
| `type` | yes | One of the types below |
| `x`, `y`, `w`, `h` | yes | Frame box |
| `label` | no | Bold title in the top-left corner |
| `sub` | no | Grey text after the title |
| `icon` | no | Icon id that replaces the type's default icon |

| Type | Look | Default icon |
|---|---|---|
| `aws-cloud` | dark outline | `group-aws-cloud` |
| `region` | teal dashed outline, teal title | `group-region` |
| `vpc` | purple outline | `group-virtual-private-cloud-vpc` |
| `public-subnet` | green fill and outline | `group-public-subnet` |
| `private-subnet` | teal fill and outline | `group-private-subnet` |
| `eks` | orange tint, orange dashed outline | `amazon-elastic-kubernetes-service` |
| `ecs` | orange tint, solid orange outline | `amazon-elastic-container-service` |
| `corp` | grey outline | `group-corporate-data-center` |
| `services` | light grey fill, no icon | none |
| `highlight` | light purple box with a purple outline, no title | none |

Groups are drawn in list order, so list an outer group before the groups inside it.

## pools

| Field | Required | Default | Meaning |
|---|---|---|---|
| `id` | yes | - | Unique among pools and nodes |
| `x`, `y`, `w`, `h` | yes | - | Box |
| `color` | no | `#2563EB` | Bar and title colour |
| `title` | yes | - | Title on the first row |
| `note` | no | empty | Grey text on the title row, 98 units right of `x` |
| `lines` | no | empty | Text rows, 18 units apart |
| `detail` | yes when clickable | - | `[title, aws service, text]` for the panel |
| `clickable` | no | `true` | `false` for a box that only holds other boxes |

Pools are drawn before nodes, so a node placed inside a pool sits on top of it.

## nodes

| Field | Required | Default | Meaning |
|---|---|---|---|
| `id` | yes | - | Unique among pools and nodes; the component card key |
| `icon` | yes | - | Icon id from `--list-icons` |
| `x`, `y`, `w` | yes | - | Hit box position and width |
| `h` | no | derived | Hit box height; derived as `4 + size + 15 + 13 * len(sub) + 8` |
| `size` | no | `44` | Icon size, centred at the top of the box |
| `label` | yes | - | Bold text under the icon |
| `sub` | no | empty | Smaller lines under the label, 13 units apart |
| `detail` | yes | - | `[title, aws service, text]` for the panel |

## edges

| Field | Required | Default | Meaning |
|---|---|---|---|
| `flow` | no | - | Flow id. Leave it out for a plain arrow: grey, always shown, outside the chips, the step walk and the hover highlight, and routed like any other arrow |
| `points` | yes | - | Two or more `[x, y]`; each segment horizontal or vertical |
| `dashed` | no | `false` | Dashed line |
| `start` | no | `false` | Arrowhead at the first point |
| `end` | no | `true` | Arrowhead at the last point |
| `from` | no | nearest node to the first point | Node or pool id the arrow leaves; set it when the arrow joins another line or stops at a box edge, so the step caption names the real source |
| `to` | no | nearest node to the last point | Node or pool id the arrow reaches |

The renderer moves each end onto its node: ends on one side of a node are spread 20 units apart and centred, and each end then touches the icon side, the icon top or the box bottom (layout rules, Flows). The spec gives the side, by the direction of the end segment, and the order. A dashed line's pattern is stretched slightly so it starts on a dash and a dash runs into the arrowhead.

The page walks arrows in the order they appear in `edges`, flow by flow, so list each flow's arrows in the order traffic moves; plain arrows are not walked and carry no label or badge, because a label and a badge name a flow. Without `from` / `to`, each end goes to the node box within 14 units, then a clickable pool; an end that touches only a group boundary is named after that group.

## labels, badges, trunks, connectors, texts

| List | Fields |
|---|---|
| `labels` | `flow`, `x`, `y` (text baseline), `text`, `anchor` (`start`, `middle` or `end`; default `start`) |
| `badges` | `flow`, `x`, `y` (badge centre); the text is derived: the flow letter from the flow's position in `flows`, plus the position in the flow of the arrow the badge sits on, e.g. `A2` |
| `trunks` | `points`, two or more, axis-aligned |
| `connectors` | `points`, exactly two, axis-aligned |
| `texts` | `x`, `y`, `text`, `anchor` (default `start`), `class` (`ns2` default, `ns` smaller, `nl` bold) |

## panels

A panel is a titled stack of elements the author composes freely; there is no fixed list of panel kinds and no hide flag. Panels sit under the drawing (`tabs`, `story`) or beside it (`beside`), and panels with the same `presentation` group together on the page.

| Field | Required | Default | Meaning |
|---|---|---|---|
| `title` | yes | - | Tab label or story heading, in sentence case |
| `id` | no | slug of the title | Lowercase identifier, `[a-z][a-z0-9-]*`, unique |
| `presentation` | no | `tabs` | `tabs`: one tab bar below the diagram, for independent content. `story`: a continuous list of sections with a contents row on top, for storytelling or grouped content. `beside`: a vertical list of panels next to the diagram, for content read together with it (see Beside panels) |
| `layout` | no | `grid` | `grid`: the lead paragraph across the full width, the other elements in two columns filled row by row. `rail`: each element's title and icon in a narrow column at the left, its content at the right, the lead across the top. Pick per panel (layout-rules.md, Panels). In a `beside` panel and on a phone (700px and below) both layouts stack the title above its content, so the field has no effect there; it is still accepted |
| `elements` | yes | - | Non-empty list of elements, always shown in the order written; when the first element is a `paragraph` it is the lead. A paragraph written later is never moved up and gets a warning |

Tabs appear in the order the panels are listed, so the first tabs panel opens on load. Write the default first panel as the title `Architecture explained`: an architect's explanation of the architecture, written from the source documents the diagram was drawn from. The validator warns when no panel has that title.

Every element takes an optional `title`, a short sentence-case heading shown above it, and, with a `title`, a `title_icon`: the icon shown in a tile in front of the title.

```json
{"type": "callout", "title": "In one sentence", "title_icon": "lucide:lightbulb", "text": "One container core on ECS."}
```

| `type` | Fields | Shows |
|---|---|---|
| `paragraph` | `text` | Plain prose, one idea |
| `list` | `items`: `{lead, text, icon}`; `lead` and `icon` optional | Bold lead plus one or two sentences per item; an `icon` leads the row |
| `steps` | `items`: `{lead, text}` or a plain string | Numbered, in order |
| `callout` | `text` | One sentence that stands out |
| `facts` | `items`: `{label, value, icon}`; `icon` optional | Short label and value pairs in two columns, an `icon` leading each |
| `compare` | `chosen` and `rejected`: `{title, text}` | The chosen option against the rejected one |
| `quote` | `text`, `source`, `icon` optional | A short quotation with its source |

Text is plain and HTML-escaped. Use icons where they prevent a wall of text, not as decoration.

### Panel icons

Every place a panel takes an icon (`title_icon`, the `icon` of a list or facts item, the `icon` of a quote) accepts one of two forms:

| Form | Example | Use |
|---|---|---|
| AWS icon id from `--list-icons` | `amazon-simple-queue-service` | An AWS service or resource; first choice for AWS. Embedded the way the drawing embeds icons (only the icons used are inlined) |
| `lucide:<name>`, `<name>` matching `^[a-z0-9]+(-[a-z0-9]+)*$` | `lucide:shield-check` | A concept (a route, a database, an idea). Names are on https://lucide.dev/icons/ |

Lucide icons are fetched when the page is rendered, from `https://cdn.jsdelivr.net/npm/lucide-static@1.73.0/icons/<name>.svg` (5 second timeout), and inlined as symbols, so the finished page needs no network. The fetched file is untrusted: it is parsed as XML and only `path`, `circle`, `rect`, `line`, `polyline`, `polygon` and `ellipse` elements with their geometry attributes (`d`, `cx`, `cy`, `r`, `rx`, `ry`, `x`, `y`, `width`, `height`, `x1`, `y1`, `x2`, `y2`, `points`) are kept; scripts, links, event handlers, styles and foreign objects are dropped, and a file that does not parse is treated as missing. Icons are drawn at stroke width 1.8. A page that inlines a Lucide icon carries the Lucide licence once, in an HTML comment beside the symbols.

| Setting | Meaning |
|---|---|
| Cache | Sanitised icons are cached per user, outside the repository, and the cache is read first: `%LOCALAPPDATA%/awsketch/lucide/1.73.0/` on Windows, `${XDG_CACHE_HOME:-~/.cache}/awsketch/lucide/1.73.0/` elsewhere |
| `AWSKETCH_ICON_CACHE` | Environment variable: use this folder as the cache instead |
| `AWSKETCH_OFFLINE=1` | Environment variable: never touch the network; only the cache is read |

When an icon is neither cached nor fetchable (offline, HTTP error, timeout, unusable file) the render still ends with exit 0, prints one warning per missing icon name, and that element shows without its icon (no empty tile, no gap). An unknown Lucide name answers 404, which cannot be told from being offline, so it is a warning that names the icon, not an error. `--check` never fetches.

### Beside panels

A panel with `"presentation": "beside"` goes into a list next to the drawing instead of under it; all beside panels share that one list, in spec order. Use it for content a reader follows while looking at the diagram, such as a flow told arrow by arrow.

An item of a `list`, `steps` or `facts` element in a beside panel may carry `step`, an arrow label as the drawing shows it (`A2`: the second arrow of the first flow):

```json
{"title": "Follow the customer web flow", "presentation": "beside", "elements": [
  {"type": "list", "items": [
    {"step": "A1", "icon": "res-user", "lead": "Customer to Route 53.", "text": "The shopper's request resolves the domain."},
    {"step": "A2", "icon": "res-users", "lead": "Customer care to Route 53.", "text": "Support staff use the same path."}
  ]}
]}
```

| Behaviour | Detail |
|---|---|
| Item with a `step` | Shown as a pressable row with its step label in the flow colour. Click, Enter or Space shows that arrow exactly as the player's walk does (the walk state, `paint`); when the arrow belongs to another flow than the pressed one, that flow is pressed first. Scrolling the list marks the item that passes a line near its top and shows its arrow |
| Walk to the arrow | Walking the player (Back, Next, the scrubber, the arrow keys) marks the item that names the current arrow and brings it into view in the list; the overview clears the mark |
| Item without a `step`, and prose, headings, callouts | Do nothing to the diagram |
| `step` outside a beside panel | Error: it would do nothing |
| `step` that no flow arrow carries | Error that lists the spec's arrow labels |
| Wide screen | List, a draggable divider, then the drawing, 1:3 at load. The divider is a keyboard-operable separator (Left and Right move it 24px, Home and End jump to the limits), 220px to half the width, remembered per page in the browser; a double click restores 1:3. The list scrolls on its own and sticks under the chip bar |
| Phone | The drawing stays; a `Panels` button above the player opens the list as a bottom sheet above the player (it never covers the player), with one chip per stepped item (A1 ... A6) to move between items. Fit closes and hides it |
| No beside panel | The page is laid out exactly as before |

## Validation

Errors stop the render and exit 1: unreadable or malformed JSON, unknown icon or group type, duplicate id, unknown flow id, a flow id that is not a CSS identifier, a segment that is not horizontal or vertical, a connector without exactly two points, two node hit boxes that overlap, a node past the canvas, an edge `from` or `to` that is not a node or pool id, a spec that still carries `sections`, a `title`, `intro` or `subintro` that is not a string, a `facts` that is not an object, a `facts` region that is empty or not a string, a `facts` azs that is not a positive whole number, an unknown `facts` key, a panel without a title or elements, a duplicate panel id, an unknown presentation, an unknown element type, an element missing a required text, an unknown AWS element icon, a `lucide:` icon whose name does not match `^[a-z0-9]+(-[a-z0-9]+)*$`, a panel `layout` other than `grid` or `rail`, a `title_icon` on an element without a `title`, an item `step` that is not an arrow label of the spec or that sits outside a beside panel.

Warnings print and the page is still written: a `subintro` with no `intro`, a flow without a caption, no panels, an element with a `title` but no `title_icon`, a panel with a `paragraph` that is not its first element (it is not the lead and is not moved up), a Lucide icon that could not be loaded (one warning per name), no panel titled `Architecture explained`, a group title and subtitle wider than the group (7 units per title character, 6.5 per subtitle character, plus the icon offset; the layout checks use the measured 6.4 and 5.6), a label wider than 7 units per character at the node width, a subline wider than 6.2 units per character, an icon wider than its node, a pool line wider than the pool, an edge end more than 8 units from every node, pool and group edge, a clickable box without a three-part `detail`, an en or em dash in any text, a spec that still carries `hint` (the field is no longer read and can be deleted; exit code stays 0); and layout warnings: a straight arrow that cannot sit centred at both ends, an end that misses the icon, two arrows side by side less than 8 apart, an arrow through a group title, a label over a node's icon or text, a label on a group border or over a group title, a label on the line of any arrow, a badge more than 2 units off its own arrow, a hub that joins three or more nodes but sits more than 80 units off their middle.

Each flow label and badge belongs to the nearest segment of its flow in the spec points, and moves across with that segment when the renderer shifts the arrow onto a port: up or down for a horizontal segment, left or right for a vertical one. Hovering a node keeps the labels and badges of its arrows, and a highlighted arrow shows its label in a box.

## Minimal example

```json
{
  "title": "Three-tier web app on AWS",
  "intro": "One region, one VPC, two Availability Zones.",
  "canvas": {"w": 1000, "h": 420},
  "flows": [
    {"id": "web", "label": "Web requests", "color": "#2563EB", "lead": "Web requests.", "caption": "Users reach the load balancer over HTTPS."},
    {"id": "data", "label": "Data", "color": "#0E8F7E", "lead": "Data.", "caption": "The app reads and writes the database."}
  ],
  "panels": [
    {"title": "Architecture explained", "presentation": "tabs", "elements": [
      {"type": "paragraph", "text": "Users reach the app through a load balancer, which spreads requests across the app tasks."},
      {"type": "callout", "text": "One entry point, one load balancer."}
    ]},
    {"title": "At a glance", "presentation": "story", "elements": [
      {"type": "facts", "items": [{"label": "Entry", "value": "Application Load Balancer, HTTPS 443", "icon": "res-elastic-load-balancing-application-load-balancer"}]}
    ]}
  ],
  "groups": [
    {"type": "aws-cloud", "x": 150, "y": 16, "w": 834, "h": 388, "label": "AWS Cloud"},
    {"type": "vpc", "x": 164, "y": 48, "w": 806, "h": 342, "label": "VPC"}
  ],
  "nodes": [
    {"id": "users", "icon": "res-users", "x": 16, "y": 150, "w": 120, "label": "Users", "detail": ["Users", "Browser", "Reach the app over HTTPS."]},
    {"id": "alb", "icon": "res-elastic-load-balancing-application-load-balancer", "x": 200, "y": 150, "w": 130, "label": "Application LB", "sub": ["HTTPS 443"], "detail": ["Ingress", "Application Load Balancer", "Terminates TLS and spreads requests."]}
  ],
  "edges": [{"flow": "web", "points": [[110, 175], [242, 175]]}],
  "badges": [{"flow": "web", "x": 170, "y": 175}]
}
```
