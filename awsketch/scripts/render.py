#!/usr/bin/env python3
"""Render an AWS deployment diagram page from a JSON spec.

Usage:
  uv run awsketch/scripts/render.py <spec.json> -o <page.html>
  uv run awsketch/scripts/render.py <spec.json> --check
  uv run awsketch/scripts/render.py --list-icons

The spec is validated first; errors stop the render (exit 1), warnings are printed and the page is still written. The page is assets/shell.html with its slots filled; only the icons the spec uses are inlined. A panel icon written lucide:<name> is fetched from the pinned Lucide release (cached per user; AWSKETCH_ICON_CACHE moves the cache, AWSKETCH_OFFLINE=1 never uses the network); an icon that cannot be loaded is left out with a warning.
"""
import argparse
import http.client
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ICONS = SKILL / "assets" / "icons"
SHELL = SKILL / "assets" / "shell.html"

SPEC_DEFAULTS = {"canvas": {"w": 1480, "h": 830}}
FLOW_ID = re.compile(r"^[a-z][a-z0-9-]*$")
ICON_ID = re.compile(r"^[a-z0-9-]+$")
BAD_DASH = re.compile("[\u2013\u2014]")

# type -> (fill, stroke, dash, label colour, icon id or None, label x offset)
GROUP_STYLES = {
    "aws-cloud": ("none", "#232F3E", None, "#232F3E", "group-aws-cloud", 32),
    "region": ("none", "#00A4A6", "6 4", "#007D7F", "group-region", 32),
    "vpc": ("none", "#8C4FFF", None, "#232F3E", "group-virtual-private-cloud-vpc", 32),
    "public-subnet": ("#F2F6E8", "#7AA116", None, "#232F3E", "group-public-subnet", 32),
    "private-subnet": ("#E6F6F7", "#00A4A6", None, "#232F3E", "group-private-subnet", 32),
    "eks": ("#FFF7F0", "#ED7100", "3 3", "#232F3E", "amazon-elastic-kubernetes-service", 32),
    "ecs": ("#FFF7F0", "#ED7100", None, "#232F3E", "amazon-elastic-container-service", 32),
    "corp": ("none", "#7D8998", None, "#232F3E", "group-corporate-data-center", 32),
    "services": ("#F7F8FA", "#C7CDD6", None, "#232F3E", None, 8),
    "highlight": ("#F7F2FF", "#8C4FFF", None, "#232F3E", None, 8),
}


def load_index():
    return json.loads((ICONS / "index.json").read_text(encoding="utf-8"))


def node_height(n):
    return n.get("h") or 4 + n.get("size", 44) + 15 + 13 * len(n.get("sub", [])) + 8


def rect_dist(px, py, x, y, w, h):
    dx = max(x - px, 0, px - (x + w))
    dy = max(y - py, 0, py - (y + h))
    return (dx * dx + dy * dy) ** 0.5


def edge_dist(px, py, x, y, w, h):
    inside = x <= px <= x + w and y <= py <= y + h
    if not inside:
        return rect_dist(px, py, x, y, w, h)
    return min(px - x, x + w - px, py - y, y + h - py)


# An arrow end within this distance of a node box (or a clickable pool) belongs to it.
END_REACH = 14


def edge_ends(spec, edge):
    """Return (from, to, from_group, to_group) for an edge.

    Explicit `from` / `to` win; otherwise each end goes to the nearest node within END_REACH, then the nearest clickable pool, so an arrow that stops at a task inside a layer box names the task, not the box. An end that touches only a group boundary gets that group's label for the caption."""
    nodes = [(n["id"], (n["x"], n["y"], n["w"], node_height(n))) for n in spec.get("nodes", [])]
    pools = [(p["id"], (p["x"], p["y"], p["w"], p["h"])) for p in spec.get("pools", []) if p.get("clickable", True)]
    groups = [(g["label"], (g["x"], g["y"], g["w"], g["h"])) for g in spec.get("groups", []) if g.get("label")]

    def nearest(px, py):
        for cands in (nodes, pools):
            hits = [(rect_dist(px, py, *b), b[2] * b[3], i) for i, b in cands if rect_dist(px, py, *b) <= END_REACH]
            if hits:
                return min(hits)[2]
        return ""

    def group_at(px, py):
        hits = [(edge_dist(px, py, *b), b[2] * b[3], label) for label, b in groups if edge_dist(px, py, *b) <= END_REACH]
        return min(hits)[2] if hits else ""

    (ax, ay), (zx, zy) = edge["points"][0], edge["points"][-1]
    a = edge.get("from") or nearest(ax, ay)
    z = edge.get("to") or nearest(zx, zy)
    return a, z, "" if a else group_at(ax, ay), "" if z else group_at(zx, zy)


# Gap between an arrow end and the icon or box edge it touches, so the arrowhead stays visible.
END_GAP = 2


# Colour of a plain arrow (an edge with no flow) and of the dotted connector.
PLAIN_COLOR = "#7D8998"


def snap_connector(spec, c):
    """Return the two points of a connector with each end pulled onto the drawn part of the node it touches.

    A connector is written between hit boxes, which are wider than the icons, so a straight copy leaves a gap at each end. An end within END_REACH of a node moves along the line to the icon side (a horizontal line, when it meets the icon's height) or to the icon top or the box bottom (a vertical line, when it meets the icon or box width); any other end stays where the spec put it."""
    pts = [list(p) for p in c["points"]]
    for idx, nb in ((0, 1), (1, 0)):
        (px, py), (qx, qy) = pts[idx], pts[nb]
        hits = [(rect_dist(px, py, n["x"], n["y"], n["w"], node_height(n)), n) for n in spec.get("nodes", [])]
        hits = [h for h in hits if h[0] <= END_REACH]
        if not hits:
            continue
        n = min(hits, key=lambda h: h[0])[1]
        size, cx, top = n.get("size", 44), n["x"] + n["w"] / 2, n["y"] + 4
        if py == qy:
            if top <= py <= top + size:
                pts[idx][0] = cx - size / 2 if qx < px else cx + size / 2
        elif qy < py:
            if abs(px - cx) <= size / 2:
                pts[idx][1] = top
        elif abs(px - cx) <= n["w"] / 2:
            pts[idx][1] = n["y"] + node_height(n)
    return pts


# Preferred distance between neighbouring arrow ends on one side of a node.
PORT_GAP = 20


def port_band(n, side):
    """Return (centre, usable length) of the side of a node that arrow ends spread along."""
    size, x, y, w = n.get("size", 44), n["x"], n["y"], n["w"]
    if side in ("left", "right"):
        return y + 4 + size / 2, size
    return x + w / 2, size if side == "top" else w - 16


def nudge_off_titles(spec, nodes, paths):
    """Slide an end segment that runs through a group title sideways, just clear of the title, while it still lands on the icon.

    A node in the first row of a group sits right under the group title, so a centred arrow into its top crosses the title; a short sideways move keeps both readable, where moving the nodes would unbalance the group."""
    titles = [group_title_box(g) for g in spec.get("groups", []) if g.get("label")]
    for ei, e in enumerate(spec.get("edges", [])):
        a, z, _, _ = edge_ends(spec, e)
        pts = paths[ei]
        if len(pts) < 3:
            continue
        for idx, nb, nid in ((0, 1, a), (-1, -2, z)):
            n = nodes.get(nid)
            if not n:
                continue
            (px, py), (qx, qy) = pts[idx], pts[nb]
            axis = 0 if px == qx else 1
            seg = (min(px, qx) - 1, min(py, qy) - 1, abs(qx - px) + 2, abs(qy - py) + 2)
            for t in titles:
                if not overlaps(seg, t):
                    continue
                size = n.get("size", 44)
                centre = n["x"] + n["w"] / 2 if axis == 0 else n["y"] + 4 + size / 2
                lo, hi = centre - size / 2 + 4, centre + size / 2 - 4
                for new in (t[axis] + t[2 + axis] + 4, t[axis] - 4):
                    if lo <= new <= hi:
                        pts[idx][axis] = pts[nb][axis] = new
                        break
                break


