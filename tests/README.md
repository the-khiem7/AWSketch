# Shell characterization suite

`tests/shell_suite.py` is a Playwright regression suite for the page shell `awsketch/assets/shell.html`. It asserts how the shell behaves today, so a later edit of the shell can be shown not to break a feature. Where a behaviour looks odd, the suite still asserts what the shell does; changing that behaviour on purpose means changing the matching assertion.

## Run

```
uv run --with playwright python tests/shell_suite.py
uv run --with playwright python tests/shell_suite.py --only walk,card
uv run --with playwright python tests/shell_suite.py --spec plain-arrows
uv run --with playwright python tests/shell_suite.py --baseline-write
uv run --with playwright python tests/shell_suite.py --baseline-compare
```

Playwright is the only extra package and it drives an installed browser channel; `playwright install` is not needed. Each run renders every spec with `awsketch/scripts/render.py` into `.temp/suite/<spec>/page.html` and opens the pages from `file://`. The suite prints one `PASS`, `FAIL` or `SKIP` line per scenario per spec and a `SUMMARY` line, and exits 1 when any scenario fails. A full run takes about 5 minutes on this machine with all three specs.

## Specs

| Name | File | Notes |
|---|---|---|
| `ecommerce` | `examples/ecommerce-on-aws/ecommerce-on-aws.json` | 6 flows, no plain arrows |
| `plain-arrows` | `tests/fixtures/plain-arrows.json` | 6 nodes, one VPC group, 2 flows with captions, 2 plain arrows (one dashed) |
| `atlantic` | path from `AWSK_ATLANTIC_SPEC` | 9-flow private work diagram, optional |

The Atlantic spec is a private work diagram. The suite reads it in place and writes its rendered page and screenshots only under `.temp/`, which git ignores. Never copy the spec, its page or its screenshots into `tests/`. When the variable is unset or the file is missing the suite prints `SKIP atlantic` and carries on.

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `AWSK_BROWSER_CHANNEL` | `msedge` | Installed Chromium channel Playwright launches; `chrome` also works |
| `AWSK_ATLANTIC_SPEC` | unset | Path of an optional private 9-flow spec; when unset or missing the suite prints `SKIP atlantic` |

## Scenarios

Every scenario runs on every spec. The `download` font checks run against the real network (every other check stubs the font hosts). Every scenario also fails on any `pageerror` event or console error raised while it runs.

| Name | What it checks |
|---|---|
| `chips` | All is pressed on load and every arrow is at opacity 1. Each flow chip becomes the only pressed chip, sets `body[data-flow]`, keeps its own arrows at opacity 1 and dims the others below .5, lights its nodes, sets the scrubber max to its arrow count and shows its ordered-section item in `#cap`. Pressing the pressed chip keeps it pressed and returns a walk to the overview with the scrubber at 0. All restores the intro caption and full opacity. |
| `walk` | For a pressed flow and for All: Next (`#nx`) steps arrow by arrow; per step the scrubber value, `#hop` text `Arrow k of n: A -> B` (distinct per step), one `.now` arrow and k-1 `.past` arrows, opacities 1 / .4 / 0, Back disabled only at the overview and Next disabled only at the last step. Next at the last step does nothing; Back steps down; the scrubber jumps; Back at step 1, scrubber 0 and Escape return to the overview. |
| `hover` | Pointing at a node adds `.nb` to the sheet: its arrows, their labels and badges stay at 1 with the label box shown, other arrows, labels and unrelated nodes dim. Leaving restores. Keyboard focus and blur do the same. While walking, hover shows no neighbourhood. |
| `card` | Click, Enter and Space on a focused node open `#pop` (role dialog, labelled by `#pop-h`) with the node's three detail texts, mark the node `.sel` and focus the close button. Tab and Shift+Tab keep focus on the close button. Escape closes and returns focus to the node. Another node swaps the card; the close button and a click outside close it. |
| `pause` | `#motion` sets `body.still` and `aria-pressed`, pauses the SVG timeline (packets) and the CSS dash march; pressing again resumes both. |
| `night` | `#neon` sets `body.night`, `html[data-theme=dark]`, the dark page and sheet background and icon tiles, stores `awsk-night`, survives a reload, and turning it off also survives a reload. |
| `fit` | `#fitbtn` (Fit) turns Fit on and off, and Fit is not stored across a reload. At 1440x900 and 1280x600: Fit hides the title, hint and panels; the whole diagram sits inside the diagram area with no scroll in sheet or page, and `#zlevel` shows its scale as a percent of the viewBox width; the rail chips are one column at the left edge, in order, 44 wide (high down to 28 when they must shrink), open to 240px on hover and focus; the tool row (Fit, Pause, Night, Neutral, Download, zoom out, level, zoom in) is above the rail; no chip, tool, zoom button, player or diagram area overlaps another and all lie inside the viewport; Tab order is chips, tools, zoom group; the player is centred right of the rail. Zoom in grows the diagram by 1.25 and keeps the centre of the view, zoom out shrinks it by the same factor, the level button restores the whole diagram, a resize refits at the whole-diagram scale and keeps a manual level. Hover neighbourhood, Night and a flow chip work; a walk step, Left and the scrubber at a zoomed level keep the current arrow on screen; a card opens next to its node inside the viewport and the diagram area. Escape closes the card, then ends the walk, then leaves Fit; leaving restores the slim bar, player and sheet positions. At 390x800: the diagram is as wide as the sheet area with no sideways page scroll, the flow button stays at the top with the five page tools beside it inside the viewport, there is no rail, the zoom group floats at the right just above the player and covers neither it nor the chip bar, zoom scrolls the sheet sideways only, a walk step keeps its arrow in view, Escape closes the flow list, then the card, then leaves Fit. |
| `neutral` | `#neutral` is off on load, with a label and tip. Turning it on draws every flow arrow, badge, label and arrow marker in the plain-arrow grey (`rgb(125, 137, 152)`), in the light sheet and in Night, while chips, ticks and the caption keep their flow colours; turning it off restores every colour; it is not stored and is off after a reload. An SVG taken with it on has grey arrows, badges, labels and markers; with it off the arrows are coloured. |
| `download` | The menu: `#dl` has `aria-haspopup` and `aria-expanded`, the menu opens below the button inside the viewport and clear of the player and the rail chips (1440x900, 1100x800, Fit at 1440x900 and 1280x600, 390x800), Down, Up and End move inside it, Escape, a tap outside, a pick and Tab out close it with focus back on the button, Enter on the button and on an item works. The files: SVG, PNG and WebP download as `<title slug>[-<flow id>].<ext>`; the SVG parses, has a viewBox, no packets, `animateMotion`, walk or hover classes, `.sel` or `tabindex`, no reference to the page, and its flow paths and nodes have the opacity, stroke width and stroke the screen shows at the overview of All or of the pressed flow (a walk step and a hovered node at the time of the click must not show); PNG and WebP decode at twice the viewBox size; Night gives a dark sampled pixel and white icon tiles. Fonts (needs the network; reported `SKIP` when `fonts.googleapis.com` is unreachable at the start): the first export requests the stylesheet and the Latin files and the SVG carries `@font-face` with `data:` URLs for Plex Sans 400-700 and Plex Mono 500; a second export and an export after a reload make no request to the two font hosts; with Cache Storage removed the fonts stay in memory; an offline fresh context still completes an export with the system font. |
| `plain` | Plain arrows (`path.plain`) stay at opacity 1 on load, with each chip pressed, on walk steps, on an All-mode step and while hovering a node; they are not walked, not linked and not animated. Specs without plain arrows report `SKIP`. |
| `phone` | At 390x800: no sideways page scroll, the chip bar inside the viewport with Fit, Pause, Night, Neutral and Download inside it and no sideways scroll in the row, the flow button showing All flows, the sheet scrolls sideways inside its own box, the player has a full-width caption row above one row of Back, scrubber, counter and Next (Back and Next 36 by 36, counter and ticks shown, `--dh` equal to the player height), Next, scrubber and Back work, the caption opens on tap, the card floats above the player and Escape closes it. |
| `phonelist` | At 390x800: the flow button shows `All flows`, has `aria-expanded` and `aria-controls`, and a chevron-down icon. A tap opens the list directly below the button, inside the viewport and above the player (also after a page scroll), with All and every flow as rows (number, name and a dot in the flow colour; 10 rows on the Atlantic page). A pick presses the flow as its chip does, closes the list, returns focus to the button and shows the number, name and colour in the button. Escape and a tap outside close the list and return focus; a second tap on the button closes it; Enter opens, Tab reaches the first row, Enter on All restores All flows, Tab out of the list closes it. On a wide screen the button is hidden and the chips show. |
| `width` | At 1440x900 and 1100x800, in the slim bar and in Fit: the player is wide (viewport less 32px, or less 104px in Fit) exactly when its caption has 5 lines or more at the 980px reference width (`#bar[data-lines]`), and 980px content width otherwise. Holds on load, with each flow pressed and on All; All restores the load state; 10 frames in a row show no change; a walk step changes nothing. Atlantic: the intro is wide at both sizes and a flow with a 1 or 2 line caption returns to 980px. Ecommerce at 1440x900: the intro is 2 lines at 980px, so the player keeps 980px (1002px with padding and border); the suite prints that width. |
| `counter` | `#ctr` is `aria-hidden` with tabular figures. For the first flow and for All: `0 / N` at the overview, `k / N` at every step, a fixed counter width, Back and Escape update it. At 390x800 the counter is shown with the step text, the ticks stay, and the page does not scroll sideways. |
| `ticks` | One `#ticks .tk` per step in the walk, each coloured as its arrow, none taking pointer events, the scrubber height unchanged. A probe range input with a continuous value and the shell's own `#scrub` rules is clicked at the x of every tick and must return that step within 2px; the first and last tick sit half a thumb in from the ends. |
| `keys` | Left and Right walk like Back and Next, stop at both ends, and walk with a chip focused; with `#scrub` focused one key press moves one step; a text field keeps the arrows. The Back and Next tips name the keys. |
| `errors` | At 1440x900, 1100x800, 1280x600 and 390x800: no sideways scroll on load and after one pass over every control (Neutral and the download menu included), with no page or console error. |