def route(spec):
    """Return (points per edge, warnings) with every arrow end placed on its node.

    Ends on one side of a node are its ports; ends that start at the same coordinate share a port (a fan from one trunk). The ports of a side are spread PORT_GAP apart, centred on the icon (left, right, top) or on the box (bottom), keeping the order the spec gives them; the corner next to a moved end moves with it, so segments stay axis-aligned. A straight two-point edge moves as a whole, so the node at its other end must sit level with the port. Then each end is pulled onto the drawn part of the node: the icon's side or top, or the box bottom under the label and sublines, END_GAP short so the arrowhead shows."""
    nodes = {n["id"]: n for n in spec.get("nodes", [])}
    paths = [[list(p) for p in e["points"]] for e in spec.get("edges", [])]
    groups, warns = {}, []
    for ei, e in enumerate(spec.get("edges", [])):
        a, z, _, _ = edge_ends(spec, e)
        pts = paths[ei]
        for idx, nb, nid in ((0, 1, a), (-1, -2, z)):
            if nid not in nodes:
                continue
            (px, py), (qx, qy) = pts[idx], pts[nb]
            if py == qy:
                side, coord = ("left" if qx < px else "right"), py
            else:
                side, coord = ("top" if qy < py else "bottom"), px
            groups.setdefault((nid, side), []).append((coord, ei, idx))
    locked = set()
    for (nid, side), ends in sorted(groups.items(), key=lambda kv: -len({c for c, _, _ in kv[1]})):
        coords = sorted({c for c, _, _ in ends})
        centre, length = port_band(nodes[nid], side)
        gap = PORT_GAP if len(coords) < 2 else min(PORT_GAP, (length - 4) / (len(coords) - 1))
        slot = {c: centre + (i - (len(coords) - 1) / 2) * gap for i, c in enumerate(coords)}
        axis = 1 if side in ("left", "right") else 0
        for c, ei, idx in ends:
            pts, new = paths[ei], slot[c]
            if len(pts) == 2:
                if ei in locked:
                    if abs(pts[0][axis] - new) > 1:
                        warns.append(f"edge {ei}: straight arrow cannot sit centred on both {nid!r} and its other end; move one node level with the other")
                    continue
                pts[0][axis] = pts[1][axis] = new
                locked.add(ei)
            else:
                nb = 1 if idx == 0 else -2
                pts[idx][axis] = pts[nb][axis] = new
    nudge_off_titles(spec, nodes, paths)
    for ei, e in enumerate(spec.get("edges", [])):
        a, z, _, _ = edge_ends(spec, e)
        pts = paths[ei]
        for idx, nb, nid in ((0, 1, a), (-1, -2, z)):
            n = nodes.get(nid)
            if not n:
                continue
            (px, py), (qx, qy) = pts[idx], pts[nb]
            size, x, y, w = n.get("size", 44), n["x"], n["y"], n["w"]
            cx, top = x + w / 2, y + 4
            if py == qy:
                pts[idx][0] = cx - size / 2 - END_GAP if qx < px else cx + size / 2 + END_GAP
                if not top <= py <= top + size:
                    warns.append(f"edge {ei}: end at y={py} misses the icon of {nid!r}")
            elif qy < py:
                pts[idx][1] = top - END_GAP
            else:
                pts[idx][1] = y + node_height(n) + END_GAP
    return paths, warns


# Keys of the optional `facts` object; they describe the deployment and are never inferred (services only replaces the derived count).
FACT_KEYS = ("region", "azs", "services")
# A title longer than this many characters gets the smaller heading size (the shell reads data-len).
LONG_TITLE = 44
# A main description longer than this many characters is set at the smaller main size instead of the large size.
LONG_INTRO = 220
# Icons of the services, region and Availability Zones facts: the AWS Cloud group icon, the Region group icon and the VPC group icon (the icon set has no Availability Zone icon).
SERVICES_ICON, REGION_ICON, AZ_ICON = "group-aws-cloud", "group-region", "group-virtual-private-cloud-vpc"
# Resource icons whose names do not start with their service's name in the icon index (the VPC features are named "Amazon VPC ..." while the service is "Amazon Virtual Private Cloud").
SERVICE_ALIAS = {"Amazon VPC": "Amazon Virtual Private Cloud"}


def service_key(icon, index):
    """Name of the AWS service an icon stands for, or None for an icon that is no service.

    A `group` icon is a boundary (AWS Cloud, Region, VPC, subnet, account, Auto Scaling group ...) and an icon of the `general-icons` category is a generic actor (user, server, internet): neither counts. A `service` icon is its own service. A `resource` icon belongs to the longest service whose name begins its name (an S3 bucket and S3 Vectors are both Amazon Simple Storage Service), else to the alias of its first two words, else to its first two words."""
    e = index.get(icon)
    if not e or e["kind"] == "group" or e["category"] == "general-icons":
        return None
    if e["kind"] == "service":
        return e["name"]
    names = [v["name"] for v in index.values() if v["kind"] == "service" and e["name"].startswith(v["name"] + " ")]
    if names:
        return max(names, key=len)
    head = " ".join(e["name"].split()[:2])
    return SERVICE_ALIAS.get(head, head)


def service_count(spec, index):
    """Number of distinct AWS services the drawing's icons stand for: the icons of the nodes and of the groups that carry a service icon (an ECS or EKS cluster box), each service once however many icons or nodes show it."""
    icons = [n.get("icon") for n in spec.get("nodes", [])]
    icons += [g.get("icon", GROUP_STYLES[g["type"]][4]) for g in spec.get("groups", []) if g.get("type") in GROUP_STYLES]
    return len({k for k in (service_key(i, index) for i in icons if i) if k})


def validate_facts(facts):
    """Errors of the `facts` object: region a non-empty string, azs a positive integer, no other key."""
    if not isinstance(facts, dict):
        return ["facts: must be an object such as {\"region\": \"ap-southeast-1\", \"azs\": 2}"]
    errs = [f"facts: unknown key {k!r}; the keys are {', '.join(FACT_KEYS)}" for k in facts if k not in FACT_KEYS]
    if "region" in facts and (not isinstance(facts["region"], str) or not facts["region"].strip()):
        errs.append("facts: 'region' must be a non-empty string such as 'ap-southeast-1'")
    for key in ("azs", "services"):
        if key in facts and (isinstance(facts[key], bool) or not isinstance(facts[key], int) or facts[key] < 1):
            errs.append(f"facts: '{key}' must be a positive whole number")
    return errs


def validate(spec, index):
    errors, warns = [], []
    canvas = spec["canvas"]
    for key in ("title", "intro", "subintro"):
        if key in spec and not isinstance(spec[key], str):
            errors.append(f"{key}: must be a string")
    if "facts" in spec:
        fact_errors = validate_facts(spec["facts"])
        errors += fact_errors
        given = spec["facts"].get("services") if isinstance(spec["facts"], dict) else None
        if given is not None and not fact_errors:
            derived = service_count(spec, index)
            if given != derived:
                warns.append(f"facts.services is {given} but the drawing's icons count {derived} AWS services; the page shows {given}, so confirm the override is intended")
    if spec.get("subintro") and not spec.get("intro"):
        warns.append("subintro without intro: the muted sub description would stand alone; write the intro first")
    flows = {}
    for f in spec.get("flows", []):
        if not FLOW_ID.match(f.get("id", "")):
            errors.append(f"flow id {f.get('id')!r} must match [a-z][a-z0-9-]*")
        elif f["id"] in flows:
            errors.append(f"duplicate flow id {f['id']!r}")
        flows[f.get("id")] = f
    ids = {}
    for kind in ("pools", "nodes"):
        for e in spec.get(kind, []):
            if e.get("id") in ids:
                errors.append(f"duplicate id {e.get('id')!r} ({kind[:-1]})")
            ids[e.get("id")] = kind
    for n in spec.get("nodes", []):
        if n.get("icon") not in index:
            errors.append(f"node {n.get('id')!r}: unknown icon {n.get('icon')!r}")
    for g in spec.get("groups", []):
        if g.get("type") not in GROUP_STYLES:
            errors.append(f"group {g.get('label')!r}: unknown type {g.get('type')!r}")
            continue
        icon = g.get("icon", GROUP_STYLES[g["type"]][4])
        if icon and icon not in index:
            errors.append(f"group {g.get('label')!r}: unknown icon {icon!r}")
        if g.get("label"):
            # Title at 13px semibold (7 units per char), subtitle at 12px (6.5) after an 8-unit gap, from the label offset.
            title_w = GROUP_STYLES[g["type"]][5] + 7 * len(g["label"]) + (8 + 6.5 * len(g["sub"]) if g.get("sub") else 0)
            if title_w > g.get("w", 0) - 6:
                warns.append(f"group {g['label']!r}: title and subtitle are wider than w={g.get('w')}")
    for kind in ("edges", "labels", "badges"):
        for e in spec.get(kind, []):
            if kind == "edges" and not e.get("flow"):
                continue
            if e.get("flow") not in flows:
                errors.append(f"{kind[:-1]}: unknown flow {e.get('flow')!r}")
    for kind in ("edges", "trunks", "connectors"):
        for i, e in enumerate(spec.get(kind, [])):
            pts = e.get("points", [])
            if len(pts) < 2:
                errors.append(f"{kind[:-1]} {i}: needs at least 2 points")
            if kind == "connectors" and len(pts) != 2:
                errors.append(f"connector {i}: needs exactly 2 points")
            for a, b in zip(pts, pts[1:]):
                if a[0] != b[0] and a[1] != b[1]:
                    errors.append(f"{kind[:-1]} {i}: segment {a}->{b} is not axis-aligned")
            if kind == "edges":
                for end in ("from", "to"):
                    if end in e and e[end] not in ids:
                        errors.append(f"edge {i}: {end} {e[end]!r} is not a node or pool id")
    boxes = []
    for n in spec.get("nodes", []):
        box = (n["x"], n["y"], n["w"], node_height(n))
        boxes.append((n["id"], box))
        if box[0] < 0 or box[1] < 0 or box[0] + box[2] > canvas["w"] or box[1] + box[3] > canvas["h"]:
            errors.append(f"node {n['id']!r} extends past the {canvas['w']}x{canvas['h']} canvas")
    for i, (ida, a) in enumerate(boxes):
        for idb, b in boxes[i + 1:]:
            if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                errors.append(f"nodes {ida!r} and {idb!r} overlap")
    for n in spec.get("nodes", []):
        size = n.get("size", 44)
        if len(n["label"]) * 7 > n["w"]:
            warns.append(f"node {n['id']!r}: label {n['label']!r} is wider than w={n['w']}")
        for s in n.get("sub", []):
            if len(s) * 6.2 > n["w"]:
                warns.append(f"node {n['id']!r}: subline {s!r} is wider than w={n['w']}")
        if size > n["w"]:
            warns.append(f"node {n['id']!r}: icon size {size} is wider than w={n['w']}")
    for p in spec.get("pools", []):
        for line in p.get("lines", []):
            if len(line) * 6.6 > p["w"] - 24:
                warns.append(f"pool {p['id']!r}: line {line!r} is wider than the pool")
    for e in spec.get("nodes", []) + [p for p in spec.get("pools", []) if p.get("clickable", True)]:
        d = e.get("detail")
        if not d:
            warns.append(f"{e['id']!r}: clickable but has no detail")
        elif len(d) != 3:
            warns.append(f"{e['id']!r}: detail should be [title, aws service, text]")
    near = [("rect", n["x"], n["y"], n["w"], node_height(n)) for n in spec.get("nodes", [])]
    near += [("rect", p["x"], p["y"], p["w"], p["h"]) for p in spec.get("pools", [])]
    near += [("edge", g["x"], g["y"], g["w"], g["h"]) for g in spec.get("groups", [])]
    for i, e in enumerate(spec.get("edges", [])):
        pts = e.get("points", [])
        for label, pt in (("start", pts[:1]), ("end", pts[-1:])):
            for px, py in pt:
                if near and min((rect_dist if k == "rect" else edge_dist)(px, py, *r) for k, *r in near) > 8:
                    warns.append(f"edge {i} {label} ({px},{py}) is more than 8px from any node, pool or group edge")
    for f in spec.get("flows", []):
        if not f.get("caption"):
            warns.append(f"flow {f.get('id')!r} has no caption; its chip shows an empty caption")
    panel_errors, panel_warns = validate_panels(spec, index)
    errors += panel_errors
    warns += panel_warns
    texts = [spec.get("title", ""), spec.get("intro", ""), spec.get("subintro", "")]
    texts += [spec["facts"]["region"]] if isinstance(spec.get("facts"), dict) and isinstance(spec["facts"].get("region"), str) else []
    texts += [t for e in spec.get("nodes", []) + spec.get("pools", []) for t in e.get("detail", [])]
    texts += [n.get("label", "") for n in spec.get("nodes", [])] + [t["text"] for t in spec.get("labels", []) + spec.get("texts", [])]
    texts += [f.get(k, "") for f in spec.get("flows", []) for k in ("label", "lead", "caption")]
    texts += panel_texts(spec.get("panels", []))
    if "hint" in spec:
        warns.append("the spec field 'hint' is no longer read and can be deleted")
    if any(BAD_DASH.search(t) for t in texts if isinstance(t, str)):
        warns.append("text contains an en or em dash; use the ASCII hyphen")
    if not errors:
        warns += layout_warnings(spec)
    return errors, warns


def num(v):
    return str(int(v)) if float(v) == int(v) else f"{v:g}"


def symbol_for(icon_id, index, prefix="i"):
    """Symbol markup of an icon. The drawing uses the prefix i; the panels sprite uses p, so no id appears twice in the page."""
    svg = (ICONS / index[icon_id]["path"]).read_text(encoding="utf-8")
    root = re.search(r"<svg\b[^>]*>", svg)
    view_box = re.search(r'viewBox="([^"]+)"', root.group(0)).group(1)
    inner = svg[root.end():svg.rindex("</svg>")]
    if prefix != "i":
        # ids inside the artwork (clip paths, gradients) would repeat those of the same icon in the drawing
        for inner_id in set(re.findall(r'\bid="([^"]+)"', inner)):
            inner = inner.replace(f'id="{inner_id}"', f'id="{prefix}-{inner_id}"').replace(f"url(#{inner_id})", f"url(#{prefix}-{inner_id})").replace(f'href="#{inner_id}"', f'href="#{prefix}-{inner_id}"')
    return f'<symbol id="{prefix}-{icon_id}" viewBox="{view_box}">{inner}</symbol>'


def flow_letter(i):
    """Letter label of the flow at 0-based position i: A, B, ... Z, AA, AB, ..."""
    n, s = i + 1, ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def step_labels(spec):
    """Label of every flow arrow by edge index: the flow letter plus the 1-based position in its flow (A1, A2, ...). A plain arrow has none."""
    letters = {f["id"]: flow_letter(i) for i, f in enumerate(spec.get("flows", []))}
    seen, out = {}, {}
    for i, e in enumerate(spec.get("edges", [])):
        fid = e.get("flow")
        if fid:
            seen[fid] = seen.get(fid, 0) + 1
            out[i] = f"{letters[fid]}{seen[fid]}"
    return out


# Badge pill: 20 high like the old circle; it widens past 20 for a label that would not fit (12px bold, about 8.8 units a character, measured).
BADGE_H = 20


def badge_w(text):
    return max(BADGE_H, 9 * len(text) + 6)


def badge_path(x, y, text):
    w, r = badge_w(text), BADGE_H / 2
    return f"M {num(x - w / 2 + r)} {num(y - r)} H {num(x + w / 2 - r)} A {r:g} {r:g} 0 0 1 {num(x + w / 2 - r)} {num(y + r)} H {num(x - w / 2 + r)} A {r:g} {r:g} 0 0 1 {num(x - w / 2 + r)} {num(y - r)} Z"