## Screenshot baseline

`--baseline-write` saves `.temp/baseline/<spec>/<state>-<w>x<h>.png` and a copy of the rendered page as `.temp/baseline/<spec>/page.html`. States at 1440x900: `load`, `flow-step1` (first flow at step 1), `flow-last` (first flow at its last step), `card` (first clickable node), `night`, `fit` (Fit on at the load scale). At 390x800 (full page): `load` and `flow-step1`; the flow list is closed in both. `--baseline-compare` re-renders, retakes the same shots into `.temp/suite/shots/`, compares each to the baseline pixel by pixel (both PNGs are decoded in a canvas inside the browser and compared with `getImageData`), prints `same` or the number of differing pixels and their bounding box, and exits 1 on any difference.

Determinism measures:

- Requests to every host other than `file:` are answered with an empty response, so the Google Fonts stylesheet never loads and the fallback font is used every time. This also applies to the scenarios.
- The browser starts with software raster and fixed text settings: `--disable-gpu`, `--disable-gpu-rasterization`, `--disable-lcd-text`, `--font-render-hinting=none`, `--num-raster-threads=1`, `--disable-partial-raster`, `--disable-skia-runtime-opts`, `--force-color-profile=srgb`. Without them, symbol glyphs and icon edges differed by a few dozen pixels between runs.
- For shots only, an init script turns the shell's smooth scrolls (`scrollBy`, `scrollTo`, `scrollIntoView`) into instant ones, so the phone walk lands at once.
- Before each shot the suite waits for window, sheet and chip scrolling to stop, rounds the sheet scroll, moves the pointer to the corner, adds a style that disables CSS animations, transitions and backdrop filters, pauses the SVG timeline, removes each packet's `animateMotion` and pins the packets at fixed points along their arrow, resizes the viewport by one pixel and back to force a fresh raster, and takes the screenshot twice, keeping the second, with Playwright `animations="disabled"`.

Write the baseline from the shell you trust, then run `--baseline-compare` after each shell edit. An intended visual change means writing the baseline again.