def build_svg(spec, index):
    cw, ch = spec["canvas"]["w"], spec["canvas"]["h"]
    flows = {f["id"]: (flow_letter(i), f) for i, f in enumerate(spec.get("flows", []))}
    steps = step_labels(spec)
    used, out = [], []

    def use(icon, x, y, size):
        if icon not in used:
            used.append(icon)
        out.append(f'<use href="#i-{icon}" x="{num(x)}" y="{num(y)}" width="{size}" height="{size}"></use>')

    out.append(f'<rect width="{cw}" height="{ch}" fill="#FFFFFF"></rect>')
    for g in spec.get("groups", []):
        fill, stroke, dash, label_color, default_icon, label_dx = GROUP_STYLES[g["type"]]
        x, y, w, h = g["x"], g["y"], g["w"], g["h"]
        if g["type"] == "highlight":
            out.append(f'<rect class="bedbox" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"></rect>')
        else:
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            out.append(f'<rect class="grp" x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash_attr}></rect>')
        icon = g.get("icon", default_icon)
        if icon:
            use(icon, x, y, 26)
        if g.get("label"):
            sub = f'<tspan class="gs" dx="8">{escape(g["sub"])}</tspan>' if g.get("sub") else ""
            out.append(f'<text class="gl" x="{x + label_dx}" y="{y + 17}" fill="{label_color}">{escape(g["label"])}{sub}</text>')
    for t in spec.get("trunks", []):
        out.append(f'<path class="trunk" d="{path_d(t["points"])}"></path>')
    for c in spec.get("connectors", []):
        (x1, y1), (x2, y2) = snap_connector(spec, c)
        out.append(f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" stroke="#7D8998" stroke-width="1.2" stroke-dasharray="2 3"></line>')
    for p in spec.get("pools", []):
        x, y, w, h, color = p["x"], p["y"], p["w"], p["h"], p.get("color", "#2563EB")
        out.append(f'<g class="node" data-id="{escape(p["id"])}" tabindex="0" role="button">' if p.get("clickable", True) else "<g>")
        out.append(f'<rect class="poolbox" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"></rect>')
        out.append(f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2" fill="{escape(color)}"></rect>')
        out.append(f'<text class="nl" x="{x + 16}" y="{y + 22}" fill="{escape(color)}">{escape(p["title"])}</text>')
        if p.get("note"):
            out.append(f'<text class="ns" x="{x + 98}" y="{y + 22}">{escape(p["note"])}</text>')
        for i, line in enumerate(p.get("lines", [])):
            out.append(f'<text class="ns2" x="{x + 16}" y="{y + 44 + 18 * i}">{escape(line)}</text>')
        out.append("</g>")
    for n in spec.get("nodes", []):
        x, y, w, size = n["x"], n["y"], n["w"], n.get("size", 44)
        h, cx, icon_y = node_height(n), x + w / 2, y + 4
        out.append(f'<g class="node" data-id="{escape(n["id"])}" tabindex="0" role="button">')
        out.append(f'<rect class="hit" x="{num(x)}" y="{y}" width="{w}" height="{h}" rx="6"></rect>')
        use(n["icon"], cx - size / 2, icon_y, size)
        ly = icon_y + size + 15
        out.append(f'<text class="nl" x="{num(cx)}" y="{num(ly)}" text-anchor="middle">{escape(n["label"])}</text>')
        for i, s in enumerate(n.get("sub", [])):
            out.append(f'<text class="ns" x="{num(cx)}" y="{num(ly + 13 * (i + 1))}" text-anchor="middle">{escape(s)}</text>')
        out.append("</g>")
    for t in spec.get("texts", []):
        out.append(f'<text class="{escape(t.get("class", "ns2"))}" x="{t["x"]}" y="{t["y"]}" text-anchor="{t.get("anchor", "start")}">{escape(t["text"])}</text>')
    paths, _ = route(spec)
    plain = False
    for i, e in enumerate(spec.get("edges", [])):
        fid = e.get("flow")
        mid = f"m-{fid}" if fid else "m-plain"
        marks = ""
        if e.get("start"):
            marks += f' marker-start="url(#{mid})"'
        if e.get("end", True):
            marks += f' marker-end="url(#{mid})"'
        dash = f' stroke-dasharray="{dash_fit(paths[i], e.get("end", True))}"' if e.get("dashed") else ""
        if not fid:
            # A plain arrow belongs to no flow: grey, always shown, outside the chips and the step walk.
            plain = True
            out.append(f'<path class="plain" fill="none" stroke="{PLAIN_COLOR}" stroke-width="1.6" d="{path_d(paths[i])}"{marks}{dash}></path>')
            continue
        a, z, ag, zg = (escape(v, quote=True) for v in edge_ends(spec, e))
        ends = f' data-from="{a}" data-to="{z}"' + (f' data-from-group="{ag}"' if ag else "") + (f' data-to-group="{zg}"' if zg else "")
        out.append(f'<path class="flow f-{fid}" data-e="{i}" data-step="{steps[i]}"{ends} d="{path_d(paths[i])}"{marks}{dash}></path>')
    for t, ei in attach(spec, paths, "labels"):
        fid = t["flow"]
        out.append(f'<g class="flow f-{fid} fl" data-e="{ei}"><rect class="flbox"></rect><text class="flabel c-{fid}" x="{num(t["x"])}" y="{num(t["y"])}" text-anchor="{t.get("anchor", "start")}">{escape(t["text"])}</text></g>')
    for b, ei in attach(spec, paths, "badges"):
        fid = b["flow"]
        # a badge written for a flow with no arrow has no step to name, so it shows the flow letter
        text = steps.get(ei, flows[fid][0])
        out.append(f'<g class="flow f-{fid} badge" data-e="{ei}"><path d="{badge_path(b["x"], b["y"], text)}" class="bg b-{fid}"></path><text x="{num(b["x"])}" y="{num(b["y"] + 4)}" text-anchor="middle" class="bt">{text}</text></g>')
    markers = "".join(
        f'<marker id="m-{fid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" class="mk-{fid}"></path></marker>'
        for fid in flows
    )
    if plain:
        markers += f'<marker id="m-plain" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{PLAIN_COLOR}"></path></marker>'
    defs ="<defs>" + "".join(symbol_for(i, index) for i in used) + markers + "</defs>"
    head = f'<svg id="dia" viewBox="0 0 {cw} {ch}" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="{escape(spec.get("title", "AWS diagram"), quote=True)}">'
    return head + defs + "\n".join(out) + "</svg>"


def path_d(points):
    d = f"M {num(points[0][0])} {num(points[0][1])}"
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        d += f" H {num(bx)}" if ay == by else f" V {num(by)}"
    return d


DASH = (7, 5)
# How far the back of the arrowhead sits behind the line end: marker refX 8 of 10, markerWidth 6, stroke 2.2.
HEAD_BACK = 8 * 0.6 * 2.2


def dash_fit(points, head):
    """Dash pattern stretched so the line starts with a dash at the node and a dash runs into the back of the arrowhead.

    A fixed pattern starts or ends in a gap on most lengths, which leaves the line detached from its icon or the head floating; the pattern is scaled by at most half a period to fit a whole number of periods instead."""
    period = sum(DASH)
    span = path_len(points) - (HEAD_BACK + DASH[0] / 2 if head else DASH[0])
    k = span / max(1, round(span / period)) / period
    return f"{num(round(DASH[0] * k, 2))} {num(round(DASH[1] * k, 2))}"


def path_len(points):
    return sum(abs(bx - ax) + abs(by - ay) for (ax, ay), (bx, by) in zip(points, points[1:]))


def seg_dist(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    return rect_dist(px, py, min(ax, bx), min(ay, by), abs(bx - ax), abs(by - ay))


def label_box(t):
    """Approximate box of a flow label: 12px semibold at about 6.6 units per character."""
    w = 6.6 * len(t["text"])
    x = t["x"] - {"start": 0, "middle": w / 2, "end": w}[t.get("anchor", "start")]
    return x, t["y"] - 10, w, 13


def attach(spec, paths, kind):
    """Return (item, arrow index) for each label or badge, the item moved with the arrow segment it was written next to.

    Routing slides arrow ends onto ports, so a spec segment can end up some units away from where it was written; a label or badge left at its spec coordinates then sits on the wrong side of its own arrow or next to another flow's arrow. Each item is matched to the nearest segment of its flow in the spec points, and shifted across that segment by the distance routing moved it: a horizontal segment moves the item up or down, a vertical one left or right. The arrow index lets hovering a node keep its arrows' labels."""
    edges = spec.get("edges", [])
    out = []
    for item in spec.get(kind, []):
        if "text" in item:
            bx, by, bw, bh = label_box(item)
            px, py = bx + bw / 2, by + bh / 2
        else:
            px, py = item["x"], item["y"]
        best = [(seg_dist(px, py, a, b), i, k) for i, e in enumerate(edges) if e.get("flow") == item["flow"] for k, (a, b) in enumerate(zip(e["points"], e["points"][1:]))]
        if not best:
            out.append((item, ""))
            continue
        _, i, k = min(best)
        (ax, ay), (bx, by) = edges[i]["points"][k], edges[i]["points"][k + 1]
        moved = dict(item)
        if ay == by:
            moved["y"] = item["y"] + paths[i][k][1] - ay
        else:
            moved["x"] = item["x"] + paths[i][k][0] - ax
        out.append((moved, i))
    return out


def overlaps(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def node_text_boxes(n):
    """Boxes of a node's icon, label and sublines, as drawn."""
    size, x, y, w = n.get("size", 44), n["x"], n["y"], n["w"]
    cx, ly = x + w / 2, y + 4 + size + 15
    boxes = [(cx - size / 2, y + 4, size, size), (cx - 3.5 * len(n["label"]), ly - 11, 7 * len(n["label"]), 14)]
    boxes += [(cx - 3.1 * len(s), ly + 13 * (i + 1) - 10, 6.2 * len(s), 13) for i, s in enumerate(n.get("sub", []))]
    return boxes


def group_title_box(g):
    dx = GROUP_STYLES[g["type"]][5]
    # Measured in the browser: the 13px title runs about 6.4 units a character, the 12px subtitle about 5.6.
    w = dx + 6.4 * len(g.get("label", "")) + (8 + 5.6 * len(g["sub"]) if g.get("sub") else 0)
    return g["x"], g["y"], w, 24


def layout_warnings(spec):
    """Warnings for a drawing a person would redraw: crowded or stacked arrows, labels over text or borders, lines through titles."""
    paths, warns = route(spec)
    edges = spec.get("edges", [])
    segs = [(i, a, b) for i, p in enumerate(paths) for a, b in zip(p, p[1:])]
    for k, (i, a, b) in enumerate(segs):
        for j, c, d in segs[k + 1:]:
            if i == j:
                continue
            if a[1] == b[1] and c[1] == d[1] and 0 < abs(a[1] - c[1]) < 8:
                lo, hi = max(min(a[0], b[0]), min(c[0], d[0])), min(max(a[0], b[0]), max(c[0], d[0]))
            elif a[0] == b[0] and c[0] == d[0] and 0 < abs(a[0] - c[0]) < 8:
                lo, hi = max(min(a[1], b[1]), min(c[1], d[1])), min(max(a[1], b[1]), max(c[1], d[1]))
            else:
                continue
            if hi - lo > 4:
                warns.append(f"edges {i} and {j} run side by side less than 8 apart; give each its own lane")
    for g in [g for g in spec.get("groups", []) if g.get("label")]:
        tb = group_title_box(g)
        for i, a, b in segs:
            if overlaps(tb, (min(a[0], b[0]) - 1, min(a[1], b[1]) - 1, abs(b[0] - a[0]) + 2, abs(b[1] - a[1]) + 2)):
                warns.append(f"edge {i} crosses the title of group {g['label']!r}")
    for t, _ in attach(spec, paths, "labels"):
        lb = label_box(t)
        for i, a, b in segs:
            if overlaps(lb, (min(a[0], b[0]) - 1, min(a[1], b[1]) - 1, abs(b[0] - a[0]) + 2, abs(b[1] - a[1]) + 2)):
                warns.append(f"label {t['text']!r} sits on the line of edge {i}; move it off the arrow")
                break
        for n in spec.get("nodes", []):
            if any(overlaps(lb, b) for b in node_text_boxes(n)):
                warns.append(f"label {t['text']!r} covers the icon or text of {n['id']!r}")
        for g in spec.get("groups", []):
            x, y, w, h = g["x"], g["y"], g["w"], g["h"]
            lines = [(x, y, w, 0.1), (x, y + h, w, 0.1), (x, y, 0.1, h), (x + w, y, 0.1, h)]
            if any(overlaps((lb[0] - 3, lb[1] - 3, lb[2] + 6, lb[3] + 6), l) for l in lines):
                warns.append(f"label {t['text']!r} sits on the border of group {g.get('label') or g['type']!r}; leave room between the arrow and the border")
            elif g.get("label") and overlaps(lb, group_title_box(g)):
                warns.append(f"label {t['text']!r} covers the title of group {g['label']!r}")
    steps, drawn = step_labels(spec), []
    for b, ei in attach(spec, paths, "badges"):
        text = steps.get(ei, "")
        box = (b["x"] - badge_w(text) / 2, b["y"] - BADGE_H / 2, badge_w(text), BADGE_H)
        if any(overlaps(box, o) for o in drawn):
            warns.append(f"badge {text!r} of flow {b['flow']!r} overlaps another badge; move one along its arrow")
        drawn.append(box)
        d = min((seg_dist(b["x"], b["y"], p, q) for p, q in zip(paths[ei], paths[ei][1:])), default=0) if ei != "" else 0
        if d > 2:
            warns.append(f"badge of flow {b['flow']!r} at ({num(b['x'])},{num(b['y'])}) sits {d:.0f} off its arrow; put it on the line")
    # A node fed by three or more arrows from one side reads best centred on the nodes at their far ends.
    nodes = {n["id"]: n for n in spec.get("nodes", [])}
    for nid, n in nodes.items():
        for end, far in (("to", "from"), ("from", "to")):
            others = [nodes[f[far]] for f in (dict(zip(("from", "to"), edge_ends(spec, e)[:2])) for e in edges) if f[end] == nid and f[far] in nodes]
            others = [o for o in others if (o["x"] + o["w"] / 2 < n["x"]) == (others[0]["x"] + others[0]["w"] / 2 < n["x"])]
            ys = sorted({o["y"] + 4 + o.get("size", 44) / 2 for o in others})
            if len(ys) >= 3:
                mid = (ys[0] + ys[-1]) / 2
                cy = n["y"] + 4 + n.get("size", 44) / 2
                if abs(cy - mid) > 80:
                    warns.append(f"node {nid!r} joins {len(ys)} nodes but sits {abs(cy - mid):.0f} off their middle; centre it, or centre it with its partner hub")
    return warns


def flow_css(spec):
    flows = spec.get("flows", [])
    flow_vars = " ".join(f"--{f['id']}:{f['color']};" for f in flows)
    rules = []
    for f in flows:
        i = f["id"]
        rules.append(f"path.f-{i}{{stroke:var(--{i})}} .mk-{i}{{fill:var(--{i})}} .c-{i}{{fill:var(--{i})}} .b-{i}{{fill:var(--{i})}} .f-{i} .flbox{{stroke:var(--{i})}}")
    rules.append(",".join(f'body[data-flow="{f["id"]}"] .f-{f["id"]}' for f in flows) + "{opacity:1;stroke-width:3.2}")
    rules.append(",".join(f'body[data-flow="{f["id"]}"] .f-{f["id"]} .flbox' for f in flows) + "{opacity:1}")
    return flow_vars, "\n".join(rules)


# Presentations a panel can name. Each maps to the function that builds the group of panels sharing it; a new presentation is one entry here and one matching section in the shell.
PRESENTATIONS = ("tabs", "story", "beside")
# The only presentation placed next to the drawing instead of under it, and the only one whose items may name a diagram step.
BESIDE = "beside"
STEP_NAME = re.compile(r"^[A-Z]+[1-9][0-9]*$")
ELEMENT_TYPES = ("paragraph", "list", "steps", "callout", "facts", "compare", "quote")
PANEL_ID = re.compile(r"^[a-z][a-z0-9-]*$")
ARCH_TITLE = "architecture explained"
# Panel layouts: grid fills two columns row by row under a full-width lead; rail puts each element's title in a left column.
LAYOUTS = ("grid", "rail")
# In a grid panel these elements take the full width; any other element takes one column, or both when it would stand alone in its row.
WIDE_ELEMENTS = ("callout", "compare", "facts")

# Lucide icons, fetched at render time and inlined as symbols so the page needs no network.
LUCIDE_VERSION = "1.73.0"
LUCIDE_URL = "https://cdn.jsdelivr.net/npm/lucide-static@" + LUCIDE_VERSION + "/icons/{name}.svg"
LUCIDE_PREFIX = "lucide:"
LUCIDE_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LUCIDE_LICENSE = SKILL / "assets" / "lucide-license.txt"
LUCIDE_TIMEOUT = 5
# A real Lucide icon is under 2 KB; anything larger is not one.
LUCIDE_MAX_BYTES = 65536
# Only these drawing elements and geometry attributes survive the sanitiser; the fetched file is untrusted.
LUCIDE_TAGS = ("path", "circle", "rect", "line", "polyline", "polygon", "ellipse")
LUCIDE_ATTRS = ("d", "cx", "cy", "r", "rx", "ry", "x", "y", "width", "height", "x1", "y1", "x2", "y2", "points")
# Characters path data and coordinates are made of; a value with any other character is dropped.
LUCIDE_VALUE = re.compile(r"^[0-9A-Za-z\s.,+\-]*$")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "panel"


def panel_ids(panels):
    """Id of every panel: its own `id`, else the slug of its title, made unique with a numeric suffix."""
    seen, out = set(), []
    for p in panels:
        base = p.get("id") or slug(str(p.get("title", "")))
        pid, k = base, 2
        while pid in seen:
            pid, k = f"{base}-{k}", k + 1
        seen.add(pid)
        out.append(pid)
    return out


def items_of(e):
    """Items of a list, steps or facts element; a plain string stands for an item with only text."""
    return [{"text": it} if isinstance(it, str) else it for it in e.get("items", [])]


def panel_texts(panels):
    """Every free text of the panels, for the dash check."""
    out = []

    def walk(v, key=None):
        if isinstance(v, str):
            if key not in ("type", "icon", "title_icon", "id", "presentation", "layout"):
                out.append(v)
        elif isinstance(v, list):
            for x in v:
                walk(x, key)
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, k)
    walk(panels)
    return out


def validate_panels(spec, index):
    errors, warns = [], []
    if "sections" in spec:
        errors.append("'sections' is no longer read: re-craft each section into a panel (a title and a list of elements, see references/spec-format.md) and move the per-flow captions into the `caption` of each flow")
    panels = spec.get("panels", [])
    if not isinstance(panels, list):
        return errors + ["'panels' must be a list"], warns
    ids = panel_ids([p for p in panels if isinstance(p, dict)])
    steps = set(step_labels(spec).values())
    for i, p in enumerate(panels):
        if not isinstance(p, dict):
            errors.append(f"panel {i}: must be an object")
            continue
        name = p.get("title") or f"#{i}"
        if not p.get("title"):
            errors.append(f"panel {i}: needs a title")
        if p.get("id") and not PANEL_ID.match(p["id"]):
            errors.append(f"panel {name!r}: id {p['id']!r} must match [a-z][a-z0-9-]*")
        if p.get("id") and ids[i] != p["id"]:
            errors.append(f"panel {name!r}: duplicate id {p['id']!r}")
        pres = p.get("presentation", "tabs")
        if pres not in PRESENTATIONS:
            errors.append(f"panel {name!r}: unknown presentation {pres!r}; use one of {', '.join(PRESENTATIONS)}")
        if p.get("layout", "grid") not in LAYOUTS:
            errors.append(f"panel {name!r}: unknown layout {p['layout']!r}; use one of {', '.join(LAYOUTS)}")
        els = p.get("elements")
        if not isinstance(els, list) or not els:
            errors.append(f"panel {name!r}: needs a non-empty list of elements")
            continue
        for j, e in enumerate(els):
            where = f"panel {name!r} element {j}"
            if not isinstance(e, dict) or e.get("type") not in ELEMENT_TYPES:
                errors.append(f"{where}: type must be one of {', '.join(ELEMENT_TYPES)}")
                continue
            errs, ws = validate_element(e, where, index, steps, pres == BESIDE)
            errors += errs
            warns += ws
        # elements are never reordered, so a paragraph after the first element is not the lead; a beside list mixes paragraphs between stepped items by design
        later = [j for j, e in enumerate(els) if j > 0 and isinstance(e, dict) and e.get("type") == "paragraph"]
        if later and pres != BESIDE:
            first = "" if isinstance(els[0], dict) and els[0].get("type") == "paragraph" else "; it has no lead, because its first element is not a paragraph"
            warns.append(f"panel {name!r}: paragraph at element {later[0]} is not the lead, elements keep the order written{first}; move it first if it carries the panel's main idea")
    if panels and not any(str(p.get("title", "")).strip().lower() == ARCH_TITLE for p in panels if isinstance(p, dict)):
        warns.append("no panel titled 'Architecture explained'; write it from the documents the diagram was drawn from")
    if not panels:
        warns.append("no panels; the page shows only the drawing")
    return errors, warns


def icon_problem(value, index):
    """What is wrong with a panel icon value, or None: an AWS icon id from the index, or lucide:<name>."""
    if not isinstance(value, str):
        return f"unknown icon {value!r}; give an AWS icon id or lucide:<name>"
    if value.startswith(LUCIDE_PREFIX):
        name = value[len(LUCIDE_PREFIX):]
        if not LUCIDE_NAME.match(name):
            return f"bad Lucide icon name {name!r}; write lucide:<name> with lowercase letters, digits and single hyphens, e.g. lucide:shield-check"
        return None
    return None if value in index else f"unknown icon {value!r}"


def validate_element(e, where, index, steps=frozenset(), beside=False):
    """Return (errors, warnings) of one element."""
    t, errs, warns = e["type"], [], []

    def need_text(obj, ctx, keys=("text",)):
        for k in keys:
            if not isinstance(obj.get(k), str) or not obj[k].strip():
                errs.append(f"{ctx}: needs a non-empty {k!r}")

    def icon_ok(obj, ctx, key="icon"):
        if obj.get(key) is not None:
            problem = icon_problem(obj[key], index)
            if problem:
                errs.append(f"{ctx}: {problem}")

    titled = isinstance(e.get("title"), str) and bool(e["title"].strip())
    if e.get("title_icon") is not None:
        if not titled:
            errs.append(f"{where}: 'title_icon' needs a 'title'; the icon is shown with the title")
        icon_ok(e, where, "title_icon")
    elif titled:
        warns.append(f"{where}: has a title but no 'title_icon'; add an AWS icon id or lucide:<name> where one fits")

    if t in ("paragraph", "callout"):
        need_text(e, where)
    elif t in ("list", "steps", "facts"):
        if not isinstance(e.get("items"), list) or not e["items"]:
            errs.append(f"{where}: needs a non-empty list of items")
        else:
            for k, it in enumerate(items_of(e)):
                ctx = f"{where} item {k}"
                if not isinstance(it, dict):
                    errs.append(f"{ctx}: must be an object or a string")
                    continue
                need_text(it, ctx, ("label", "value") if t == "facts" else ("text",))
                if t != "steps":
                    icon_ok(it, ctx)
                if "step" in it:
                    if not beside:
                        errs.append(f"{ctx}: 'step' only works in a panel with presentation 'beside', the one shown next to the diagram")
                    elif not isinstance(it["step"], str) or not STEP_NAME.match(it["step"]):
                        errs.append(f"{ctx}: step {it['step']!r} must be an arrow label such as 'A2'")
                    elif it["step"] not in steps:
                        errs.append(f"{ctx}: step {it['step']!r} names no flow arrow; the spec's arrows are {', '.join(sorted(steps)) or 'none (it has no flow edges)'}")
    elif t == "compare":
        for side in ("chosen", "rejected"):
            if not isinstance(e.get(side), dict):
                errs.append(f"{where}: needs a {side!r} object with a title and a text")
            else:
                need_text(e[side], f"{where} {side}", ("title", "text"))
    elif t == "quote":
        need_text(e, where, ("text", "source"))
        icon_ok(e, where)
    return errs, warns


def lucide_names(spec):
    """Names of the Lucide icons the panels draw, in first-use order: title icons, list and facts item icons, quote icons."""
    names = []

    def add(value):
        if isinstance(value, str) and value.startswith(LUCIDE_PREFIX):
            name = value[len(LUCIDE_PREFIX):]
            if LUCIDE_NAME.match(name) and name not in names:
                names.append(name)
    for p in spec.get("panels", []):
        for e in p.get("elements", []):
            add(e.get("title_icon"))
            if e["type"] == "quote":
                add(e.get("icon"))
            elif e["type"] in ("list", "facts"):
                for it in items_of(e):
                    add(it.get("icon"))
    return names


def lucide_cache_dir():
    """Per-user cache folder of sanitised icons, outside the repository; AWSKETCH_ICON_CACHE replaces it."""
    given = os.environ.get("AWSKETCH_ICON_CACHE")
    if given:
        return Path(given)
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    else:
        base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "awsketch" / "lucide" / LUCIDE_VERSION


def sanitise_lucide(text):
    """Return the drawing markup of a Lucide SVG, or None when the file is not a usable icon.

    The file is untrusted: it is parsed as XML and rebuilt from the allowed elements and geometry attributes only, so scripts, links, event handlers, styles and foreign objects never reach the page."""
    # No Lucide icon has a DOCTYPE; refusing one rules out entity tricks (expansion bombs) in the stdlib parser, which is the only parser allowed here.
    if len(text) > LUCIDE_MAX_BYTES or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        return None
    try:
        root = ET.fromstring(text)
    except (ET.ParseError, ValueError):
        return None
    if root.tag.rsplit("}", 1)[-1] != "svg":
        return None
    out = []
    for child in root:
        tag = child.tag.rsplit("}", 1)[-1] if isinstance(child.tag, str) else ""
        if tag not in LUCIDE_TAGS:
            continue
        attrs = "".join(f' {k}="{escape(v, quote=True)}"' for k, v in child.attrib.items() if k in LUCIDE_ATTRS and LUCIDE_VALUE.match(v))
        out.append(f"<{tag}{attrs}/>")
    return "".join(out) or None


def fetch_lucide(name):
    """Download one icon from the pinned Lucide release; None on any network or HTTP failure (offline and unknown name look the same)."""
    req = urllib.request.Request(LUCIDE_URL.format(name=name), headers={"User-Agent": "awsketch-render"})
    try:
        with urllib.request.urlopen(req, timeout=LUCIDE_TIMEOUT) as resp:
            return resp.read(LUCIDE_MAX_BYTES + 1).decode("utf-8")
    except (OSError, ValueError, http.client.HTTPException):
        return None


def load_lucide(names):
    """Return ({name: drawing markup}, warnings) for the Lucide icons the page uses.

    The cache is read first and its files are sanitised again on the way in. A missing icon is fetched unless AWSKETCH_OFFLINE=1, sanitised, then cached in its sanitised form. An icon that can be neither read nor fetched gets one warning and is left out; the page still renders."""
    cache, offline = lucide_cache_dir(), os.environ.get("AWSKETCH_OFFLINE") == "1"
    found, warns = {}, []
    for name in names:
        path, inner = cache / f"{name}.svg", None
        try:
            if path.is_file():
                inner = sanitise_lucide(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            inner = None
        if inner is None and not offline:
            raw = fetch_lucide(name)
            inner = sanitise_lucide(raw) if raw else None
            if inner:
                try:
                    cache.mkdir(parents=True, exist_ok=True)
                    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{inner}</svg>', encoding="utf-8")
                except OSError:
                    pass
        if inner:
            found[name] = inner
        else:
            why = "AWSKETCH_OFFLINE is set" if offline else "the fetch failed, the name is unknown or the file is unusable"
            warns.append(f"Lucide icon {name!r} is not in the cache ({cache}) and {why}; its element shows without the icon")
    return found, warns


def lucide_license_comment():
    """The Lucide licence as an HTML comment, for the page that inlines Lucide symbols."""
    text = LUCIDE_LICENSE.read_text(encoding="utf-8").strip().replace("-->", "- ->")
    return f"<!--\nlucide-static {LUCIDE_VERSION} - LICENSE\n\n{text}\n-->"


def lead_text(it):
    """Markup of an item: the bold lead, then the text."""
    lead = f"<b>{escape(it['lead'])}</b> " if it.get("lead") else ""
    return lead + escape(it.get("text", ""))


def wide_blocks(els, lead_i):
    """Indexes of the elements of a grid panel that take both columns: the wide types, and a one-column element left alone in its row (before a wide element or at the end), so no row holds content on one side only. The lead is not counted; it always spans."""
    out, pending = set(), None
    for i, e in enumerate(els):
        if i == lead_i:
            continue
        if e["type"] in WIDE_ELEMENTS:
            if pending is not None:
                out.add(pending)
                pending = None
            out.add(i)
        elif pending is None:
            pending = i
        else:
            pending = None
    if pending is not None:
        out.add(pending)
    return out


def build_panels(spec, index, lucide=None):
    """Return (panels region, beside region) as HTML.

    The panels region holds one hidden sprite of the icons every element uses, then one group per tabs or story presentation, in the order the presentations first appear; a spec with only beside panels gets the sprite alone there. The beside region is the panel list that sits next to the drawing, its divider and the phone launcher, empty when no panel is beside. `lucide` maps the name of each Lucide icon that could be loaded to its drawing markup; an icon missing from it is left out and its element shows without it."""
    panels = spec.get("panels", [])
    if not panels:
        return "", ""
    lucide = lucide or {}
    used, used_lucide = [], []
    # the flow of each arrow label, so a stepped item takes its flow's colour
    flow_by_step = {lb: spec["edges"][i]["flow"] for i, lb in step_labels(spec).items()}

    def stepped(it):
        """Attributes and pill of an item that names a diagram step; both empty for an item that does not."""
        s = it.get("step")
        if not s:
            return "", ""
        return f' class="has-step" data-step="{s}" tabindex="0" role="button" aria-pressed="false" style="--c:var(--{flow_by_step[s]})"', f'<span class="bs-st">{s}</span>'

    def lucide_svg(name, cls):
        if name not in used_lucide:
            used_lucide.append(name)
        return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#l-{name}"/></svg>'

    def icon(it):
        """Icon that leads a list row, a fact or a quote source; empty for no icon or a Lucide icon that could not be loaded."""
        v = it.get("icon")
        if not v:
            return ""
        if v.startswith(LUCIDE_PREFIX):
            name = v[len(LUCIDE_PREFIX):]
            return f'<span class="pn-ic pn-lt">{lucide_svg(name, "pn-lu")}</span>' if name in lucide else ""
        if v not in used:
            used.append(v)
        return f'<svg class="pn-ic" aria-hidden="true"><use href="#p-{v}"/></svg>'

    def title_tile(v):
        """The tile that carries an element title's icon: white for an AWS icon, soft grey for a Lucide line icon; empty when there is none to show, so no empty tile is left."""
        if not v:
            return ""
        if v.startswith(LUCIDE_PREFIX):
            name = v[len(LUCIDE_PREFIX):]
            return f'<span class="pn-ti">{lucide_svg(name, "pn-lu")}</span>' if name in lucide else ""
        if v not in used:
            used.append(v)
        return f'<span class="pn-ti pn-ta"><svg class="pn-tia" aria-hidden="true"><use href="#p-{v}"/></svg></span>'

    def element(e, lead=False, span=False):
        t = e["type"]
        if t == "paragraph":
            body = f'<p class="pn-el pn-para{" pn-lead" if lead else ""}">{escape(e["text"])}</p>'
        elif t == "callout":
            body = f'<p class="pn-el pn-callout">{escape(e["text"])}</p>'
        elif t == "list":
            body = '<ul class="pn-el pn-list">' + "".join(f"<li{stepped(it)[0]}>{stepped(it)[1]}{icon(it)}<div>{lead_text(it)}</div></li>" for it in items_of(e)) + "</ul>"
        elif t == "steps":
            # a step that names an arrow shows its arrow label in place of the running number
            body = '<ol class="pn-el pn-steps">' + "".join(f'<li{stepped(it)[0]}>{stepped(it)[1] or f"""<span class="pn-n">{k}</span>"""}<div>{lead_text(it)}</div></li>' for k, it in enumerate(items_of(e), 1)) + "</ol>"
        elif t == "facts":
            body = '<ul class="pn-el pn-facts">' + "".join(f'<li{stepped(it)[0]}>{stepped(it)[1]}{icon(it)}<div><span class="pn-k">{escape(it["label"])}</span><span class="pn-v">{escape(it["value"])}</span></div></li>' for it in items_of(e)) + "</ul>"
        elif t == "compare":
            ch, rj = e["chosen"], e["rejected"]
            body = (f'<div class="pn-cmp"><div class="pn-ch"><span class="pn-tg">Chosen</span><b>{escape(ch["title"])}</b><p>{escape(ch["text"])}</p></div>'
                    f'<div class="pn-rj"><span class="pn-tg">Rejected</span><b>{escape(rj["title"])}</b><p>{escape(rj["text"])}</p></div></div>')
        else:
            body = f'<figure class="pn-el pn-quote"><blockquote>{escape(e["text"])}</blockquote><figcaption>{icon(e)}<span>{escape(e["source"])}</span></figcaption></figure>'
        title = f'<h3 class="pn-bt">{title_tile(e.get("title_icon"))}<span>{escape(e["title"])}</span></h3>' if e.get("title") else ""
        classes = "pn-blk" + (" pn-t" if title else "") + (" pn-lb" if lead else "") + (" pn-span" if span else "")
        return f'<div class="{classes}">{title}{body}</div>'

    def body(p, beside=False):
        """The elements of a panel in the order the author wrote them; a paragraph written first is the lead. A beside panel is too narrow for either layout, so it carries none and stacks."""
        els = p["elements"]
        # the lead is only a paragraph the author put first: moving a later one up would reorder the content, and a closing paragraph would open the panel
        lead_i = 0 if els[0]["type"] == "paragraph" else None
        layout = p.get("layout", "grid")
        wide = wide_blocks(els, lead_i) if layout == "grid" and not beside else set()
        blocks = "".join(element(e, i == lead_i, i in wide) for i, e in enumerate(els))
        attr = "" if beside else f' data-layout="{layout}"'
        return f'<div class="pn-body"{attr}>{blocks}</div>'

    def tabs(group):
        head = "".join(
            f'<button type="button" role="tab" class="pn-tab" id="tab-{pid}" aria-controls="tp-{pid}" aria-selected="{"true" if k == 0 else "false"}" tabindex="{0 if k == 0 else -1}">{escape(p["title"])}</button>'
            for k, (pid, p) in enumerate(group)
        )
        panes = "".join(
            f'<div role="tabpanel" class="pn-pane" id="tp-{pid}" aria-labelledby="tab-{pid}" tabindex="0"{"" if k == 0 else " hidden"}>{body(p)}</div>'
            for k, (pid, p) in enumerate(group)
        )
        return f'<section class="pn-group" data-pres="tabs" aria-label="Panels"><div class="pn-tabs" role="tablist" aria-label="Panels">{head}</div>{panes}</section>'

    def story(group):
        toc = "".join(f'<li><a href="#p-{pid}"><b>{k}</b>{escape(p["title"])}</a></li>' for k, (pid, p) in enumerate(group, 1))
        secs = "".join(f'<section class="pn-sec" id="p-{pid}" aria-labelledby="h-{pid}"><h2 id="h-{pid}" tabindex="-1">{escape(p["title"])}</h2>{body(p)}</section>' for pid, p in group)
        return f'<section class="pn-group" data-pres="story" aria-label="Story"><nav aria-label="Contents"><ol class="pn-toc">{toc}</ol></nav>{secs}</section>'

    def side(group):
        """The list beside the drawing. One chip per stepped item (the phone sheet moves between items with them), then every panel as a card; the header row, the chips and the launcher show on a phone only."""
        marks = [it["step"] for _, p in group for e in p["elements"] for it in items_of(e) if e["type"] in ("list", "steps", "facts") and it.get("step")]
        chips = "".join(f'<button type="button" class="bs-chip" data-step="{s}" aria-pressed="false" style="--c:var(--{flow_by_step[s]})">{s}</button>' for s in marks)
        chips = f'<div class="bs-chips" id="bs-chips" role="group" aria-label="Steps">{chips}</div>' if chips else ""
        secs = "".join(f'<section class="bs-pn" aria-labelledby="bh-{pid}"><h2 class="bs-pt" id="bh-{pid}">{escape(p["title"])}</h2>{body(p, True)}</section>' for pid, p in group)
        top = (f'<div class="bs-top"><div class="bs-hd"><span class="bs-ttl" id="bs-ttl">{escape(group[0][1]["title"])}</span><span class="bs-cnt" id="bs-cnt"></span></div>'
               '<button type="button" class="tool media" id="bs-x" aria-label="Close the panels"><svg class="ic" aria-hidden="true"><use href="#i-chevron-down"/></svg></button></div>')
        return (f'<aside class="bs" id="bs" aria-label="Panels beside the diagram">{top}{chips}<div class="bs-in" id="bs-in" role="region" aria-label="Panels" tabindex="0">{secs}</div></aside>'
                '<div class="bs-div" id="bs-div" role="separator" aria-orientation="vertical" aria-label="Resize the panel list" tabindex="0"></div>'
                '<button type="button" class="tool" id="bs-open" aria-expanded="false" aria-controls="bs"><svg class="ic" aria-hidden="true"><use href="#i-chevron-down"/></svg><span>Panels</span></button>')

    builders = {"tabs": tabs, "story": story}
    groups = {}
    for pid, p in zip(panel_ids(panels), panels):
        groups.setdefault(p.get("presentation", "tabs"), []).append((pid, p))
    beside = groups.pop(BESIDE, [])
    html = "".join(builders[pres](group) for pres, group in groups.items())
    beside_html = side(beside) if beside else ""
    symbols = "".join(symbol_for(i, index, "p") for i in used) + "".join(f'<symbol id="l-{n}" viewBox="0 0 24 24">{lucide[n]}</symbol>' for n in used_lucide)
    # the Lucide licence travels with the Lucide symbols, once
    notice = lucide_license_comment() if used_lucide else ""
    sprite = notice + '<svg aria-hidden="true" style="display:none"><defs>' + symbols + "</defs></svg>"
    if not html:
        return sprite, beside_html
    return f'<div class="panels">{sprite}{html}</div>', beside_html


def flow_caption(f):
    """Caption of a pressed chip as an attribute value: the markup of the bold lead and the text, escaped for the attribute."""
    return escape(lead_text({"lead": f.get("lead", ""), "text": f.get("caption", "")}), quote=True)


def build_facts(spec, index):
    """The facts line under the title as HTML, with the hidden sprite of its icons; empty when there is nothing to show.

    Services come from the drawing (service_count) unless the spec's `facts.services` overrides the count; region and Availability Zones come only from the spec's `facts`. Each fact is an icon, a numeral or name in bold, and a label."""
    facts = spec.get("facts") or {}
    items = []
    n = facts.get("services") or service_count(spec, index)
    if n and SERVICES_ICON in index:
        items.append((SERVICES_ICON, f"<b>{n}</b> AWS {'service' if n == 1 else 'services'}"))
    if facts.get("region") and REGION_ICON in index:
        items.append((REGION_ICON, f"<b>{escape(facts['region'].strip())}</b>"))
    if facts.get("azs") and AZ_ICON in index:
        # the phone shows the short label so the facts stay on one row; the full words stay in the page for a screen reader
        items.append((AZ_ICON, f'<b>{facts["azs"]}</b> <span class="az-l">Availability {"Zone" if facts["azs"] == 1 else "Zones"}</span><span class="az-s" aria-hidden="true">{"AZ" if facts["azs"] == 1 else "AZs"}</span>'))
    if not items:
        return ""
    lis = "".join(f'<li><svg class="ic" aria-hidden="true"><use href="#h-{icon}"/></svg><span>{text}</span></li>' for icon, text in items)
    sprite = '<svg aria-hidden="true" style="display:none"><defs>' + "".join(symbol_for(icon, index, "h") for icon, _ in items) + "</defs></svg>"
    return f'<ul class="hd-f" aria-label="Facts">{lis}</ul>{sprite}'


def render(spec, index, lucide=None):
    flow_vars, flow_rules = flow_css(spec)
    detail = {e["id"]: e["detail"] for e in spec.get("pools", []) + spec.get("nodes", []) if e.get("detail") and e.get("clickable", True)}
    chips = "\n    ".join(
        f'<button class="chip" id="f-{f["id"]}" data-f="{f["id"]}" data-caption="{flow_caption(f)}" aria-pressed="false" aria-label="Flow {flow_letter(i)}: {escape(f["label"], quote=True)}"><i style="background:var(--{f["id"]})"></i><span class="n">{flow_letter(i)}</span><span class="t">{escape(f["label"])}</span></button>'
        for i, f in enumerate(spec.get("flows", []))
    )
    panels_html, beside_html = build_panels(spec, index, lucide)
    slots = {
        "title": escape(spec.get("title", "AWS diagram")),
        "intro": escape(spec.get("intro", "")),
        "subintro": escape(spec.get("subintro", "")),
        "headlen": "long" if len(spec.get("title", "AWS diagram")) > LONG_TITLE else "short",
        "introlen": "long" if len(spec.get("intro", "")) > LONG_INTRO else "short",
        "headsolo":"" if spec.get("intro") or spec.get("subintro") else " solo",
        "facts": build_facts(spec, index),
        "flow_vars": flow_vars,
        "flow_rules": flow_rules,
        "chips": chips,
        "svg": build_svg(spec, index),
        "panels": panels_html,
        "beside": beside_html,
        "stage": " has-bs" if beside_html else "",
        "detail_map": json.dumps(detail, ensure_ascii=False, indent=2).replace("</", "<\\/"),
    }
    page = SHELL.read_text(encoding="utf-8")
    for key, value in slots.items():
        page = page.replace("{{" + key + "}}", value)
    return page


def main():
    ap = argparse.ArgumentParser(description="Render an AWS deployment diagram page from a JSON spec.")
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--output")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--list-icons", action="store_true")
    args = ap.parse_args()
    index = load_index()
    if args.list_icons:
        for i, e in index.items():
            print(f"{i}\t{e['kind']}\t{e['category'] or '-'}\t{e['name']}")
        return 0
    if not args.spec or not (args.check or args.output):
        ap.error("give a spec and either -o <page.html> or --check")
    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read spec: {exc}", file=sys.stderr)
        return 1
    for key, value in SPEC_DEFAULTS.items():
        spec.setdefault(key, value)
    try:
        errors, warns = validate(spec, index)
    except (KeyError, TypeError, ValueError) as exc:
        print(f"error: malformed spec ({type(exc).__name__}: {exc})", file=sys.stderr)
        return 1
    for w in warns:
        print("warning: " + w, file=sys.stderr)
    for e in errors:
        print("error: " + e, file=sys.stderr)
    if errors:
        print(f"{len(errors)} error(s), {len(warns)} warning(s)", file=sys.stderr)
        return 1
    if args.check:
        print(f"ok: 0 errors, {len(warns)} warning(s)")
        return 0
    lucide, lucide_warns = load_lucide(lucide_names(spec))
    for w in lucide_warns:
        print("warning: " + w, file=sys.stderr)
    Path(args.output).write_text(render(spec, index, lucide), encoding="utf-8")
    print(f"wrote {args.output} ({len(warns) + len(lucide_warns)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
