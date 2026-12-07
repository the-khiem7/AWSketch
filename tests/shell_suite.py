"""Characterization suite for awsketch/assets/shell.html.

Run: uv run --with playwright python tests/shell_suite.py [--only a,b] [--baseline-write | --baseline-compare]
See tests/README.md. It asserts what the shell does today; it is not a spec of what it should do.
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
RENDER = ROOT / "awsketch" / "scripts" / "render.py"
TEMP = ROOT / ".temp"
SUITE = TEMP / "suite"
BASE = TEMP / "baseline"
ATLANTIC = Path(os.environ["AWSK_ATLANTIC_SPEC"]) if os.environ.get("AWSK_ATLANTIC_SPEC") else None
CHANNEL = os.environ.get("AWSK_BROWSER_CHANNEL", "msedge")

SPECS = [
    ("ecommerce", ROOT / "examples" / "ecommerce-on-aws" / "ecommerce-on-aws.json"),
    ("plain-arrows", ROOT / "tests" / "fixtures" / "plain-arrows.json"),
    ("atlantic", ATLANTIC),
]
FIXTURES = ROOT / "tests" / "fixtures"
LUCIDE_CACHE = SUITE / "lucide-cache"
BROWSER_ARGS = ["--disable-gpu", "--disable-gpu-rasterization", "--disable-lcd-text", "--font-render-hinting=none",
                "--num-raster-threads=1", "--disable-partial-raster", "--disable-skia-runtime-opts", "--force-color-profile=srgb"]
SIZES = [(1440, 900), (1100, 800), (1280, 600), (390, 800)]
GF_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")
PLAIN_RGB = "rgb(125, 137, 152)"


# ---------------------------------------------------------------- helpers

def lucide_env():
    """Point the renderer at a fresh copy of the Lucide fixtures and keep it off the network, so no render in the suite needs a connection."""
    shutil.rmtree(LUCIDE_CACHE, ignore_errors=True)
    shutil.copytree(FIXTURES / "lucide", LUCIDE_CACHE)
    os.environ["AWSKETCH_ICON_CACHE"] = str(LUCIDE_CACHE)
    os.environ["AWSKETCH_OFFLINE"] = "1"


def renderer():
    """The renderer module, for the checks that call its functions."""
    if str(RENDER.parent) not in sys.path:
        sys.path.insert(0, str(RENDER.parent))
    import render as rr
    return rr


def norm(s):
    return " ".join((s or "").split())


def until(fn, pred, msg, timeout=3.0):
    end = time.time() + timeout
    v = None
    while True:
        v = fn()
        if pred(v):
            return v
        if time.time() > end:
            raise AssertionError(f"timeout waiting for {msg}; last value: {v!r}")
        time.sleep(0.06)


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def ev(pg, js, arg=None):
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)


def count(pg, sel):
    return ev(pg, "s=>document.querySelectorAll(s).length", sel)


def opacities(pg, sel):
    return ev(pg, "s=>[...document.querySelectorAll(s)].map(e=>+getComputedStyle(e).opacity)", sel)


def flow_ids(pg):
    return ev(pg, "[...document.querySelectorAll('.chip')].map(c=>c.dataset.f).filter(Boolean)")


def step_name(pg, k):
    """Name of step k (1-based) of the current walk as the page words it: the arrow label and the length of its own flow, e.g. 'A2 of 5'."""
    return ev(pg, """k=>{const f=document.body.dataset.flow,all=[...document.querySelectorAll('path.flow')].filter(p=>p.dataset.step),
      hs=f?all.filter(p=>p.classList.contains('f-'+f)):all,p=hs[k-1],fc=[...p.classList].find(c=>c.startsWith('f-'));
      return p.dataset.step+' of '+all.filter(q=>q.classList.contains(fc)).length}""", k)


def pressed(pg):
    return ev(pg, "[...document.querySelectorAll('.chip')].filter(c=>c.getAttribute('aria-pressed')==='true').map(c=>c.dataset.f)")


def cls(pg, sel, name):
    return ev(pg, "([s,n])=>document.querySelector(s).classList.contains(n)", [sel, name])


def txt(pg, sel):
    return ev(pg, "s=>document.querySelector(s).textContent", sel)


def attr(pg, sel, name):
    return ev(pg, "([s,n])=>document.querySelector(s).getAttribute(n)", [sel, name])


def rect(pg, sel):
    return ev(pg, "s=>{const r=document.querySelector(s).getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}}", sel)


def active(pg):
    return ev(pg, "(()=>{const a=document.activeElement;return a?(a.id||a.getAttribute('data-id')||a.tagName.toLowerCase()):null})()")


def active_node(pg):
    return ev(pg, "(()=>{const a=document.activeElement;return a&&a.classList.contains('node')?a.dataset.id:null})()")


def press_chip(pg, f):
    # on a phone the chips are the rows of a list under the flow button; open it first
    if ev(pg, "matchMedia('(max-width:700px)').matches") and not ev(pg, "document.querySelector('#flowlist').classList.contains('open')"):
        pg.locator("#flowbtn").click()
    pg.locator("#f-all" if not f else f"#f-{f}").click()


def hscroll(pg):
    return ev(pg, "({d:document.documentElement.scrollWidth,b:document.body.scrollWidth,w:document.documentElement.clientWidth,iw:innerWidth})")


def no_hscroll(pg, label):
    s = hscroll(pg)
    check(s["d"] <= s["w"] and s["b"] <= s["w"], f"sideways scroll at {label}: {s}")


def pick_node(pg, ids):
    """scroll a node to the middle of the window; return (id, x, y) of the first one that is not covered."""
    for nid in ids[:25]:
        x, y, ok = ev(pg, """id=>{const n=document.querySelector('.node[data-id="'+CSS.escape(id)+'"]');n.scrollIntoView({block:'center',inline:'center'});
          const r=n.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return [x,y,!!(t&&t.closest('.node')&&t.closest('.node')===n)]}""", nid)
        if ok:
            return nid, x, y
    raise AssertionError("no uncovered node to point at")


def edge_nodes(pg):
    """ids of nodes that have at least one flow arrow, in document order."""
    return ev(pg, """(()=>{const o=[];document.querySelectorAll('path.flow').forEach(p=>[p.dataset.from,p.dataset.to].forEach(x=>{
      if(x&&!o.includes(x)&&document.querySelector('.node[data-id="'+CSS.escape(x)+'"]'))o.push(x)}));return o})()""")


TOOLS = ["fitbtn", "motion", "neon", "neutral", "dl"]


def clickable_nodes(pg):
    return ev(pg, "[...document.querySelectorAll('.node')].map(n=>n.dataset.id).filter(id=>D[id])")


class Env:
    def __init__(self, browser, spec, scenario):
        self.browser, self.spec, self.scenario = browser, spec, scenario
        self.errors, self.ctxs, self.gf = [], [], []

    def open(self, w=1440, h=900, url=None, instant=False, net=False, ctx=None, init=None):
        """net=True leaves the network alone (the font checks) and records every request to the two Google Fonts hosts in self.gf."""
        ctx = ctx or self.browser.new_context(viewport={"width": w, "height": h})
        if init:
            ctx.add_init_script(init)
        if instant:
            # screenshots only: smooth scrolls of the shell land at once, so no frame is captured mid-scroll
            ctx.add_init_script("""(()=>{const fix=o=>o&&typeof o==='object'?Object.assign({},o,{behavior:'instant'}):o;
              for(const P of [Element.prototype,window]){for(const m of ['scrollBy','scrollTo','scroll']){const f=P[m];if(f)P[m]=function(...a){return f.apply(this,a.map(fix))}}}
              const si=Element.prototype.scrollIntoView;Element.prototype.scrollIntoView=function(o){return si.call(this,fix(o))}})()""")

        def handle(route):
            u = route.request.url
            if u.startswith(("file:", "data:", "about:", "blob:")):
                route.continue_()
            else:
                route.fulfill(status=200, content_type="text/css", body="")
        if not net:
            ctx.route("**/*", handle)
        pg = ctx.new_page()
        pg.on("request", lambda r: self.gf.append(r.url) if any(h_ in r.url for h_ in GF_HOSTS) else None)
        pg.set_default_timeout(8000)
        tag = f"{self.spec['name']}/{self.scenario}"
        pg.on("pageerror", lambda x: self.errors.append(f"{tag} pageerror: {x}"))
        pg.on("console", lambda m: self.errors.append(f"{tag} console.{m.type}: {m.text}") if m.type == "error" else None)
        pg.goto(url or self.spec["html"].as_uri())
        pg.wait_for_load_state("load")
        pg.evaluate("document.fonts?document.fonts.ready.then(()=>1):1")
        self.ctxs.append(ctx)
        return pg

    def close(self):
        for c in self.ctxs:
            try:
                c.close()
            except Exception:
                pass


# ---------------------------------------------------------------- scenarios

def sc_chips(e):
    pg = e.open()
    fids = flow_ids(pg)
    check(fids, "no flow chips")
    total = count(pg, "path.flow")
    check(pressed(pg) == [""], f"All not pressed on load: {pressed(pg)}")
    check(ev(pg, "document.body.dataset.flow") is None, "body has data-flow on load")
    until(lambda: opacities(pg, "path.flow"), lambda v: all(o == 1 for o in v), "all arrows opacity 1 on load")
    check(int(attr(pg, "#scrub", "max")) == total, "scrub max is not the arrow count on load")
    intro = norm(txt(pg, "#cap"))
    # a chip carries its caption as markup in data-caption; the page shows its text in #cap
    lis = ev(pg, "[...document.querySelectorAll('.chip[data-f]')].filter(c=>c.dataset.f).map(c=>{const d=document.createElement('div');d.innerHTML=c.dataset.caption;return d.textContent})")
    for i, f in enumerate(fids):
        press_chip(pg, f)
        check(pressed(pg) == [f], f"pressed chips after pressing {f}: {pressed(pg)}")
        check(ev(pg, "document.body.dataset.flow") == f, f"body data-flow is not {f}")
        mine = count(pg, f"path.flow.f-{f}")
        check(int(attr(pg, "#scrub", "max")) == mine, f"scrub max for {f} is not {mine}")
        check(attr(pg, "#scrub", "value") in ("0", None) or ev(pg, "+document.querySelector('#scrub').value") == 0, "scrub not at 0")

        def st():
            return {"on": opacities(pg, f"path.flow.f-{f}"), "off": opacities(pg, f"path.flow:not(.f-{f})")}
        until(st, lambda v: all(o == 1 for o in v["on"]) and all(o < 0.5 for o in v["off"]),
              f"flow {f} at full opacity and the others dimmed")
        check(count(pg, ".node.lit") > 0, f"no lit node for {f}")
        want = norm(lis[i]) if i < len(lis) else ""
        check(norm(txt(pg, "#cap")) == want, f"caption for {f}: {norm(txt(pg, '#cap'))!r} != {want!r}")
    # pressing the pressed chip: stays pressed, restarts the walk at overview (it does not toggle off)
    f = fids[0]
    press_chip(pg, f)
    pg.locator("#nx").click()
    check(ev(pg, "+document.querySelector('#scrub').value") == 1, "walk did not start")
    press_chip(pg, f)
    check(pressed(pg) == [f], "pressing the pressed chip changed the pressed chip (shell keeps it pressed)")
    check(ev(pg, "+document.querySelector('#scrub').value") == 0, "scrub not back at 0 after re-pressing the chip")
    check(not cls(pg, ".sheet", "walk"), "still walking after re-pressing the chip")
    # All returns to the overview
    press_chip(pg, "")
    check(pressed(pg) == [""], "All not pressed")
    check(ev(pg, "document.body.dataset.flow") is None, "data-flow stays after All")
    until(lambda: opacities(pg, "path.flow"), lambda v: all(o == 1 for o in v), "all arrows back to opacity 1")
    check(int(attr(pg, "#scrub", "max")) == total, "scrub max not back to the arrow count")
    check(norm(txt(pg, "#cap")) == intro, "caption not back to the intro")
    check(count(pg, ".node.lit") == 0, "lit nodes remain after All")


def walk_mode(pg, f):
    press_chip(pg, f)
    sel = f"path.flow.f-{f}" if f else "path.flow"
    n = count(pg, sel)
    check(n >= 1, "no arrows to walk")
    check(int(attr(pg, "#scrub", "max")) == n, "scrub max != arrow count")
    base = norm(txt(pg, "#cap"))
    check(ev(pg, "document.querySelector('#pv').disabled"), "Back enabled at overview")
    check(not ev(pg, "document.querySelector('#nx').disabled"), "Next disabled at overview")
    js = """()=>({sv:+document.querySelector('#scrub').value,walk:document.querySelector('.sheet').classList.contains('walk'),
      hop:document.querySelector('#hop').textContent,cap:document.querySelector('#cap').textContent,
      pvd:document.querySelector('#pv').disabled,nxd:document.querySelector('#nx').disabled,
      now:document.querySelectorAll('path.flow.now').length,past:document.querySelectorAll('path.flow.past').length})"""
    hops = set()
    for k in range(1, n + 1):
        pg.locator("#nx").click()
        s = ev(pg, js)
        check(s["sv"] == k and s["walk"], f"step {k}: scrub/walk state {s}")
        check(s["hop"].startswith(f"Arrow {step_name(pg, k)}: "), f"step {k}: hop text {s['hop']!r}")
        if not f:
            check(s["hop"].endswith(")"), f"step {k}: All-mode hop text lacks the flow name: {s['hop']!r}")
        hops.add(s["hop"])
        check(s["now"] == 1 and s["past"] == k - 1, f"step {k}: now/past = {s['now']}/{s['past']}")
        check(not s["pvd"], f"step {k}: Back disabled")
        check(s["nxd"] == (k == n), f"step {k}: Next disabled={s['nxd']}")
        check(norm(s["cap"]) == base, f"step {k}: caption changed to {norm(s['cap'])!r} (shell keeps it, the step text is in #hop)")
        idx = ev(pg, "s=>[...document.querySelectorAll(s)].findIndex(p=>p.classList.contains('now'))", sel)
        check(idx == k - 1, f"step {k}: current arrow is index {idx}")
        if k in (1, (n + 1) // 2, n):
            def op():
                return opacities(pg, sel)
            until(op, lambda v: all((abs(o - (1 if i == k - 1 else 0.4 if i < k - 1 else 0)) < 0.03) for i, o in enumerate(v)),
                  f"step {k}: now=1, past=.4, later=0")
    check(len(hops) == n, f"hop texts not distinct per step: {len(hops)} of {n}")
    # bounds at the last step: Next does nothing
    check(ev(pg, "document.querySelector('#nx').disabled"), "Next enabled at last step")
    ev(pg, "document.querySelector('#nx').click()")
    check(ev(pg, "+document.querySelector('#scrub').value") == n, "Next moved past the last step")
    # Back walks down one at a time
    if n > 1:
        pg.locator("#pv").click()
        check(ev(pg, "+document.querySelector('#scrub').value") == n - 1, "Back from last did not go to n-1")
        check(txt(pg, "#hop").startswith(f"Arrow {step_name(pg, n - 1)}: "), "hop text after Back")
        check(not ev(pg, "document.querySelector('#nx').disabled"), "Next still disabled after Back")
    # scrubber jumps
    mid = (n + 1) // 2
    pg.locator("#scrub").fill(str(mid))
    check(txt(pg, "#hop").startswith(f"Arrow {step_name(pg, mid)}: "), "scrubber jump to the middle")
    pg.locator("#scrub").fill(str(n))
    check(ev(pg, "document.querySelector('#nx').disabled"), "Next enabled after scrubbing to the end")
    pg.locator("#scrub").fill("1")
    check(txt(pg, "#hop").startswith(f"Arrow {step_name(pg, 1)}: "), "scrubber jump to 1")
    check(ev(pg, "document.querySelector('#pv').disabled") is False, "Back disabled at step 1")
    # Back at step 1 returns to the overview (chip stays pressed)
    pg.locator("#pv").click()
    check(ev(pg, "+document.querySelector('#scrub').value") == 0 and not cls(pg, ".sheet", "walk"), "Back from step 1 is not the overview")
    check(ev(pg, "document.querySelector('#pv').disabled"), "Back enabled at overview after Back")
    check(pressed(pg) == [f], "chip changed by Back")
    until(lambda: opacities(pg, sel), lambda v: all(o == 1 for o in v), "pressed flow back to full opacity")
    # scrubber to 0 and Escape also return to the overview
    pg.locator("#scrub").fill("1")
    pg.locator("#scrub").fill("0")
    check(not cls(pg, ".sheet", "walk") and ev(pg, "+document.querySelector('#scrub').value") == 0, "scrub 0 is not the overview")
    pg.locator("#nx").click()
    pg.keyboard.press("Escape")
    check(not cls(pg, ".sheet", "walk") and ev(pg, "+document.querySelector('#scrub').value") == 0, "Escape did not leave the walk")


def sc_walk(e):
    pg = e.open()
    fids = flow_ids(pg)
    f = next((x for x in fids if count(pg, f"path.flow.f-{x}") >= 2), fids[0])
    walk_mode(pg, f)
    walk_mode(pg, "")


def sc_hover(e):
    pg = e.open()
    ids = edge_nodes(pg)
    check(ids, "no node with arrows")
    nid, x, y = pick_node(pg, ids)
    links = ev(pg, """id=>{const ps=[...document.querySelectorAll('path.flow')];const mine=ps.filter(p=>p.dataset.from===id||p.dataset.to===id).map(p=>p.dataset.e);
      return {mine,all:ps.map(p=>p.dataset.e)}}""", nid)
    mine = links["mine"]
    others = [d for d in links["all"] if d not in mine]
    check(mine, "hovered node has no arrows")
    pg.mouse.move(x, y)
    until(lambda: cls(pg, ".sheet", "nb"), bool, "neighbourhood class on hover")
    st = ev(pg, """([id,mine])=>{const q=s=>[...document.querySelectorAll(s)];const m=new Set(mine);
      return {me:q('.node.me').map(n=>n.dataset.id),link:q('path.flow.link').map(p=>p.dataset.e),
        lbl:q('.fl.link,.badge.link').map(g=>g.dataset.e),
        wantLbl:q('.fl,.badge').filter(g=>m.has(g.dataset.e)).length}}""", [nid, mine])
    check(nid in st["me"], "hovered node is not .me")
    check(sorted(st["link"]) == sorted(mine), f"linked arrows {st['link']} != its arrows {mine}")
    check(len(st["lbl"]) == st["wantLbl"], "labels and badges of its arrows are not all linked")

    def ops():
        return ev(pg, """([mine])=>{const m=new Set(mine),f=(s,i)=>[...document.querySelectorAll(s)].filter(e=>m.has(e.dataset.e)===i).map(e=>+getComputedStyle(e).opacity);
          return {a:f('path.flow',true),b:f('path.flow',false),la:f('.fl,.badge',true),lb:f('.fl,.badge',false)}}""", [mine])
    until(ops, lambda v: all(o == 1 for o in v["a"] + v["la"]) and all(o < 0.2 for o in v["b"] + v["lb"]),
          "its arrows and labels at 1, the others dimmed")
    until(lambda: ev(pg, "[...document.querySelectorAll('.fl.link .flbox')].map(r=>+getComputedStyle(r).opacity)"),
          lambda v: all(o == 1 for o in v), "label box shown on linked labels")
    until(lambda: ev(pg, "[...document.querySelectorAll('.node')].filter(n=>!n.classList.contains('me')&&!n.classList.contains('near')).map(n=>+getComputedStyle(n).opacity)"),
          lambda v: all(o < 0.5 for o in v), "unrelated nodes dimmed")
    pg.mouse.move(1439, 899)
    until(lambda: cls(pg, ".sheet", "nb"), lambda v: not v, "neighbourhood off after leaving")
    check(count(pg, ".me,.near,.link") == 0, "marker classes remain after leaving")
    until(lambda: opacities(pg, "path.flow"), lambda v: all(o == 1 for o in v), "arrows restored after leaving")
    # keyboard focus does the same
    pg.locator(f'.node[data-id="{nid}"]').focus()
    until(lambda: cls(pg, ".sheet", "nb"), bool, "neighbourhood on focus")
    check(count(pg, "path.flow.link") == len(mine), "focus: linked arrows differ")
    ev(pg, "document.activeElement.blur()")
    until(lambda: cls(pg, ".sheet", "nb"), lambda v: not v, "neighbourhood off after blur")
    # while walking, hover does not light a neighbourhood
    pg.locator("#nx").click()
    pg.mouse.move(x, y)
    pg.wait_for_timeout(250)
    check(not cls(pg, ".sheet", "nb"), "neighbourhood shown while walking")
    check(ev(pg, "document.querySelector('.sheet').classList.contains('walk')"), "walk lost on hover")


def sc_card(e):
    pg = e.open()
    ids = clickable_nodes(pg)
    check(len(ids) >= 2, "fewer than two clickable nodes")
    nid, x, y = pick_node(pg, ids)

    def card():
        return ev(pg, """()=>{const p=document.querySelector('#pop');return {hidden:p.hidden,h:p.querySelector('h2').textContent,aws:p.querySelector('.aws').textContent,
          p:p.querySelector('p').textContent,sel:[...document.querySelectorAll('.node.sel')].map(n=>n.dataset.id),role:p.getAttribute('role'),lab:p.getAttribute('aria-labelledby'),
          focus:document.activeElement===p.querySelector('.x')}}""")
    check(card()["hidden"], "card open on load")
    d = ev(pg, "id=>D[id]", nid)
    pg.mouse.click(x, y)
    c = card()
    check(not c["hidden"], "click did not open the card")
    check([c["h"], c["aws"], c["p"]] == d, f"card text {c} != detail {d}")
    check(nid in c["sel"], "clicked node not marked selected")
    check(c["role"] == "dialog" and c["lab"] == "pop-h", "dialog attributes")
    check(c["focus"], "focus not on the close button after opening")
    inside = ev(pg, "(()=>{const p=document.querySelector('#pop').getBoundingClientRect(),s=document.querySelector('.sheet').getBoundingClientRect();return p.left>=s.left-1&&p.top>=s.top-1&&p.right<=s.right+1})()")
    check(inside, "card sticks out of the sheet")
    for key in ("Tab", "Shift+Tab", "Tab"):
        pg.keyboard.press(key)
        check(card()["focus"], f"{key} moved focus out of the card")
    pg.keyboard.press("Escape")
    check(card()["hidden"], "Escape did not close the card")
    check(card()["sel"] == [], "selection remains after Escape")
    check(active_node(pg) == nid, f"focus after Escape is {active(pg)!r}, expected the node {nid!r}")
    pg.keyboard.press("Escape")
    check(card()["hidden"], "second Escape changed the card")
    # Enter and Space on a focused node
    for key in ("Enter", " "):
        pg.locator(f'.node[data-id="{nid}"]').focus()
        pg.keyboard.press(key)
        c = card()
        check(not c["hidden"] and [c["h"], c["aws"], c["p"]] == d, f"{key!r} did not open the card")
        check(c["focus"], f"{key!r}: focus not on close button")
        pg.keyboard.press("Escape")
        check(card()["hidden"] and active_node(pg) == nid, f"{key!r}: Escape did not close and refocus the node")
    # a second node swaps the card
    nid2, x2, y2 = pick_node(pg, [i for i in ids if i != nid])
    pg.mouse.click(x2, y2)
    c = card()
    check(not c["hidden"] and c["h"] == ev(pg, "id=>D[id][0]", nid2) and c["sel"] and nid not in c["sel"], f"second node did not replace the card: {c}")
    # the close button
    pg.locator("#pop .x").click()
    check(card()["hidden"] and active_node(pg) == nid2, "close button: hidden and node focused")
    # click outside closes
    pg.mouse.click(x2, y2)
    check(not card()["hidden"], "reopen")
    pg.locator("header h1").click()
    check(card()["hidden"], "click outside did not close the card")
    check(card()["sel"] == [], "selection remains after outside click")


def sc_pause(e):
    pg = e.open()
    fid = flow_ids(pg)[0]
    press_chip(pg, fid)
    pg.mouse.move(1439, 899)
    check(count(pg, ".pkt") > 0, "no packets with a flow pressed")
    t = lambda: ev(pg, "document.querySelector('.sheet svg').getCurrentTime()")
    check(attr(pg, "#motion", "aria-pressed") == "false" and not cls(pg, "body", "still"), "motion not on at load")
    t1 = t()
    pg.wait_for_timeout(300)
    check(t() > t1 + 0.15, "SVG time does not advance before Pause")
    check(ev(pg, "getComputedStyle(document.querySelector('path.flow.on')).animationPlayState") == "running", "dashes not running before Pause")
    pg.locator("#motion").click()
    check(cls(pg, "body", "still") and attr(pg, "#motion", "aria-pressed") == "true", "Pause did not set body.still / aria-pressed")
    check(ev(pg, "document.querySelector('.sheet svg').animationsPaused()"), "SVG animations not paused")
    check(ev(pg, "getComputedStyle(document.querySelector('path.flow.on')).animationPlayState") == "paused", "dashes not paused")
    off = lambda: ev(pg, "getComputedStyle(document.querySelector('path.flow.on')).strokeDashoffset")
    pg.wait_for_timeout(200)  # a paused CSS animation settles its computed value on the next frame
    t2, o2 = t(), off()
    pg.wait_for_timeout(400)
    check(t() == t2, "packets keep moving while paused")
    check(off() == o2, "dashes keep marching while paused")
    # a step started while paused stays paused
    pg.locator("#nx").click()
    check(cls(pg, "body", "still"), "body.still lost on step")
    pg.locator("#motion").click()
    check(not cls(pg, "body", "still") and attr(pg, "#motion", "aria-pressed") == "false", "resume did not clear body.still")
    check(not ev(pg, "document.querySelector('.sheet svg').animationsPaused()"), "SVG animations still paused after resume")
    ta = t()
    pg.wait_for_timeout(300)
    check(t() > ta + 0.15, "SVG time does not advance after resume")


def sc_night(e):
    pg = e.open()
    bg = lambda: ev(pg, "getComputedStyle(document.body).backgroundColor")
    check(not cls(pg, "body", "night") and attr(pg, "#neon", "aria-pressed") == "false", "night on at load")
    check(bg() == "rgb(244, 246, 248)", f"light background {bg()}")
    check(ev(pg, "document.documentElement.dataset.theme") is None, "data-theme set at load")
    pg.locator("#neon").click()
    check(cls(pg, "body", "night") and attr(pg, "#neon", "aria-pressed") == "true", "Night did not turn on")
    check(ev(pg, "document.documentElement.dataset.theme") == "dark", "data-theme not dark")
    check(bg() == "rgb(5, 7, 13)", f"night background {bg()}")
    check(count(pg, ".tile") > 0, "no icon tiles added in Night")
    check(ev(pg, "localStorage.getItem('awsk-night')") == "1", "choice not stored")
    sheet_bg = ev(pg, "getComputedStyle(document.querySelector('.sheet')).backgroundImage")
    check("radial-gradient" in sheet_bg, f"night sheet background {sheet_bg[:40]}")
    pg.reload()
    pg.wait_for_load_state("load")
    check(cls(pg, "body", "night") and attr(pg, "#neon", "aria-pressed") == "true", "Night lost after reload")
    check(ev(pg, "document.documentElement.dataset.theme") == "dark", "data-theme lost after reload")
    check(count(pg, ".tile") > 0, "no tiles after reload")
    pg.locator("#neon").click()
    check(not cls(pg, "body", "night") and ev(pg, "document.documentElement.dataset.theme") is None, "Night did not turn off")
    check(bg() == "rgb(244, 246, 248)", "light background not restored")
    pg.reload()
    pg.wait_for_load_state("load")
    check(not cls(pg, "body", "night"), "Night came back after reload although turned off")


def sc_icons(e):
    pg = e.open()
    ids = clickable_nodes(pg)
    check(bool(ids), "no clickable node to open the card")
    ev(pg, "id=>document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))", ids[0])
    check(not ev(pg, "document.querySelector('#pop').hidden"), "card did not open")
    # every control button of the chip bar tools, the player and the card holds a Lucide symbol that exists in the page
    rows = ev(pg, """()=>[...document.querySelectorAll('.tools .tool, #zoom #zin, #zoom #zout, #bar button, #pop button')].map(b=>{
      const u=b.querySelector('svg use'),h=u&&u.getAttribute('href');
      return {id:b.id||b.className,href:h,found:!!(h&&h.startsWith('#i-')&&document.querySelector('svg symbol'+h)),text:b.textContent.trim()}})""")
    check(len(rows) == 10, f"expected 10 control buttons, found {len(rows)}: {rows}")
    for r in rows:
        check(r["found"], f"{r['id']}: no svg use resolving to a symbol ({r['href']})")
        check(r["text"] == "", f"{r['id']}: control still holds text {r['text']!r}")
    syms = ev(pg, "[...document.querySelectorAll('body > svg > symbol')].map(s=>s.id)")
    used = {r["href"][1:] for r in rows} | {"i-play", "i-chevron-down"}
    check(set(syms) == used, f"sprite symbols {sorted(syms)} differ from the symbols used {sorted(used)}")
    # the tools fit the slim bar without overlap at two widths
    slim_tools(e, 1440, 900)
    slim_tools(e, 1100, 800)
    # Pause swaps its icon with the state
    href = lambda: ev(pg, "document.querySelector('#motion use').getAttribute('href')")
    check(href() == "#i-pause", "Pause shows the wrong icon while motion runs")
    pg.locator("#motion").click()
    check(href() == "#i-play", "Pause does not show the play icon while paused")
    pg.locator("#motion").click()
    check(href() == "#i-pause", "pause icon not restored")
    # no Unicode control glyph or dot in the page source
    src = e.spec["html"].read_text(encoding="utf-8")
    for bad in ("&#8645;", "&#10074;", "&#9790;", "&#9998;", "\u21c5", "\u275a", "\u263e", "\u270e", "\u00b7", "\\00B7", "\u00d7"):
        check(bad not in src, f"old control glyph {bad!r} still in the page")
    check(".n::after" not in src, "chip dot rule still in the page")
    # the shell's own comment for its control icons, plus one beside the panel symbols when the spec has Lucide panel icons
    want = 1 + (1 if renderer().lucide_names(spec_json(e)) else 0)
    check(src.count("Copyright (c) 2026 Lucide Icons and Contributors") == want, f"Lucide licence text: {src.count('Copyright (c) 2026 Lucide Icons and Contributors')} times, want {want}")


def apart(a, b, tol=0.5):
    return a["r"] <= b["l"] + tol or b["r"] <= a["l"] + tol or a["b"] <= b["t"] + tol or b["b"] <= a["t"] + tol


def inside(a, w, h, tol=0.5):
    return a["l"] >= -tol and a["t"] >= -tol and a["r"] <= w + tol and a["b"] <= h + tol


def within(a, o, tol=1.5):
    return a["l"] >= o["l"] - tol and a["t"] >= o["t"] - tol and a["r"] <= o["r"] + tol and a["b"] <= o["b"] + tol


def view_rect(pg):
    """the free area of the sheet: its content box, inside the border and the padding that holds the floating controls."""
    return ev(pg, """()=>{const s=document.querySelector('.sheet'),r=s.getBoundingClientRect(),c=getComputedStyle(s),p=k=>parseFloat(c[k]);
      return {l:r.left+s.clientLeft+p('paddingLeft'),t:r.top+s.clientTop+p('paddingTop'),r:r.left+s.clientLeft+s.clientWidth-p('paddingRight'),b:r.top+s.clientTop+s.clientHeight-p('paddingBottom')}}""")


def fit_state(pg):
    return ev(pg, """()=>{const s=document.querySelector('.sheet'),v=document.querySelector('.sheet>svg'),vb=v.viewBox.baseVal,r=v.getBoundingClientRect(),d=document.documentElement;
      return {w:r.width,h:r.height,vbw:vb.width,pct:document.querySelector('#zlevel').textContent,sx:s.scrollWidth-s.clientWidth,sy:s.scrollHeight-s.clientHeight,
        px:d.scrollWidth-d.clientWidth,py:d.scrollHeight-d.clientHeight,fit:document.body.classList.contains('fit'),
        pressed:document.querySelector('#fitbtn').getAttribute('aria-pressed'),zoomHidden:document.querySelector('#zoom').hidden}}""")


def centre_frac(pg):
    a = view_rect(pg)
    return ev(pg, """a=>{const v=document.querySelector('.sheet>svg').getBoundingClientRect(),cx=(a.l+a.r)/2,cy=(a.t+a.b)/2;
      return {fx:(cx-v.left)/v.width,fy:(cy-v.top)/v.height,bigx:v.width>a.r-a.l+2,bigy:v.height>a.b-a.t+2}}""", a)


def visible_node(pg, ids, skip=()):
    """(id, x, y) of a node whose centre is on screen inside the sheet view and not covered."""
    for nid in ids:
        if nid in skip:
            continue
        x, y, ok = ev(pg, """id=>{const n=document.querySelector('.node[data-id="'+CSS.escape(id)+'"]'),s=document.querySelector('.sheet'),v=s.getBoundingClientRect(),
          r=n.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);
          // the controls float over the sheet padding, so a node under them is not on screen
          const inView=x>v.left+s.clientLeft+64&&x<v.left+s.clientLeft+s.clientWidth-80&&y>v.top+s.clientTop+20&&y<v.top+s.clientTop+s.clientHeight-90;
          return [x,y,inView&&!!(t&&t.closest('.node')===n)]}""", nid)
        if ok:
            return nid, x, y
    raise AssertionError("no node on screen to point at")


def arrow_on_screen(pg):
    return ev(pg, """()=>{const p=document.querySelector('path.flow.now');if(!p)return false;const r=p.getBoundingClientRect(),s=document.querySelector('.sheet').getBoundingClientRect();
      const cx=r.left+r.width/2,cy=r.top+r.height/2;return cx>s.left&&cx<s.right&&cy>s.top&&cy<s.bottom&&r.right>s.left&&r.left<s.right&&r.bottom>s.top&&r.top<s.bottom}""")


def fit_wide(e, w, h):
    tag = f"{e.spec['name']} {w}x{h}"
    pg = e.open(w, h)
    chips = ev(pg, "[...document.querySelectorAll('.chip')].map(c=>c.id)")
    fids = flow_ids(pg)
    slim = {i: rect(pg, "#" + i) for i in chips}
    slim_bar, slim_sheet, slim_cb = rect(pg, "#bar"), rect(pg, ".sheet"), rect(pg, "#chipbar")
    check(len({round(r["t"]) for r in slim.values()}) == 1, f"{tag}: slim bar chips not on one row")
    st = fit_state(pg)
    check(not st["fit"] and st["pressed"] == "false" and st["zoomHidden"], f"{tag}: Fit on at load: {st}")
    check(attr(pg, "#fitbtn", "aria-label") and ev(pg, "document.querySelector('#fitbtn').dataset.tip"), f"{tag}: Fit button has no label or tip")
    check(ev(pg, "getComputedStyle(document.querySelector('#zoom')).display") == "none", f"{tag}: zoom group visible outside Fit")
    check(count(pg, "#railbtn") == 0, f"{tag}: #railbtn still in the page")
    pg.locator("#fitbtn").click()
    pg.mouse.move(w - 1, h - 1)
    pg.wait_for_timeout(300)
    st = fit_state(pg)
    check(st["fit"] and st["pressed"] == "true" and not st["zoomHidden"], f"{tag}: Fit did not turn on: {st}")
    vis = ev(pg, "['header','.panels'].map(s=>[...document.querySelectorAll(s)].filter(e=>getComputedStyle(e).display!=='none').length)")
    check(vis == [0, 0], f"{tag}: title or panels still shown in Fit: {vis}")
    check(max(st["sx"], st["sy"], st["px"], st["py"]) <= 1, f"{tag}: scroll in Fit at the whole-diagram scale: {st}")
    v, svg_r = view_rect(pg), rect(pg, ".sheet>svg")
    check(within(svg_r, v), f"{tag}: the whole diagram is not inside the diagram area: {svg_r} in {v}")
    z0 = st["w"] / st["vbw"]
    check(st["pct"] == f"{round(z0 * 100)}%", f"{tag}: level {st['pct']!r} for scale {z0:.4f}")
    check(abs(svg_r["w"] - (v["r"] - v["l"])) < 1.5 or abs(svg_r["h"] - (v["b"] - v["t"])) < 1.5, f"{tag}: the diagram touches neither side of its area: {svg_r} in {v}")
    # rail chips: one column at the left edge, top to bottom, squares that may shrink in height only
    r = {i: rect(pg, "#" + i) for i in chips}
    xs = {round(q["l"]) for q in r.values()}
    check(len(xs) == 1 and max(xs) < 24, f"{tag}: rail chips not one column at the left edge: {xs}")
    ys = [r[i]["t"] for i in chips]
    check(ys == sorted(ys) and len(set(ys)) == len(ys), f"{tag}: rail chips not top to bottom")
    check(all(abs(q["w"] - 32) < 1.5 and 24 - 0.5 <= q["h"] <= 32.5 for q in r.values()), f"{tag}: rail chips not 32 wide or not 24..32 high: {[(q['w'], q['h']) for q in r.values()]}")
    if len(chips) <= 10:
        check(all(abs(q["h"] - 32) < 1.5 for q in r.values()), f"{tag}: rail chips shrank although they fit")
    tools = {i: rect(pg, "#" + i) for i in TOOLS}
    zoomb = {i: rect(pg, "#" + i) for i in ("zout", "zlevel", "zin")}
    col = [tools[i] for i in TOOLS] + [zoomb["zout"], zoomb["zlevel"], zoomb["zin"]]
    # the tools and the zoom group are one vertical column at the right: Fit, Pause, Night, Neutral, Download, zoom out, level, zoom in
    check(max(q["r"] for q in col) - min(q["r"] for q in col) < 6 and min(q["l"] for q in col) > w * 0.9, f"{tag}: tools and zoom group not one column at the right edge: {col}")
    check([q["t"] for q in col] == sorted(q["t"] for q in col), f"{tag}: right column not Fit, Pause, Night, Neutral, Download, zoom out, level, zoom in from the top")
    check(max(q["b"] for q in col) <= h - 8, f"{tag}: right column does not fit the height: {col[-1]}")
    # every page control is mouse sized
    sizes = {i: rect(pg, "#" + i) for i in TOOLS + ["zout", "zlevel", "zin", "pv", "nx"]}
    check(all(q["w"] < 40 and q["h"] < 40 for q in list(sizes.values()) + list(r.values())), f"{tag}: a control is 40px or more: {[(k, q['w'], q['h']) for k, q in sizes.items() if q['w'] >= 40 or q['h'] >= 40]}")
    bar, sheet_r, svg_r = rect(pg, "#bar"), rect(pg, ".sheet"), rect(pg, ".sheet>svg")
    # no edge strips: the sheet spans the viewport but for a small gap, and nothing runs along the top
    check(sheet_r["l"] <= 8 and sheet_r["t"] <= 8 and sheet_r["r"] >= w - 8 and sheet_r["b"] >= h - 8, f"{tag}: the sheet does not reach the viewport edges: {sheet_r}")
    top = [(k, q) for k, q in {**r, **tools, **zoomb}.items() if q["t"] < 40]
    check(all(q["w"] < 60 for k, q in top), f"{tag}: a control spans the top edge: {top}")
    check(not any(q["l"] > r[chips[0]]["r"] + 4 and q["r"] < min(c["l"] for c in col) - 4 for k, q in top), f"{tag}: a control sits between the left chips and the right column at the top: {top}")
    # at the whole-diagram scale the left chips, the right column, the player and the diagram do not overlap each other
    items = {**{i: r[i] for i in chips}, **tools, **zoomb, "bar": bar, "svg": svg_r}
    names = list(items)
    for i, a in enumerate(names):
        check(inside(items[a], w, h), f"{tag}: {a} outside the viewport: {items[a]}")
        for b in names[i + 1:]:
            check(apart(items[a], items[b]), f"{tag}: {a} overlaps {b}: {items[a]} {items[b]}")
    check(bar["l"] >= max(q["r"] for q in r.values()) and bar["r"] <= min(q["l"] for q in col) and abs(bar["l"] - (w - bar["r"])) < 2, f"{tag}: player not centred between the chips and the right column: {bar}")
    check(sheet_r["b"] >= bar["b"] and v["b"] <= bar["t"] + 0.5, f"{tag}: diagram area not above the player")
    # the download menu opens to the left of its button, inside the viewport
    pg.locator("#dl").click()
    mn, db = rect(pg, "#dlmenu"), tools["dl"]
    check(mn["r"] <= db["l"] and inside(mn, w, h), f"{tag}: download menu not left of its button inside the viewport: {mn} {db}")
    pg.keyboard.press("Escape")
    pg.mouse.move(w - 1, h - 1)    # a chip opens on hover and on keyboard focus
    pg.locator("#" + chips[1]).hover()
    until(lambda: rect(pg, "#" + chips[1])["w"], lambda x: abs(x - 240) < 2, "hovered chip opens to 240")
    pg.mouse.move(w - 1, h - 1)
    until(lambda: rect(pg, "#" + chips[1])["w"], lambda x: abs(x - 32) < 2, "hovered chip closes again")
    pg.locator("#" + chips[0]).focus()
    seq = [active(pg)]
    for _ in range(len(chips) - 1 + len(TOOLS) + 3):
        pg.keyboard.press("Tab")
        seq.append(active(pg))
    want = chips + TOOLS + ["zout", "zlevel", "zin"]
    check(seq == want, f"{tag}: tab order in Fit: {seq} != {want}")
    pg.locator("#" + chips[-1]).focus()
    until(lambda: rect(pg, "#" + chips[-1])["w"], lambda x: abs(x - 240) < 2, "focused chip opens to 240")
    ev(pg, "document.activeElement.blur()")
    pg.mouse.move(w - 1, h - 1)
    # zoom: fixed step, level, centre kept, level button back to the whole diagram
    lvl = lambda: txt(pg, "#zlevel")
    pg.locator("#zin").click()
    st1 = fit_state(pg)
    check(abs(st1["w"] / st["w"] - 1.25) < 0.01, f"{tag}: zoom in grew by {st1['w'] / st['w']:.4f}, not 1.25")
    check(lvl() == f"{round(st1['w'] / st1['vbw'] * 100)}%", f"{tag}: level {lvl()!r} after zoom in")
    cf = centre_frac(pg)
    check(abs(cf["fx"] - 0.5) < 0.02 and abs(cf["fy"] - 0.5) < 0.02, f"{tag}: zoom in moved the centre of the view: {cf}")
    pg.locator("#zin").click()
    st2 = fit_state(pg)
    check(abs(st2["w"] / st1["w"] - 1.25) < 0.01, f"{tag}: second zoom in did not grow by 1.25")
    check(st2["sx"] > 2 or st2["sy"] > 2, f"{tag}: the zoomed diagram does not scroll inside its area: {st2}")
    # scroll off centre, zoom in once more: the point at the middle of the view stays there on every axis where the diagram is larger than the view
    ev(pg, "(()=>{const s=document.querySelector('.sheet');s.scrollLeft=s.scrollWidth*0.3;s.scrollTop=s.scrollHeight*0.2})()")
    before = centre_frac(pg)
    pg.locator("#zin").click()
    after = centre_frac(pg)
    if before["bigx"] and after["bigx"]:
        check(abs(before["fx"] - after["fx"]) < 0.02, f"{tag}: zoom in did not keep the horizontal centre: {before} {after}")
    if before["bigy"] and after["bigy"]:
        check(abs(before["fy"] - after["fy"]) < 0.02, f"{tag}: zoom in did not keep the vertical centre: {before} {after}")
    pg.locator("#zout").click()
    st3 = fit_state(pg)
    check(abs(st3["w"] / st2["w"] - 1) < 0.01, f"{tag}: zoom in then out did not return: {st3['w']} vs {st2['w']}")
    pg.locator("#zout").click()
    pg.locator("#zout").click()
    st4 = fit_state(pg)
    check(abs(st4["w"] / st2["w"] - 0.64) < 0.01, f"{tag}: zoom out shrank by {st4['w'] / st2['w']:.4f}, not 1/1.25")
    check(lvl() == f"{round(st4['w'] / st4['vbw'] * 100)}%", f"{tag}: level {lvl()!r} after zoom out")
    pg.locator("#zlevel").click()
    st5 = fit_state(pg)
    check(abs(st5["w"] - st["w"]) < 1 and st5["pct"] == st["pct"], f"{tag}: level button did not restore the whole diagram: {st5} vs {st}")
    check(max(st5["sx"], st5["sy"]) <= 1, f"{tag}: scroll after returning to the whole diagram: {st5}")
    # a resize refits at the whole-diagram scale and keeps a manual level
    pg.set_viewport_size({"width": w - 160, "height": h - 60})
    pg.wait_for_timeout(300)
    stz = fit_state(pg)
    check(within(rect(pg, ".sheet>svg"), view_rect(pg)) and max(stz["sx"], stz["sy"]) <= 1, f"{tag}: no refit after a resize: {stz}")
    check(stz["w"] < st["w"] - 20, f"{tag}: the diagram did not shrink with the window: {stz['w']} vs {st['w']}")
    pg.locator("#zin").click()
    zl_text = lvl()
    pg.set_viewport_size({"width": w, "height": h})
    pg.wait_for_timeout(300)
    check(lvl() == zl_text, f"{tag}: the zoom level changed on a resize after a manual zoom: {zl_text} -> {lvl()}")
    pg.locator("#zlevel").click()
    check(abs(fit_state(pg)["w"] - st["w"]) < 1, f"{tag}: whole diagram not back after resize round trip")
    pg.mouse.move(w - 1, h - 1)
    # hover neighbourhood, Night
    ids = edge_nodes(pg)
    nid, x, y = visible_node(pg, ids)
    pg.mouse.move(x, y)
    until(lambda: cls(pg, ".sheet", "nb"), bool, f"{tag}: neighbourhood on hover in Fit")
    pg.mouse.move(w - 1, h - 1)
    until(lambda: cls(pg, ".sheet", "nb"), lambda v_: not v_, "neighbourhood off in Fit")
    pg.locator("#neon").click()
    check(cls(pg, "body", "night") and cls(pg, "body", "fit"), f"{tag}: Night broke Fit")
    check(inside(rect(pg, ".sheet"), w, h) and within(rect(pg, ".sheet>svg"), view_rect(pg)), f"{tag}: layout moved in Night")
    pg.locator("#neon").click()
    # a flow chip works from the rail and a walk runs at a zoomed level
    flow2 = fids[1]
    pg.locator("#f-" + flow2).click()
    check(pressed(pg) == [flow2], f"{tag}: rail chip did not press: {pressed(pg)}")
    pg.mouse.move(w - 1, h - 1)
    pg.locator("#zin").click()
    pg.locator("#zin").click()
    n = count(pg, f"path.flow.f-{flow2}")
    for k in range(min(n, 6)):
        pg.locator("#nx").click()
        pg.mouse.move(w - 1, h - 1)
        until(lambda: arrow_on_screen(pg), bool, f"{tag}: arrow {k + 1} on screen in Fit")
    # Left from arrow 1 returns to the overview, so it is a step only with two arrows or more
    if n >= 2:
        pg.keyboard.press("ArrowLeft")
        until(lambda: arrow_on_screen(pg), bool, f"{tag}: arrow on screen after Left")
    pg.locator("#scrub").fill(str(n))
    until(lambda: arrow_on_screen(pg), bool, f"{tag}: last arrow on screen after the scrubber")
    pg.keyboard.press("Escape")
    check(not cls(pg, ".sheet", "walk") and cls(pg, "body", "fit"), f"{tag}: Escape on a walk did not end the walk only")
    # card at a zoomed level, next to its node, inside the viewport
    ids = clickable_nodes(pg)
    for tries in range(2):
        nid, x, y = visible_node(pg, ids, skip=("",))
        pg.mouse.click(x, y)
        check(not ev(pg, "document.querySelector('#pop').hidden"), f"{tag}: card did not open in Fit")
        c, nr, v = rect(pg, "#pop"), ev(pg, "id=>{const r=document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}}", nid), view_rect(pg)
        check(inside(c, w, h) and within(c, v, 3), f"{tag}: card outside the viewport or the diagram area: {c} in {v}")
        side = (0 <= c["l"] - nr["r"] <= 24) or (0 <= nr["l"] - c["r"] <= 24)
        check(side, f"{tag}: card not next to its node: card {c} node {nr}")
        if tries == 0:
            pg.keyboard.press("Escape")
            pg.locator("#zlevel").click()
    # Escape order: card, then walk, then Fit
    pg.keyboard.press("Escape")
    pg.locator("#nx").click()
    nid2, x2, y2 = visible_node(pg, ids)
    pg.mouse.click(x2, y2)
    check(not ev(pg, "document.querySelector('#pop').hidden") and cls(pg, ".sheet", "walk") and cls(pg, "body", "fit"), f"{tag}: card, walk and Fit not all on before Escape")
    pg.keyboard.press("Escape")
    check(ev(pg, "document.querySelector('#pop').hidden") and cls(pg, ".sheet", "walk") and cls(pg, "body", "fit"), f"{tag}: first Escape did not close the card only")
    pg.keyboard.press("Escape")
    check(not cls(pg, ".sheet", "walk") and cls(pg, "body", "fit"), f"{tag}: second Escape did not end the walk only")
    pg.keyboard.press("Escape")
    check(not cls(pg, "body", "fit") and attr(pg, "#fitbtn", "aria-pressed") == "false", f"{tag}: third Escape did not leave Fit")
    # back to the normal view: the same layout as before
    pg.locator("#f-all").click()
    pg.mouse.move(w - 1, h - 1)
    pg.wait_for_timeout(300)
    st = fit_state(pg)
    check(st["zoomHidden"] and ev(pg, "document.querySelector('.sheet>svg').style.width") == "", f"{tag}: zoom group or svg size left behind after Fit: {st}")
    vis = ev(pg, "['header','.panels'].map(s=>[...document.querySelectorAll(s)].filter(e=>getComputedStyle(e).display==='none').length)")
    check(vis == [0, 0], f"{tag}: title or panels still hidden after Fit: {vis}")
    for i in chips:
        a, b = rect(pg, "#" + i), slim[i]
        check(abs(a["l"] - b["l"]) < 1.5 and abs(a["t"] - b["t"]) < 1.5 and abs(a["w"] - b["w"]) < 1.5, f"{tag}: {i} not back at its slim position: {a} vs {b}")
    for name, now, was in (("player", rect(pg, "#bar"), slim_bar), ("sheet", rect(pg, ".sheet"), slim_sheet), ("chip bar", rect(pg, "#chipbar"), slim_cb)):
        check(all(abs(now[k] - was[k]) < 1.5 for k in ("l", "t", "r", "b")), f"{tag}: {name} not back in place: {now} vs {was}")
    # Fit is not stored
    pg.locator("#fitbtn").click()
    pg.reload()
    pg.wait_for_load_state("load")
    check(not fit_state(pg)["fit"], f"{tag}: Fit came back after a reload")
    check(ev(pg, "Object.keys(localStorage).filter(k=>/fit|rail/.test(k)).length") == 0, f"{tag}: a Fit or rail key in localStorage")


def fit_phone(e):
    tag = f"{e.spec['name']} 390x800"
    pg = e.open(390, 800)
    no_hscroll(pg, f"{tag} load")
    cb0 = rect(pg, "#flowbtn")
    pg.locator("#fitbtn").click()
    pg.wait_for_timeout(300)
    st = fit_state(pg)
    check(st["fit"] and st["pressed"] == "true" and not st["zoomHidden"], f"{tag}: Fit did not turn on: {st}")
    no_hscroll(pg, f"{tag} Fit")
    vis = ev(pg, "['header','.panels'].map(s=>[...document.querySelectorAll(s)].filter(e=>getComputedStyle(e).display!=='none').length)")
    check(vis == [0, 0], f"{tag}: title or panels still shown in Fit: {vis}")
    cw = ev(pg, "(()=>{const s=document.querySelector('.sheet');return s.clientWidth})()")
    check(abs(st["w"] - cw) < 1.5, f"{tag}: diagram {st['w']} not as wide as the sheet area {cw}")
    check(st["sx"] <= 1, f"{tag}: sheet scrolls sideways at the whole-diagram scale: {st}")
    check(st["pct"] == f"{round(st['w'] / st['vbw'] * 100)}%", f"{tag}: level {st['pct']!r}")
    # the flow button stays at the top, no rail
    fb, cbar = rect(pg, "#flowbtn"), rect(pg, "#chipbar")
    check(fb["w"] > 0 and fb["t"] < 60 and cbar["t"] < 60, f"{tag}: flow button not at the top: {fb}")
    check(ev(pg, "getComputedStyle(document.querySelector('.chips')).position") != "fixed", f"{tag}: rail chips on a phone")
    check(ev(pg, "getComputedStyle(document.querySelector('#flowlist')).display") == "none", f"{tag}: flow list open without a tap")
    tools = {i: rect(pg, "#" + i) for i in TOOLS}
    for i, q in tools.items():
        check(inside(q, 390, 800) and q["w"] > 0, f"{tag}: #{i} outside the viewport: {q}")
        check(q["l"] >= fb["r"] - 0.5 and abs(q["t"] - tools["fitbtn"]["t"]) < 1, f"{tag}: #{i} not on the flow button row: {q}")
    check(ev(pg, "document.querySelector('#chipbar').scrollWidth<=document.querySelector('#chipbar').clientWidth"), f"{tag}: tool row scrolls sideways")
    check(fb["w"] > 60, f"{tag}: flow button squeezed to {fb['w']}px")
    # the zoom group floats above the player and covers neither it nor the tool row
    bar, zr = rect(pg, "#bar"), rect(pg, "#zoom")
    check(inside(zr, 390, 800) and zr["w"] > 0 and apart(zr, bar) and apart(zr, cbar), f"{tag}: zoom group covers the player or the tool row: {zr} {bar} {cbar}")
    check(zr["b"] <= bar["t"] + 0.5 and zr["b"] > bar["t"] - 40, f"{tag}: zoom group not just above the player: {zr} {bar}")
    check(zr["r"] > 390 - 20, f"{tag}: zoom group not at the right: {zr}")
    # zoom: the sheet scrolls sideways inside its box, never the page
    pg.locator("#zin").click()
    s1 = fit_state(pg)
    check(abs(s1["w"] / st["w"] - 1.25) < 0.01 and s1["sx"] > 10, f"{tag}: zoom in on a phone: {s1}")
    no_hscroll(pg, f"{tag} zoomed")
    pg.locator("#zin").click()
    # a walk step keeps the arrow in view
    fids = flow_ids(pg)
    press_chip(pg, fids[1])
    pg.locator("#nx").click()
    # a flow with a single arrow has no second step
    if not ev(pg, "document.querySelector('#nx').disabled"):
        pg.locator("#nx").click()
    until(lambda: ev(pg, """()=>{const p=document.querySelector('path.flow.now').getBoundingClientRect(),s=document.querySelector('.sheet').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();
      const cx=p.left+p.width/2,cy=p.top+p.height/2;return cx>s.left&&cx<s.right&&cx>0&&cx<innerWidth&&cy>0&&cy<b.top}"""), bool, f"{tag}: current arrow in view")
    pg.keyboard.press("Escape")
    pg.locator("#zlevel").click()
    s2 = fit_state(pg)
    check(abs(s2["w"] - cw) < 1.5 and s2["sx"] <= 1, f"{tag}: level button did not restore the sheet width: {s2}")
    # Escape: the flow list first and Fit stays (a tap outside the list closes it, so the list and the card are never open together)
    pg.locator("#flowbtn").click()
    check(ev(pg, "document.querySelector('#flowlist').classList.contains('open')"), f"{tag}: flow list did not open")
    pg.keyboard.press("Escape")
    check(not ev(pg, "document.querySelector('#flowlist').classList.contains('open')") and cls(pg, "body", "fit"), f"{tag}: Escape did not close the list only")
    # a card at the phone layout stays inside the viewport; Escape closes it, the next Escape leaves Fit
    ids = clickable_nodes(pg)
    ev(pg, "id=>document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))", ids[0])
    check(not ev(pg, "document.querySelector('#pop').hidden") and inside(rect(pg, "#pop"), 390, 800), f"{tag}: card outside the viewport")
    pg.keyboard.press("Escape")
    check(ev(pg, "document.querySelector('#pop').hidden") and cls(pg, "body", "fit"), f"{tag}: Escape did not close the card only")
    pg.keyboard.press("Escape")
    check(not cls(pg, "body", "fit"), f"{tag}: Escape did not leave Fit")
    no_hscroll(pg, f"{tag} after Fit")
    sh = ev(pg, "(()=>{const s=document.querySelector('.sheet');return {sw:s.scrollWidth,cw:s.clientWidth}})()")
    check(sh["sw"] > sh["cw"] + 100, f"{tag}: sheet no longer scrolls sideways after Fit: {sh}")
    fb1 = rect(pg, "#flowbtn")
    check(abs(fb1["w"] - cb0["w"]) < 1.5, f"{tag}: flow button width changed after Fit: {fb1} vs {cb0}")


def sc_fit(e):
    fit_wide(e, 1440, 900)
    fit_wide(e, 1280, 600)
    fit_phone(e)


def plain_ops(pg):
    return opacities(pg, "path.plain")


def letters_of(n):
    """A, B, ... Z, AA, AB, ... for position n (0-based); written out here so the page is checked against the rule, not against itself."""
    s, n = "", n + 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def sc_labels(e):
    spec = json.loads(e.spec["json"].read_text(encoding="utf-8"))
    flows = [f["id"] for f in spec.get("flows", [])]
    letter = {f: letters_of(i) for i, f in enumerate(flows)}
    want, seen = {}, {}
    for i, ed in enumerate(spec.get("edges", [])):
        f = ed.get("flow")
        if f:
            seen[f] = seen.get(f, 0) + 1
            want[i] = f"{letter[f]}{seen[f]}"
    pg = e.open()
    # chips read the letters in spec order
    chips = ev(pg, "[...document.querySelectorAll('.chip')].filter(c=>c.dataset.f).map(c=>[c.dataset.f,c.querySelector('.n').textContent.trim(),c.getAttribute('aria-label')])")
    check([c[0] for c in chips] == flows, f"chip order {[c[0] for c in chips]} != spec order {flows}")
    check([c[1] for c in chips] == [letter[f] for f in flows], f"chip letters {[c[1] for c in chips]}")
    check(all(c[2].startswith(f"Flow {letter[c[0]]}: ") for c in chips), f"chip aria-labels {[c[2] for c in chips]}")
    # every flow arrow carries its label, a plain arrow none
    arrows = ev(pg, "[...document.querySelectorAll('path.flow')].map(p=>[+p.dataset.e,p.dataset.step])")
    check({a: b for a, b in arrows} == want, f"arrow labels {arrows} != {want}")
    check(ev(pg, "[...document.querySelectorAll('path.plain')].every(p=>!p.dataset.step&&!p.classList.contains('badge'))"), "a plain arrow carries a step label")
    # badges: letter plus position of the arrow they sit on, never a bare number, and they fit their shape
    badges = ev(pg, """[...document.querySelectorAll('.badge')].map(g=>{const t=g.querySelector('text').getBBox(),s=g.querySelector('.bg').getBBox();
      return [+g.dataset.e,g.querySelector('text').textContent,t.width,s.width,s.height]})""")
    for ei, text, tw, sw, sh in badges:
        check(ei in want, f"badge on edge {ei}, which is not a flow arrow")
        check(text == want[ei], f"badge on edge {ei} reads {text!r}, want {want[ei]!r}")
        check(tw <= sw - 4 and sh >= 20, f"badge {text!r}: text {tw:.1f} wide does not fit its shape {sw:.1f}x{sh:.1f}")
    # the player, the tip and aria-valuetext name the current step
    f = flows[min(1, len(flows) - 1)]
    press_chip(pg, f)
    n = count(pg, f"path.flow.f-{f}")
    for k in sorted({1, min(2, n), n}):
        pg.locator("#scrub").fill(str(k))
        label = f"{letter[f]}{k}"
        check(txt(pg, "#hop").startswith(f"Arrow {label} of {n}: "), f"hop text {txt(pg, '#hop')!r}, want step {label}")
        check(attr(pg, "#scrub", "aria-valuetext").startswith(f"Arrow {label} of {n}: "), f"aria-valuetext {attr(pg, '#scrub', 'aria-valuetext')!r}")
        check(norm(txt(pg, "#stip")) == f"{label} of {n}", f"tip {norm(txt(pg, '#stip'))!r}, want {label} of {n}")
    # the walk of All names each arrow by its own flow
    press_chip(pg, "")
    pg.locator("#scrub").fill(str(len(want)))
    last = max(want)
    check(txt(pg, "#hop").startswith(f"Arrow {want[last]} of "), f"All-mode last step {txt(pg, '#hop')!r}, want {want[last]}")
    pg.context.close()
    # on a phone the list rows show the letters and the button shows the pressed flow's letter
    pg = e.open(390, 800)
    pg.locator("#flowbtn").click()
    rows = ev(pg, "[...document.querySelectorAll('#flowlist .chip')].filter(c=>c.dataset.f).map(c=>c.querySelector('.n').textContent.trim())")
    check(rows == [letter[f] for f in flows], f"phone list letters {rows}")
    f = flows[-1]
    pg.locator(f"#f-{f}").click()
    check(norm(ev(pg, "document.querySelector('#flowbtn .n').textContent")) == letter[f], "phone button letter")
    pg.context.close()


def sc_plain(e):
    pg = e.open()
    n_plain = count(pg, "path.plain")
    if not n_plain:
        return "SKIP"
    flow_paths = count(pg, "path.flow")
    ok = lambda v: len(v) == n_plain and all(o == 1 for o in v)
    check(ok(plain_ops(pg)), f"plain arrows not opaque on load: {plain_ops(pg)}")
    check(int(attr(pg, "#scrub", "max")) == flow_paths, "plain arrows counted in the walk")
    check(ev(pg, "[...document.querySelectorAll('path.plain')].every(p=>getComputedStyle(p).animationName==='none')"), "plain arrows animate")
    if e.spec["name"] == "plain-arrows":
        check(ev(pg, "document.querySelectorAll('path.plain[stroke-dasharray]').length") == 1, "expected one dashed plain arrow")
    for f in flow_ids(pg):
        press_chip(pg, f)
        pg.wait_for_timeout(300)
        check(ok(plain_ops(pg)), f"plain arrows dimmed with chip {f} pressed: {plain_ops(pg)}")
        pg.locator("#nx").click()
        pg.wait_for_timeout(300)
        check(ok(plain_ops(pg)), f"plain arrows changed on a walk step of {f}: {plain_ops(pg)}")
        pg.locator("#nx").click() if not ev(pg, "document.querySelector('#nx').disabled") else None
        pg.wait_for_timeout(300)
        check(ok(plain_ops(pg)), f"plain arrows changed on a later step of {f}")
    press_chip(pg, "")
    pg.wait_for_timeout(300)
    # walk in All mode
    pg.locator("#nx").click()
    pg.wait_for_timeout(300)
    check(ok(plain_ops(pg)), "plain arrows changed on an All-mode step")
    pg.keyboard.press("Escape")
    # hover a node that has flow arrows
    nid, x, y = pick_node(pg, edge_nodes(pg))
    pg.mouse.move(x, y)
    until(lambda: cls(pg, ".sheet", "nb"), bool, "neighbourhood on hover")
    pg.wait_for_timeout(300)
    check(ok(plain_ops(pg)), f"plain arrows dimmed on hover: {plain_ops(pg)}")
    check(count(pg, "path.plain.link") == 0, "plain arrow marked as linked")
    pg.mouse.move(1439, 899)
    # a node whose only arrows are plain lights no neighbourhood
    plain_only = ev(pg, """()=>{const fl=new Set();document.querySelectorAll('path.flow').forEach(p=>{fl.add(p.dataset.from);fl.add(p.dataset.to)});
      return [...document.querySelectorAll('.node')].map(n=>n.dataset.id).filter(i=>!fl.has(i))}""")
    if plain_only:
        nid, x, y = pick_node(pg, plain_only)
        pg.mouse.move(x, y)
        pg.wait_for_timeout(250)
        check(not cls(pg, ".sheet", "nb"), "node without flow arrows lit a neighbourhood")
        check(ok(plain_ops(pg)), "plain arrows changed hovering a node without flow arrows")


def sc_phone(e):
    pg = e.open(390, 800)
    no_hscroll(pg, "390x800 load")
    cb = rect(pg, "#chipbar")
    check(cb["l"] >= 0 and cb["r"] <= 390.5, f"chip bar outside the viewport: {cb}")
    check(count(pg, "#railbtn") == 0, "rail switch still in the page")
    check(ev(pg, "getComputedStyle(document.querySelector('#fitbtn')).display") != "none" and rect(pg, "#fitbtn")["r"] <= 390.5, "Fit button hidden or outside the viewport on phone")
    check(all(ev(pg, "i=>getComputedStyle(document.querySelector('#'+i)).display", i) != "none" for i in TOOLS), "a page tool is hidden on phone")
    for i in TOOLS:
        r = rect(pg, "#" + i)
        check(r["l"] >= 0 and r["r"] <= 390.5 and r["w"] > 0, f"#{i} outside the viewport: {r}")
    check(ev(pg, "document.querySelector('#chipbar').scrollWidth<=document.querySelector('#chipbar').clientWidth"), "tool row scrolls sideways")
    check("All flows" in norm(txt(pg, "#flowbtn")), "flow button does not show All flows")
    sh = ev(pg, "(()=>{const s=document.querySelector('.sheet');return {sw:s.scrollWidth,cw:s.clientWidth,ox:getComputedStyle(s).overflowX}})()")
    check(sh["ox"] == "auto" and sh["sw"] > sh["cw"] + 100, f"sheet does not scroll inside its box: {sh}")
    ev(pg, "document.querySelector('.sheet').scrollLeft=150")
    check(ev(pg, "document.querySelector('.sheet').scrollLeft") > 0, "sheet did not scroll sideways")
    check(ev(pg, "scrollX") == 0, "window scrolled sideways")
    ev(pg, "document.querySelector('.sheet').scrollLeft=0")
    # player
    b = rect(pg, "#bar")
    check(b["l"] >= 0 and b["r"] <= 390.5 and b["b"] <= 800.5 and b["t"] > 0, f"player outside the viewport: {b}")
    for i in ("pv", "nx"):
        r = rect(pg, "#" + i)
        check(abs(r["w"] - 36) < 0.5 and abs(r["h"] - 36) < 0.5, f"#{i} is not 36x36: {r}")
    # the caption has its own full-width row above Back, scrubber and Next; no counter takes a column
    check(count(pg, "#ctr") == 0, "a fixed counter element is still in the page")
    cp, sw, pv_, nx_ = rect(pg, "#cap"), rect(pg, ".scrubw"), rect(pg, "#pv"), rect(pg, "#nx")
    check(cp["w"] >= b["w"] - 24 and cp["b"] <= min(pv_["t"], sw["t"], nx_["t"]) + 0.5, f"caption is not a full-width row above the controls: {cp} {b}")
    check(pv_["r"] <= sw["l"] + 0.5 and sw["r"] <= nx_["l"] + 0.5, f"row order is not Back, scrubber, Next: {pv_} {sw} {nx_}")
    check(sw["r"] > nx_["l"] - 12 and sw["l"] < pv_["r"] + 12, f"the scrubber does not fill the row between Back and Next: {pv_} {sw} {nx_}")
    check(abs((pv_["t"] + pv_["b"]) / 2 - (nx_["t"] + nx_["b"]) / 2) < 1 and abs((sw["t"] + sw["b"]) / 2 - (pv_["t"] + pv_["b"]) / 2) < 2, "Back, scrubber and Next are not on one row")
    check(count(pg, "#segs .sg") >= 1, "track segments missing on phone")
    check(abs(rect(pg, "#scrub")["h"] - 44) < 0.5 and abs(sw["h"] - 14) < 0.5, f"the phone track is not a 44px tap target in a 14px cell: {rect(pg, '#scrub')} {sw}")
    # the --dh space under the page matches the player height
    check(abs(ev(pg, "parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--dh'))") - b["h"]) < 1, "--dh differs from the player height")
    fid = flow_ids(pg)[0]
    n = count(pg, f"path.flow.f-{fid}")
    press_chip(pg, fid)
    pg.wait_for_timeout(700)
    pg.locator("#nx").click()
    check(txt(pg, "#hop").startswith(f"Arrow {step_name(pg, 1)}: "), "Next on phone")
    pg.wait_for_timeout(900)
    pg.locator("#scrub").fill(str(n))
    check(txt(pg, "#hop").startswith(f"Arrow {step_name(pg, n)}: "), "scrubber on phone")
    pg.wait_for_timeout(900)
    pg.locator("#pv").click()
    check(ev(pg, "+document.querySelector('#scrub').value") == max(n - 1, 0) , "Back on phone")
    pg.wait_for_timeout(900)
    no_hscroll(pg, "390x800 after walking")
    check(ev(pg, "scrollX") == 0, "window scrolled sideways while walking")
    b = rect(pg, "#bar")
    check(b["l"] >= 0 and b["r"] <= 390.5 and b["b"] <= 800.5, f"player moved out of the viewport: {b}")
    cb = rect(pg, "#chipbar")
    check(cb["l"] >= 0 and cb["r"] <= 390.5, f"chip bar outside the viewport after walking: {cb}")
    # caption opens on tap
    check(attr(pg, "#cap", "role") == "button" and attr(pg, "#cap", "aria-expanded") == "false", "caption is not a button on phone")
    ev(pg, "document.querySelector('#cap').click()")
    check(cls(pg, "#cap", "open") and attr(pg, "#cap", "aria-expanded") == "true", "tap did not open the caption")
    ev(pg, "document.querySelector('#cap').click()")
    check(not cls(pg, "#cap", "open"), "second tap did not close the caption")
    # card floats above the player
    ids = clickable_nodes(pg)
    ev(pg, "id=>document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))", ids[0])
    check(not ev(pg, "document.querySelector('#pop').hidden"), "card did not open on phone")
    p, bar = rect(pg, "#pop"), rect(pg, "#bar")
    check(p["l"] >= 0 and p["r"] <= 390.5 and p["b"] <= bar["t"] + 1, f"card not inside the viewport above the player: {p} {bar}")
    pg.keyboard.press("Escape")
    check(ev(pg, "document.querySelector('#pop').hidden"), "Escape did not close the card on phone")
    no_hscroll(pg, "390x800 end")


def sc_phonelist(e):
    pg = e.open(390, 800)
    fids = flow_ids(pg)
    names = ev(pg, "[...document.querySelectorAll('.chip')].map(c=>[c.querySelector('.n').textContent.trim(),c.querySelector('.t').textContent.trim()])")
    fb = lambda: norm(ev(pg, "document.querySelector('#flowbtn').innerText"))
    is_open = lambda: ev(pg, "document.querySelector('#flowlist').classList.contains('open')")
    check(fb() == "All flows", f"button text {fb()!r}, want 'All flows'")
    check(attr(pg, "#flowbtn", "aria-expanded") == "false" and attr(pg, "#flowbtn", "aria-controls") == "flowlist", "button aria-expanded or aria-controls")
    check(ev(pg, "document.querySelector('#flowlist').getBoundingClientRect().height") == 0, "list is shown while closed")
    check(ev(pg, "document.querySelector('#flowbtn svg use').getAttribute('href')") == "#i-chevron-down", "button has no chevron-down icon")
    b = rect(pg, "#flowbtn")
    check(b["l"] >= 0 and b["r"] <= 390.5, f"button outside the viewport: {b}")

    def open_list():
        pg.locator("#flowbtn").click()
        check(is_open() and attr(pg, "#flowbtn", "aria-expanded") == "true", "tap did not open the list")
    open_list()
    ls, bar, b = rect(pg, "#flowlist"), rect(pg, "#bar"), rect(pg, "#flowbtn")
    check(ls["t"] >= b["b"] - 0.5 and ls["t"] - b["b"] <= 16, f"list is not directly below the button: {ls} {b}")
    check(ls["l"] >= 0 and ls["r"] <= 390.5, f"list outside the viewport: {ls}")
    check(ls["b"] <= bar["t"] + 0.5, f"list covers the player: {ls} {bar}")
    rows = ev(pg, """[...document.querySelectorAll('#flowlist .chip')].map(c=>{const r=c.getBoundingClientRect(),n=c.querySelector('.n'),t=c.querySelector('.t'),i=c.querySelector('i');
      return {n:n.textContent.trim(),t:t.textContent.trim(),pressed:c.getAttribute('aria-pressed'),w:r.width,h:r.height,tw:t.getBoundingClientRect().width,
        col:getComputedStyle(c).borderTopColor,dot:i?getComputedStyle(i).backgroundColor:null,dotw:i?i.getBoundingClientRect().width:0}})""")
    check(len(rows) == len(fids) + 1, f"{len(rows)} rows, want {len(fids) + 1}")
    for r, (n, t) in zip(rows, names):
        check(r["n"] == n and r["t"] == t and r["tw"] > 0 and r["h"] >= 40, f"row {n} {t}: {r}")
    for r in rows[1:]:
        check(r["dot"] == r["col"] and r["dotw"] > 0, f"row {r['n']}: colour dot {r['dot']} differs from the flow colour {r['col']}")
    check(rows[0]["pressed"] == "true" and all(r["pressed"] == "false" for r in rows[1:]), "pressed rows on load")
    # a long list scrolls inside the capped box; keep the cap above the player after a page scroll
    ev(pg, "window.scrollTo(0,300)")
    pg.wait_for_timeout(150)
    ls, bar = rect(pg, "#flowlist"), rect(pg, "#bar")
    check(ls["b"] <= bar["t"] + 0.5, f"list covers the player after a page scroll: {ls} {bar}")
    ev(pg, "window.scrollTo(0,0)")
    no_hscroll(pg, "390x800 list open")
    # a pick presses the flow like its chip, closes the list and returns focus
    k = 1 if len(fids) > 1 else 0
    f = fids[k]
    pg.locator(f"#f-{f}").click()
    check(not is_open() and attr(pg, "#flowbtn", "aria-expanded") == "false", "pick did not close the list")
    check(active(pg) == "flowbtn", f"focus after a pick is {active(pg)!r}")
    check(pressed(pg) == [f] and ev(pg, "document.body.dataset.flow") == f, f"pick did not press {f}: {pressed(pg)}")
    n, t = names[k + 1]
    check(fb() == f"{n} {t}", f"button text {fb()!r}, want {n + ' ' + t!r}")
    col = ev(pg, "id=>getComputedStyle(document.querySelector('#f-'+id)).borderTopColor", f)
    check(ev(pg, "getComputedStyle(document.querySelector('#flowbtn')).backgroundColor") == col, "button is not in the pressed flow colour")
    check(ev(pg, "document.querySelector('#cap').textContent.trim().length") > 0, "caption empty after the pick")
    # the pressed row opens marked
    open_list()
    check(pressed(pg) == [f], "pressed row changed on open")
    # Escape closes
    pg.keyboard.press("Escape")
    check(not is_open() and active(pg) == "flowbtn", f"Escape: open={is_open()} focus={active(pg)!r}")
    check(ev(pg, "document.body.dataset.flow") == f, "Escape on the list left the flow")
    # outside tap closes
    open_list()
    pg.mouse.click(5, 5)
    check(not is_open() and active(pg) == "flowbtn", f"outside tap: open={is_open()} focus={active(pg)!r}")
    # a tap on the button toggles
    open_list()
    pg.locator("#flowbtn").click()
    check(not is_open(), "second tap on the button did not close the list")
    # keyboard: Enter opens, Tab reaches the first row, a row opens with Enter
    pg.locator("#flowbtn").focus()
    pg.keyboard.press("Enter")
    check(is_open(), "Enter did not open the list")
    pg.keyboard.press("Tab")
    check(active(pg) == "f-all", f"Tab from the button reached {active(pg)!r}")
    pg.keyboard.press("Enter")
    check(not is_open(), "Enter on All did not close the list")
    check(fb() == "All flows" and not ev(pg, "document.body.dataset.flow"), f"All pick: {fb()!r}")
    check(active(pg) == "flowbtn", f"focus after the All pick is {active(pg)!r}")
    # Tab out of the open list closes it
    pg.keyboard.press("Enter")
    pg.locator(f"#f-{fids[-1]}").focus()
    pg.keyboard.press("Tab")
    check(active(pg) == "fitbtn" and not is_open(), f"Tab out of the list: focus={active(pg)!r} open={is_open()}")
    # the list never shows on a wide screen
    pg.set_viewport_size({"width": 1440, "height": 900})
    pg.wait_for_timeout(200)
    check(not is_open() and ev(pg, "getComputedStyle(document.querySelector('#flowbtn')).display") == "none", "flow button visible on a wide screen")
    check(rect(pg, ".chip")["w"] > 0, "chips hidden on a wide screen")


def interact(pg, w):
    """one pass over every control; the caller checks the error list."""
    fids = flow_ids(pg)
    for f in fids:
        press_chip(pg, f)
        pg.locator("#nx").click()
        n = count(pg, f"path.flow.f-{f}")
        pg.locator("#scrub").fill(str(n))
        pg.locator("#pv").click()
    press_chip(pg, "")
    pg.locator("#nx").click()
    pg.keyboard.press("Escape")
    ids = clickable_nodes(pg)
    if ids:
        ev(pg, "id=>document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))", ids[0])
        pg.keyboard.press("Escape")
    pg.locator("#motion").click()
    pg.locator("#motion").click()
    pg.locator("#neon").click()
    pg.locator("#neon").click()
    pg.locator("#neutral").click()
    pg.locator("#neutral").click()
    pg.locator("#dl").click()
    pg.keyboard.press("Escape")
    # Fit on, one pass over the zoom group, Fit off
    pg.locator("#fitbtn").click()
    pg.locator("#zin").click()
    pg.locator("#zout").click()
    pg.locator("#zlevel").click()
    pg.locator("#fitbtn").click()
    pg.wait_for_timeout(300)


def sc_errors(e):
    for w, h in SIZES:
        pg = e.open(w, h)
        no_hscroll(pg, f"{w}x{h}")
        interact(pg, w)
        no_hscroll(pg, f"{w}x{h} after interaction")
        pg.context.close()
    # the generic check of the runner covers pageerror and console errors


BAR_JS = """()=>{const b=document.querySelector('#bar'),r=b.getBoundingClientRect();
  return {w:r.width,l:r.left,r:r.right,cw:parseFloat(getComputedStyle(b).width),lines:+b.dataset.lines,wide:b.classList.contains('wide'),vw:document.documentElement.clientWidth}}"""

# the same pass over the caption as the shell, but at the live width: only valid while the player is at its 980px width
LIVE_LINES_JS = """()=>{const c=document.querySelector('#cap'),cs=getComputedStyle(c);
  return Math.round((c.getBoundingClientRect().height-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom))/parseFloat(cs.lineHeight))}"""


def bar_state(pg, label, fit=False):
    s = ev(pg, BAR_JS)
    check(s["wide"] == (s["lines"] >= 5), f"{label}: wide={s['wide']} with {s['lines']} lines at 980")
    if s["wide"]:
        gap = 152 if fit else 32
        check(abs(s["w"] - (s["vw"] - gap)) < 1.5, f"{label}: wide player is {s['w']}px, want {s['vw'] - gap}")
    else:
        check(abs(s["cw"] - (min(980, s["vw"] - 152) if fit else 980)) < 1.5, f"{label}: normal player content width {s['cw']}")
        check(ev(pg, LIVE_LINES_JS) == s["lines"], f"{label}: counted {s['lines']} lines at 980 but the caption shows {ev(pg, LIVE_LINES_JS)}")
    return s


def frames(pg, n=10):
    return ev(pg, """n=>new Promise(ok=>{const b=document.querySelector('#bar'),o=[];let i=0;
      const f=()=>{o.push([Math.round(b.getBoundingClientRect().width*10)/10,b.dataset.lines]);if(++i<n)requestAnimationFrame(f);else ok(o)};requestAnimationFrame(f)})""", n)


def sc_width(e):
    for w, h in ((1440, 900), (1100, 800)):
        pg = e.open(w, h)
        fids = flow_ids(pg)
        seen = {}
        s0 = bar_state(pg, f"{e.spec['name']} {w}x{h} load")
        states = {"load": s0}
        for f in fids:
            press_chip(pg, f)
            states[f] = bar_state(pg, f"{e.spec['name']} {w}x{h} flow {f}")
            fr = frames(pg)
            check(len(set(map(tuple, fr))) == 1, f"player width or line count changes over 10 frames: {fr}")
        press_chip(pg, "")
        states["all"] = bar_state(pg, f"{e.spec['name']} {w}x{h} All")
        check(states["all"] == s0, f"All does not restore the load state: {states['all']} vs {s0}")
        fr = frames(pg)
        check(len(set(map(tuple, fr))) == 1, f"width oscillates after All: {fr}")
        # a walk step must not re-measure or change the player
        pg.locator("#nx").click()
        check(ev(pg, BAR_JS) == states["all"], "a walk step changed the player")
        if e.spec["name"] == "atlantic":
            # the intro is under the title; with no flow the player holds a one-line name, so it is not wide
            check(not s0["wide"] and s0["lines"] == 1, f"atlantic load player is not the short one at {w}x{h}: {s0}")
            short = [f for f in fids if states[f]["lines"] <= 2]
            check(short, f"no atlantic flow with a 1 or 2 line caption: {[states[f]['lines'] for f in fids]}")
            for f in short:
                check(not states[f]["wide"], f"short flow {f} is wide")
            if not any(states[f]["wide"] for f in fids):
                # the spec's own captions are all short, so the widening rule is proven on a copy whose first caption runs past 5 lines
                url = render_mut(e, lambda s: s["flows"][0].update(caption=" ".join([s["flows"][0].get("caption", "Stand-in caption.")] * 12)), "wide-caption").as_uri()
                pw = e.open(w, h, url=url)
                press_chip(pw, flow_ids(pw)[0])
                check(bar_state(pw, f"atlantic {w}x{h} long caption")["wide"], f"a 5-line caption does not widen the player at {w}x{h}")
                pw.context.close()
        if e.spec["name"] == "ecommerce" and w == 1440:
            # the load player holds a one-line name, so it keeps the 980px width
            check(not s0["wide"] and s0["lines"] == 1, f"ecommerce load: {s0}")
            print(f"  ecommerce {w}x{h}: load {s0['w']:.0f}px / {s0['lines']} lines (content 980px)", flush=True)
        # in Fit the player keeps its centring or widens to the space right of the rail
        pg.locator("#fitbtn").click()
        bar_state(pg, f"{e.spec['name']} {w}x{h} Fit", fit=True)
        st = ev(pg, BAR_JS)
        if st["wide"]:
            check(abs(st["l"] - 76) < 1.5 and abs(st["vw"] - 76 - st["r"]) < 1.5, f"wide player in Fit not between the two 76px margins: {st}")
        pg.context.close()


def steps_info(pg):
    """for the current walk: the arrow colour of every step, in walk order."""
    return ev(pg, """()=>{const f=document.body.dataset.flow,all=[...document.querySelectorAll('path.flow')].filter(p=>[...p.classList].some(c=>c.startsWith('f-')));
      return (f?all.filter(p=>p.classList.contains('f-'+f)):all).map(p=>getComputedStyle(p).color)}""")


def tip_state(pg):
    return ev(pg, """()=>{const t=document.querySelector('#stip'),s=getComputedStyle(t),r=t.getBoundingClientRect(),b=document.querySelector('#scrub').getBoundingClientRect(),
      w=document.querySelector('.scrubw'),tw=parseFloat(getComputedStyle(w).getPropertyValue('--tw')),q=parseFloat(getComputedStyle(w).getPropertyValue('--q'));
      return {vis:s.visibility==='visible'&&+s.opacity>0.5,l:r.left,r:r.right,t:r.top,b:r.bottom,cx:(r.left+r.right)/2,thumb:b.left+tw/2+q*(b.width-tw),sb:b.top,vw:document.documentElement.clientWidth}}""")


def sc_counter(e):
    pg = e.open(1440, 900)
    check(count(pg, "#ctr") == 0 and count(pg, ".ctr") == 0, "a fixed counter element is still in the page")
    check(attr(pg, "#stip", "aria-hidden") == "true", "the step tip is not aria-hidden (the #hop live region and aria-valuetext announce the step)")
    check(ev(pg, "getComputedStyle(document.querySelector('#stip')).position") == "absolute", "the step tip takes space in the layout")
    tip = lambda: norm(txt(pg, "#stip"))
    fids = flow_ids(pg)
    # the caption fills the player between Back and Next, with no counter column
    cp, pv_, nx_ = rect(pg, "#cap"), rect(pg, "#pv"), rect(pg, "#nx")
    check(cp["l"] - pv_["r"] < 14 and nx_["l"] - cp["r"] < 14, f"a column sits beside the caption: {pv_} {cp} {nx_}")
    for f in [fids[0], ""]:
        press_chip(pg, f)
        n = int(attr(pg, "#scrub", "max"))
        check(tip() == "Overview", f"overview tip {tip()!r}, want 'Overview'")
        check(attr(pg, "#scrub", "aria-valuetext").startswith("Overview"), "overview aria-valuetext")
        for k in range(1, n + 1):
            pg.locator("#nx").click()
            check(tip() == step_name(pg, k), f"step {k}: tip {tip()!r}, want {step_name(pg, k)!r}")
            check(attr(pg, "#scrub", "aria-valuetext").startswith(f"Arrow {step_name(pg, k)}: "), f"step {k}: aria-valuetext {attr(pg, '#scrub', 'aria-valuetext')!r}")
        pg.locator("#pv").click()
        check(tip() == step_name(pg, n - 1), f"Back from the last step: {tip()!r}")
        pg.keyboard.press("Escape")
        check(tip() == "Overview", f"Escape: tip {tip()!r}")
    # the tip shows over the thumb while hovering, focusing and dragging, and is hidden otherwise
    press_chip(pg, fids[0])
    n = int(attr(pg, "#scrub", "max"))
    pg.locator("#scrub").fill(str(max(1, n // 2)))
    pg.mouse.move(1439, 899)
    ev(pg, "document.activeElement&&document.activeElement.blur()")
    check(not tip_state(pg)["vis"], "the step tip is visible with no pointer and no focus")
    box = rect(pg, "#scrub")
    pg.mouse.move(box["l"] + box["w"] * 0.8, box["t"] + box["h"] / 2)
    s = until(lambda: tip_state(pg), lambda v: v["vis"], "tip on hover")
    check(abs(s["cx"] - s["thumb"]) < 1.5 and s["b"] <= s["sb"] + 0.5, f"tip not above the thumb: {s}")
    pg.mouse.move(1439, 899)
    until(lambda: tip_state(pg), lambda v: not v["vis"], "tip hidden after the pointer leaves")
    pg.locator("#scrub").focus()
    pg.keyboard.press("ArrowRight")
    until(lambda: tip_state(pg), lambda v: v["vis"], "tip on keyboard focus")
    ev(pg, "document.activeElement.blur()")
    until(lambda: tip_state(pg), lambda v: not v["vis"], "tip hidden after blur")
    box = rect(pg, "#scrub")
    pg.mouse.move(box["l"] + box["w"] * 0.3, box["t"] + box["h"] / 2)
    pg.mouse.down()
    pg.mouse.move(box["l"] + box["w"] * 0.5, box["t"] + box["h"] / 2)
    s = until(lambda: tip_state(pg), lambda v: v["vis"], "tip while dragging")
    check(abs(s["cx"] - s["thumb"]) < 1.5, f"tip does not follow the dragged thumb: {s}")
    pg.mouse.up()
    # the tip stays inside the viewport at both ends of the range
    for v_ in ("0", str(n)):
        pg.locator("#scrub").fill(v_)
        pg.locator("#scrub").focus()
        pg.keyboard.press("Home" if v_ == "0" else "End")
        s = until(lambda: tip_state(pg), lambda x: x["vis"], f"tip at {v_}")
        bar = rect(pg, "#bar")
        check(s["l"] >= bar["l"] - 0.5 and s["r"] <= bar["r"] + 0.5, f"tip leaves the player at {v_}: {s} {bar}")
    pg.context.close()
    # on a phone there is no counter column; the scrubber fills the row and the tip shows over its thumb
    pg = e.open(390, 800)
    check(count(pg, "#ctr") == 0, "a counter element on the phone")
    press_chip(pg, flow_ids(pg)[0])
    pg.locator("#nx").click()
    check(norm(txt(pg, "#stip")) == step_name(pg, 1), "phone tip text")
    box = rect(pg, "#scrub")
    pg.mouse.move(box["l"] + box["w"] * 0.5, box["t"] + box["h"] / 2)
    s = until(lambda: tip_state(pg), lambda v: v["vis"], "phone tip on hover")
    check(s["l"] >= 0 and s["r"] <= 390, f"phone tip outside the viewport: {s}")
    no_hscroll(pg, "390x800 step tip and track")
    check(count(pg, "#segs .sg") == 1 and count(pg, "#segs .pd") == int(attr(pg, "#scrub", "max")), "phone: a pressed flow is not one segment with a mark per arrow")


GAP = 3


def segs_state(pg):
    """The track as drawn: the thumb geometry, every segment (box, thickness, flow, fill) and every step mark."""
    return ev(pg, """()=>{const s=document.querySelector('#scrub'),b=s.getBoundingClientRect(),w=document.querySelector('.scrubw'),
      tw=parseFloat(getComputedStyle(w).getPropertyValue('--tw')),max=+s.max,v=+s.value,L=document.querySelector('#segs'),
      box=e=>{const r=e.getBoundingClientRect();return {l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width,h:r.height}};
      return {tw,max,v,l:b.left,w:b.width,h:b.height,wh:w.getBoundingClientRect().height,pe:getComputedStyle(L).pointerEvents,
        segs:[...L.querySelectorAll('.sg')].map(e=>({...box(e),cur:e.classList.contains('cur'),f:e.dataset.f,fr:e.style.getPropertyValue('--fr'),bg:getComputedStyle(e).backgroundImage,pe:getComputedStyle(e).pointerEvents})),
        marks:[...L.querySelectorAll('.pd')].map(e=>({...box(e),pe:getComputedStyle(e).pointerEvents}))}}""")


def hop_flows(pg):
    """The flow id of every step of the current walk, in walk order."""
    return ev(pg, """()=>{const f=document.body.dataset.flow,all=[...document.querySelectorAll('path.flow')].filter(p=>[...p.classList].some(c=>c.startsWith('f-')));
      return (f?all.filter(p=>p.classList.contains('f-'+f)):all).map(p=>[...p.classList].find(c=>c.startsWith('f-')).slice(2))}""")


def runs_of(flows):
    out = []
    for i, f in enumerate(flows):
        if out and out[-1]["f"] == f:
            out[-1]["n"] += 1
        else:
            out.append({"f": f, "s": i, "n": 1})
    return out


def check_segs(pg, tag):
    """The track against the model: one segment per flow run, laid out in step units, the thick one holding the thumb, marks by the 9px rule."""
    st = segs_state(pg)
    flows = hop_flows(pg)
    runs = runs_of(flows)
    N = st["max"]
    check(N == len(flows) and st["w"] > 0, f"{tag}: scrubber max {N}, {len(flows)} arrows, width {st['w']}")
    check(st["pe"] == "none" and all(s["pe"] == "none" for s in st["segs"]) and all(m["pe"] == "none" for m in st["marks"]), f"{tag}: the track layer takes pointer events")
    check(len(st["segs"]) == len(runs), f"{tag}: {len(st['segs'])} segments for {len(runs)} flow runs")
    check([s["f"] for s in st["segs"]] == [r["f"] for r in runs], f"{tag}: segments are not in flow order")
    p = (st["w"] - st["tw"]) / N
    for k, (s, r) in enumerate(zip(st["segs"], runs)):
        first, end = k == 0, k == len(runs) - 1
        lo, hi = (0 if first else r["s"] + 1 - .5), (N if end else r["s"] + r["n"] + .5)
        left = st["l"] + st["tw"] / 2 + lo * p + (0 if first else GAP / 2)
        width = (hi - lo) * p - (0 if first else GAP / 2) - (0 if end else GAP / 2)
        check(abs(s["l"] - left) < 1 and abs(s["w"] - width) < 1, f"{tag}: segment {r['f']} at {s['l']:.1f} wide {s['w']:.1f}, want {left:.1f} wide {width:.1f}")
        if 0 < k < len(runs) - 1:
            # a flow inside the track is exactly as long as its arrows, less the two half gaps
            check(abs(s["w"] + GAP - r["n"] * p) < 1, f"{tag}: segment {r['f']} is {s['w']:.1f} wide, not {r['n']} steps of {p:.2f}px")
    gaps = [b["l"] - a["r"] for a, b in zip(st["segs"], st["segs"][1:])]
    check(all(abs(g - GAP) < 0.5 for g in gaps), f"{tag}: segments are not parted by {GAP}px: {gaps}")
    pressed_flow = ev(pg, "!!document.body.dataset.flow")
    cur = [i for i, s in enumerate(st["segs"]) if s["cur"]]
    if pressed_flow:
        check(cur == [0], f"{tag}: the pressed flow is not the one thick segment")
    else:
        want = [i for i, r in enumerate(runs) if r["s"] + 1 <= st["v"] <= r["s"] + r["n"]]
        check(cur == want, f"{tag}: thick segments {cur} at step {st['v']}, want {want}")
    check(all(abs(s["h"] - (8 if s["cur"] else 4)) < 0.5 for s in st["segs"]), f"{tag}: thick segments are not 8px and thin ones not 4px: {[s['h'] for s in st['segs']]}")
    thumb = st["l"] + st["tw"] / 2 + st["v"] * p
    for s in st["segs"]:
        if s["cur"]:
            check(s["l"] - 1 <= thumb <= s["r"] + 1, f"{tag}: the thumb at {thumb:.1f} is outside the thick segment {s['l']:.1f}-{s['r']:.1f}")
            check(abs(float(s["fr"].rstrip("%")) / 100 * s["w"] - (min(max(thumb, s["l"]), s["r"]) - s["l"])) < 1, f"{tag}: the full-colour part does not end at the thumb")
    # step marks: all of a pressed flow; under All only inside the thick segment, and only with 9px or more a step
    inside = [m for m in st["marks"] for s in st["segs"] if s["cur"] and s["l"] - 1 <= (m["l"] + m["r"]) / 2 <= s["r"] + 1]
    check(len(inside) == len(st["marks"]), f"{tag}: a step mark lies outside the thick segment")
    if pressed_flow:
        want = N
    elif cur and p >= 9:
        want = runs[cur[0]]["n"]
    else:
        want = 0
    check(len(st["marks"]) == want, f"{tag}: {len(st['marks'])} step marks, want {want} (p={p:.2f})")
    if st["marks"]:
        first_step = 1 if pressed_flow else runs[cur[0]]["s"] + 1
        for i, m in enumerate(st["marks"]):
            x = st["l"] + st["tw"] / 2 + (first_step + i) * p
            check(abs((m["l"] + m["r"]) / 2 - x) < 1.5 and abs(m["w"] - 4) < 0.5 and abs(m["h"] - 4) < 0.5, f"{tag}: mark {i + 1} is not a 4px dot at step {first_step + i}")
    return st, runs, p


def sc_segs(e):
    pg = e.open(1440, 900)
    fids = flow_ids(pg)
    # All flows: at the overview no segment holds the thumb, and every arrow of every flow is on the track
    st, runs, p = check_segs(pg, "All overview")
    check(len(runs) == len(fids) and len(runs) > 1, f"All flows: {len(runs)} segments for {len(fids)} flows")
    check(abs(st["h"] - 14) < 0.01 and abs(st["wh"] - 14) < 0.01, f"the track changed the scrubber height: {st}")
    check(not any(s["cur"] for s in st["segs"]) and not st["marks"], "All overview: a segment is thick or a mark shows before the walk starts")
    # Next advances exactly one arrow, through every flow in order, and the thick segment moves when it crosses a flow boundary
    N = st["max"]
    seen = []
    for k in range(1, N + 1):
        pg.locator("#nx").click()
        check(ev(pg, "+document.querySelector('#scrub').value") == k, f"Next did not advance exactly one arrow to step {k}")
        st, runs, p = check_segs(pg, f"All step {k}")
        seen.append([i for i, s in enumerate(st["segs"]) if s["cur"]][0])
    want = [i for i, r in enumerate(runs) for _ in range(r["n"])]
    check(seen == want, f"the thick segment does not follow the walk through the flows: {seen}")
    check(len({*seen}) == len(runs), "Next did not reach every flow")
    # Back across a boundary moves it back; Escape returns to the overview with no thick segment
    b = runs[1]["s"] + 1
    pg.locator("#scrub").fill(str(b))
    st, runs, p = check_segs(pg, "All first arrow of the second flow")
    pg.locator("#pv").click()
    st, runs, p = check_segs(pg, "All Back over the boundary")
    check([i for i, s in enumerate(st["segs"]) if s["cur"]] == [0], "Back over the boundary did not return the thick segment to the first flow")
    pg.keyboard.press("Escape")
    st, runs, p = check_segs(pg, "All after Escape")
    check(not any(s["cur"] for s in st["segs"]), "Escape left a thick segment")
    # a pressed flow is the track alone: one thick segment with a mark per arrow, at the overview and on a step
    for f in [fids[0], fids[1], fids[-1]]:
        press_chip(pg, f)
        st, runs, p = check_segs(pg, f"flow {f} overview")
        check(len(st["segs"]) == 1 and len(st["marks"]) == st["max"], f"flow {f}: {len(st['segs'])} segments, {len(st['marks'])} marks for {st['max']} arrows")
        check(abs(st["segs"][0]["w"] - (st["w"] - st["tw"])) < 1 and abs(st["segs"][0]["l"] - (st["l"] + st["tw"] / 2)) < 1, f"flow {f}: the segment does not span the track")
        for k in (1, max(1, st["max"] // 2), st["max"]):
            pg.locator("#scrub").fill(str(k))
            check_segs(pg, f"flow {f} step {k}")
    # a click at the x of a step on the track gives that step (the native mapping is untouched)
    press_chip(pg, "")
    st = segs_state(pg)
    p = (st["w"] - st["tw"]) / st["max"]
    for k in sorted({1, st["max"] // 2, st["max"]}):
        pg.mouse.click(st["l"] + st["tw"] / 2 + k * p, rect(pg, "#scrub")["t"] + 7)
        check(ev(pg, "+document.querySelector('#scrub').value") == k, f"a click at the x of step {k} gave another step")
    pg.mouse.move(1439, 899)
    pg.context.close()
    # a phone: the same model at 390 wide; marks follow the 9px rule, a pressed flow shows them all, the track is a 44px tap target
    pg = e.open(390, 800)
    st, runs, p = check_segs(pg, "phone All overview")
    check(abs(st["h"] - 44) < 0.5 and abs(st["wh"] - 14) < 0.5, f"phone: the track is not a 44px tap target in a 14px cell: {st['h']} {st['wh']}")
    pg.locator("#nx").click()
    check_segs(pg, "phone All step 1")
    press_chip(pg, fids[0])
    st, runs, p = check_segs(pg, "phone flow overview")
    check(len(st["marks"]) == st["max"], "phone: a pressed flow does not show a mark per arrow")
    press_chip(pg, "")
    st = segs_state(pg)
    print(f"      px per step at 390 wide: {(st['w'] - st['tw']) / st['max']:.2f} ({st['max']} steps over a usable {st['w'] - st['tw']:.0f}px)")


def head_state(pg):
    """Header and chip bar positions, the scroll offset, and whether the drawing sheet is the element 4px above the chip bar's top edge at its horizontal centre."""
    return ev(pg, """()=>{const h=document.querySelector('header').getBoundingClientRect(),c=document.querySelector('#chipbar').getBoundingClientRect();
      const el=document.elementFromPoint(c.left+c.width/2,c.top-4);
      return {ht:h.top,hb:h.bottom,ct:c.top,y:scrollY,max:document.documentElement.scrollHeight-innerHeight,sheetAbove:!!el&&!!el.closest('.sheet'),pos:getComputedStyle(document.querySelector('header')).position}}""")


# computed border widths and colours of the four sides of an element: a box has no edge on one side only
SIDES = "s=>{const c=getComputedStyle(document.querySelector(s));return ['Top','Right','Bottom','Left'].map(k=>[c['border'+k+'Width'],c['border'+k+'Color']])}"


def no_one_sided(pg, sels, tag):
    for sel in sels:
        if not count(pg, sel):
            continue
        sides = ev(pg, SIDES, sel)
        widths = {x[0] for x in sides}
        check(widths == {"0px"} or (len(widths) == 1 and len({x[1] for x in sides}) == 1), f"{tag}: {sel} has a one-sided edge: {sides}")


def no_upper(pg, root, tag):
    bad = ev(pg, "r=>[...document.querySelector(r).querySelectorAll('*')].concat([document.querySelector(r)]).filter(x=>getComputedStyle(x).textTransform!=='none').map(x=>x.tagName+'.'+x.className)", root)
    check(not bad, f"{tag}: upper-cased or transformed text in {root}: {bad[:3]}")


def render_mut(e, mutate, tag):
    """Render the spec with a change into .temp/suite/<spec>/<tag>.html and return its path."""
    spec = spec_json(e)
    mutate(spec)
    d = SUITE / e.spec["name"]
    d.mkdir(parents=True, exist_ok=True)
    j, h = d / f"{tag}.json", d / f"{tag}.html"
    j.write_text(json.dumps(spec), encoding="utf-8")
    r = subprocess.run(["uv", "run", str(RENDER), str(j), "-o", str(h)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    check(r.returncode == 0, f"render of the {tag} variant failed: {r.stderr[:300]!r}")
    return h


def sc_header(e):
    spec = spec_json(e)
    want = norm(spec.get("intro", ""))
    want_sub = norm(spec.get("subintro", ""))
    for w, h in ((1440, 900), (390, 800)):
        tag = f"{e.spec['name']} {w}x{h}"
        pg = e.open(w, h)
        check(want and norm(txt(pg, "#intro")) == want, f"{tag}: the main description is not the spec intro: {norm(txt(pg, '#intro'))[:60]!r}")
        check(norm(txt(pg, "#subintro")) == want_sub, f"{tag}: the sub description is not the spec subintro: {norm(txt(pg, '#subintro'))[:60]!r}")
        check(ev(pg, "document.querySelector('#intro').closest('header')!==null&&document.querySelector('#subintro').closest('header')!==null"), f"{tag}: a description is not in the header")
        r1, ri, rl, rr = rect(pg, "header h1"), rect(pg, "#intro"), rect(pg, ".hd-l"), rect(pg, ".hd-r")
        if w >= 1100:
            # open columns: the title is left, the description right, a wide gap between and no element in it
            check(r1["r"] <= ri["l"] - 40 and abs(r1["t"] - ri["t"]) < 40, f"{tag}: the title is not left of the description: {r1} {ri}")
            gx, gy = (rl["r"] + rr["l"]) / 2, ri["t"] + 6
            check(rr["l"] - rl["r"] >= 40, f"{tag}: the gap between the columns is under 40px: {rl} {rr}")
            between = ev(pg, "([x,y])=>document.elementsFromPoint(x,y).map(e=>e.tagName)", [gx, gy])
            check(set(between) <= {"HEADER", "MAIN", "BODY", "HTML"}, f"{tag}: an element sits between title and description: {between}")
            plain = ev(pg, "()=>['header','.hd-l','.hd-r'].map(s=>{const c=getComputedStyle(document.querySelector(s));return [c.borderTopWidth,c.borderLeftWidth,c.boxShadow,c.backgroundColor,c.backgroundImage]})")
            check(all(x[0] == "0px" and x[1] == "0px" and x[2] == "none" and x[4] == "none" for x in plain), f"{tag}: the header or a column has a border, shadow or image: {plain}")
        else:
            check(ri["t"] >= r1["b"] - 0.5 and ri["l"] >= 0 and ri["r"] <= w + 0.5, f"{tag}: the description is not under the title: {r1} {ri}")
            if count(pg, ".hd-f"):
                check(rect(pg, ".hd-f")["t"] >= rr["b"] - 0.5, f"{tag}: the facts are not under the description: {rr} {rect(pg, '.hd-f')}")
        check(want[:40] not in norm(txt(pg, "#cap")) and ev(pg, "document.querySelector('#bar').contains(document.querySelector('#intro'))") is False, f"{tag}: the intro is in the player")
        check(norm(txt(pg, "#cap")) == "All flows", f"{tag}: the player with no step holds {norm(txt(pg, '#cap'))!r}")
        no_hscroll(pg, f"{tag} header")
        # the caption has no coloured bar and no room kept for one, with and without a pressed flow; no box of the header or the player has a one-sided edge
        cap = ev(pg, "()=>{const c=getComputedStyle(document.querySelector('#cap'));return [c.borderLeftWidth,c.paddingLeft]}")
        check(cap == ["0px", "0px"], f"{tag}: the caption keeps a left bar or padding: {cap}")
        fid = flow_ids(pg)[0]
        press_chip(pg, fid)
        cap = ev(pg, "()=>{const c=getComputedStyle(document.querySelector('#cap'));return [c.borderLeftWidth,c.paddingLeft]}")
        check(cap == ["0px", "0px"], f"{tag}: the caption of a pressed flow keeps a left bar or padding: {cap}")
        no_one_sided(pg, ["#cap", "#bar", "header", ".hd-f li", ".hd-f .ic", ".hd-r", ".hd-l"], tag)
        no_upper(pg, "header", tag)
        press_chip(pg, "")
        if w < 700:
            hh = rect(pg, "header")["h"]
            # the phone header is bounded by the cut of its descriptions (four lines and two, a tap opens them), not by a share of the screen: a spec with a long description, a sub description and facts may pass 30 percent, so that share is only checked when nothing is cut
            shown = ev(pg, """()=>['#intro','#subintro'].map(s=>{const x=document.querySelector(s);if(!x||!x.textContent.trim())return [0,0];
              return [Math.round(x.clientHeight/parseFloat(getComputedStyle(x).lineHeight)),+(x.scrollHeight>x.clientHeight+1)]})""")
            check(shown[0][0] <= 4 and shown[1][0] <= 2, f"{tag}: the closed descriptions show {shown[0][0]} and {shown[1][0]} lines, want at most 4 and 2")
            if not (shown[0][1] or shown[1][1]):
                check(hh <= 0.30 * h, f"{tag}: the header is {hh:.0f}px with no description cut, over 30 percent of {h}")
            # a description that is cut at its lines is a button that opens and closes; one that fits is plain text
            for sel in ("#intro", "#subintro"):
                if not norm(txt(pg, sel)):
                    continue
                cut = ev(pg, "s=>{const x=document.querySelector(s);return x.scrollHeight>x.clientHeight+1}", sel)
                role = attr(pg, sel, "role")
                check((role == "button") == cut, f"{tag}: {sel} is cut={cut} but role={role}")
                if cut:
                    pg.locator(sel).click()
                    check(attr(pg, sel, "aria-expanded") == "true" and ev(pg, "s=>{const x=document.querySelector(s);return x.scrollHeight<=x.clientHeight+1}", sel), f"{tag}: a tap does not open {sel}")
                    pg.locator(sel).focus()
                    pg.keyboard.press("Enter")
                    check(attr(pg, sel, "aria-expanded") == "false", f"{tag}: Enter does not close {sel}")
                    pg.locator(sel).focus()
                    pg.keyboard.press(" ")
                    check(attr(pg, sel, "aria-expanded") == "true", f"{tag}: Space does not open {sel}")
                    pg.locator(sel).click()
        s0 = head_state(pg)
        check(s0["ht"] >= -0.5 and s0["hb"] > 0 and s0["pos"] == "static", f"{tag}: header not in place at the top, or not a plain block: {s0}")
        if s0["max"] < 700:
            print(f"  {tag}: page too short to scroll 600px, scroll part skipped", flush=True)
        else:
            # the header is plain page content: after 600px it is wholly above the viewport, the chip bar is stuck at its offset and no drawing shows above it; at the top again the header is in place
            pg.mouse.move(w // 2, h // 2)
            pg.evaluate("window.scrollTo(0, 600)")
            s1 = until(lambda: head_state(pg), lambda v: v["y"] == 600, f"{tag}: page scrolls down 600px")
            stuck = ev(pg, "parseFloat(getComputedStyle(document.querySelector('#chipbar')).top)")
            check(s1["hb"] < 0, f"{tag}: the header's bottom is not above the viewport top after 600px: {s1}")
            check(abs(s1["ct"] - stuck) <= 1, f"{tag}: the chip bar is at {s1['ct']}, not at its sticky offset {stuck}: {s1}")
            check(not s1["sheetAbove"], f"{tag}: the drawing sheet shows above the chip bar: {s1}")
            check(not ev(pg, "document.body.classList.contains('hh')") and ev(pg, "document.documentElement.style.getPropertyValue('--hh')") == "", f"{tag}: a header hide state is left on the page")
            pg.evaluate("window.scrollTo(0, 0)")
            s3 = until(lambda: head_state(pg), lambda v: v["y"] == 0, f"{tag}: back at the top")
            check(s3["ht"] >= -0.5 and s3["hb"] > 20, f"{tag}: header not in place at the top again: {s3}")
            if w >= 700:
                check(ev(pg, "(()=>{const i=document.querySelector('#intro');return i.scrollHeight<=i.clientHeight+1&&getComputedStyle(i).webkitLineClamp==='none'})()"), f"{tag}: the intro is cut at the top of the page")
        # Fit: the header is not displayed
        pg.locator("#fitbtn").click()
        check(ev(pg, "getComputedStyle(document.querySelector('header')).display") == "none", f"{tag}: header shown in Fit")
        pg.context.close()


def sc_title(e):
    """The header's title and facts: step-down of a long title, the derived services count, the facts from the spec, Night icons, narrow screens."""
    sys.path.insert(0, str(RENDER.parent))
    import render as rr
    spec = spec_json(e)
    index = rr.load_index()
    n_services = rr.service_count(spec, index)
    facts = spec.get("facts") or {}
    if e.spec["name"] == "ecommerce":
        check(n_services == 28, f"the e-commerce drawing should count 28 services, the renderer counted {n_services}")
    long_title = "Order, payment and fulfilment platform for a regional e-commerce marketplace on AWS."
    check(len(long_title) == 84, "the injected title is not 84 characters")
    both = {"region": "ap-southeast-1", "azs": 2}

    def facts_state(pg):
        return ev(pg, """()=>[...document.querySelectorAll('.hd-f li')].map(li=>{const u=li.querySelector('use'),sym=u&&document.querySelector(u.getAttribute('href')),r=li.querySelector('.ic').getBoundingClientRect(),cs=getComputedStyle(li.querySelector('.ic'));
          return {text:li.innerText.replace(/\\s+/g,' ').trim(),bold:[...li.querySelectorAll('b')].map(b=>b.textContent),sym:!!sym&&sym.childElementCount>0,w:r.width,bg:cs.backgroundColor,pad:cs.paddingLeft,label:li.textContent}})""")

    def facts_ok(pg, tag, want_services, want_facts):
        st = facts_state(pg)
        exp = (1 if want_services else 0) + (1 if want_facts.get("region") else 0) + (1 if want_facts.get("azs") else 0)
        check(len(st) == exp, f"{tag}: {len(st)} fact(s) shown, expected {exp}: {st}")
        check(count(pg, ".hd-f") == (1 if exp else 0), f"{tag}: the facts line is {'missing' if exp else 'shown with nothing to show'}")

        def href(i):
            return ev(pg, "document.querySelectorAll('.hd-f li')[%d].querySelector('use').getAttribute('href')" % i)
        k = 0
        if want_services:
            check(st[0]["bold"] == [str(want_services)] and "AWS service" in st[0]["text"], f"{tag}: the services fact reads {st[0]['text']!r}, expected {want_services}")
            check(href(0) == "#h-group-aws-cloud", f"{tag}: the services fact has no AWS Cloud icon")
            k = 1
        if want_facts.get("region"):
            f = st[k]
            check(href(k) == "#h-group-region", f"{tag}: the region fact has no Region icon")
            check(f["bold"] == [want_facts["region"]] and "Availability" not in f["label"], f"{tag}: the region is not its own item: {f}")
            k += 1
        if want_facts.get("azs"):
            f = st[k]
            word = "Zone" if want_facts["azs"] == 1 else "Zones"
            check(href(k) == "#h-group-virtual-private-cloud-vpc", f"{tag}: the AZ fact has no VPC group icon")
            check(f["bold"] == [str(want_facts["azs"])] and f"Availability {word}" in f["label"] and (want_facts.get("region") or "\0") not in f["label"], f"{tag}: the AZ fact is not its own item: {f}")
            check(count(pg, ".hd-f li:last-child .az-l") == 1 and count(pg, ".hd-f li:last-child .az-s") == 1, f"{tag}: the AZ item lacks its full or short label")
        for f in st:
            check(f["sym"] and f["w"] >= 17, f"{tag}: a fact icon is missing or tiny: {f}")

    # default page: the derived count, and region and zones only where the spec gives them
    pg = e.open(1440, 900)
    facts_ok(pg, f"{e.spec['name']} default", n_services, facts)
    short_size = ev(pg, "parseFloat(getComputedStyle(document.querySelector('header h1')).fontSize)")
    check(ev(pg, "document.querySelector('header').dataset.len") == ("long" if len(spec.get("title", "")) > 44 else "short"), "data-len does not follow the title length")
    no_upper(pg, "header", "title")
    # Night: every fact icon sits on a white tile, so the dark AWS Cloud tile reads on the dark page
    if count(pg, ".hd-f"):
        light_bg = {f["bg"] for f in facts_state(pg)}
        check("rgb(255, 255, 255)" not in light_bg, f"the light page already shows the white tile: {light_bg}")
        pg.locator("#neon").click()
        pg.wait_for_timeout(200)
        night = facts_state(pg)
        check(all(f["bg"] == "rgb(255, 255, 255)" and f["pad"] != "0px" for f in night), f"a Night fact icon is not on a white tile: {night}")
        text_rgb = ev(pg, "getComputedStyle(document.querySelector('.hd-f b')).color")
        check(text_rgb != "rgb(22, 32, 43)", f"the Night facts keep the light-page ink: {text_rgb}")
    pg.context.close()

    # a long title (84 characters) with the region and zones: smaller type, no overflow, no overlap with the description
    url = render_mut(e, lambda s: s.update(title=long_title, facts=both), "long").as_uri()
    for w, h in ((1440, 900), (1100, 800), (390, 800), (320, 700)):
        tag = f"{e.spec['name']} long {w}x{h}"
        pg = e.open(w, h, url=url)
        check(ev(pg, "document.querySelector('header').dataset.len") == "long", f"{tag}: the long title is not marked long")
        size = ev(pg, "parseFloat(getComputedStyle(document.querySelector('header h1')).fontSize)")
        if w >= 1100:
            check(size < short_size, f"{tag}: the long title ({size}px) does not step down from the short one ({short_size}px)")
        h1, hd, ri = rect(pg, "header h1"), rect(pg, "header"), rect(pg, "#intro")
        check(ev(pg, "(()=>{const t=document.querySelector('header h1');return t.scrollWidth<=t.clientWidth+1})()"), f"{tag}: the title overflows its box")
        check(h1["l"] >= -0.5 and h1["r"] <= w + 0.5 and h1["r"] <= hd["r"] + 0.5, f"{tag}: the title leaves the screen: {h1}")
        if w >= 1100 and norm(txt(pg, "#intro")):
            check(h1["r"] <= ri["l"] - 40, f"{tag}: the title runs into the description: {h1} {ri}")
        no_hscroll(pg, tag)
        facts_ok(pg, tag, n_services, both)
        if w == 390:
            print(f"  {tag}: header {hd['h']:.0f}px = {hd['h'] / h * 100:.1f}% of {h}", flush=True)
            check(hd["h"] <= 0.33 * h, f"{tag}: the long-title header with facts is {hd['h']:.0f}px, over 33 percent")
        pg.context.close()

    # one fact only: services without facts, then nothing to show at all
    url = render_mut(e, lambda s: s.pop("facts", None), "nofacts").as_uri()
    pg = e.open(1440, 900, url=url)
    facts_ok(pg, f"{e.spec['name']} no facts", n_services, {})
    pg.context.close()

    def bare(s):
        s.pop("facts", None)
        for n in s.get("nodes", []):
            n["icon"] = "res-users"
        for g in s.get("groups", []):
            g.pop("icon", None)
            if g.get("type") in ("eks", "ecs"):
                g["type"] = "services"
    url = render_mut(e, bare, "bare").as_uri()
    for w, h in ((1440, 900), (390, 800)):
        pg = e.open(w, h, url=url)
        check(count(pg, ".hd-f") == 0 and count(pg, ".hd-f li") == 0, f"{e.spec['name']} bare {w}: a facts line shows although there is nothing to show")
        no_hscroll(pg, f"bare {w}")
        pg.context.close()
    url = render_mut(e, lambda s: (bare(s), s.update(facts={"azs": 3})), "azsonly").as_uri()
    pg = e.open(1440, 900, url=url)
    facts_ok(pg, f"{e.spec['name']} azs only", 0, {"azs": 3})
    pg.context.close()

    # facts.services replaces the derived count, with and without the other facts
    over = n_services + 5
    url = render_mut(e, lambda s: s.update(facts={"services": over, **both}), "override").as_uri()
    pg = e.open(1440, 900, url=url)
    facts_ok(pg, f"{e.spec['name']} services override", over, both)
    pg.context.close()
    url = render_mut(e, lambda s: s.update(facts={"services": 1}), "override1").as_uri()
    pg = e.open(1440, 900, url=url)
    check("1 AWS service" in norm(txt(pg, ".hd-f")) and "services" not in norm(txt(pg, ".hd-f")), f"{e.spec['name']}: an override of 1 does not read '1 AWS service'")
    facts_ok(pg, f"{e.spec['name']} services override only", 1, {})
    pg.context.close()

    # the two description levels: the main description is always the upper level, short or long, wide or phone
    long_intro = "The e-commerce sample runs a storefront, checkout and fulfilment on AWS: customers reach it through Route 53 and CloudFront, an Application Load Balancer sends traffic to containers on Fargate, orders land in Aurora, payments arrive by webhook, events flow to an analytics lake, and a Bedrock agent answers assistant questions. The paragraph is long on purpose, to show that the main description keeps its own level above the muted one."
    check(len(long_intro) > 220, "the injected main description is not over 220 characters")
    sub_text = "A stand-in sub description of the e-commerce sample."
    levels = {}
    for name, intro in (("short", "A storefront on AWS."), ("long", long_intro)):
        url = render_mut(e, lambda s, t=intro: s.update(intro=t, subintro=sub_text), "levels-" + name).as_uri()
        for w, h, gap in ((1440, 900, 2), (390, 800, 1.5)):
            tag = f"{e.spec['name']} {name} intro {w}x{h}"
            pg = e.open(w, h, url=url)
            st = ev(pg, """()=>{const g=id=>{const c=getComputedStyle(document.querySelector(id));return {size:parseFloat(c.fontSize),weight:c.fontWeight,color:c.color}};return {main:g('#intro'),sub:g('#subintro')}}""")
            levels[f"{name} {w}"] = st
            check(st["main"]["size"] >= st["sub"]["size"] + gap, f"{tag}: the main description ({st['main']['size']}px) is not {gap}px above the sub ({st['sub']['size']}px)")
            check(st["main"]["weight"] == "500", f"{tag}: the main description has weight {st['main']['weight']}")
            check(st["main"]["color"] != st["sub"]["color"], f"{tag}: the main description has the muted colour {st['main']['color']}")
            pg.context.close()
    print(f"  description levels: {levels}", flush=True)

    # 320 wide: no sideways scroll with the default page
    pg = e.open(320, 700)
    no_hscroll(pg, f"{e.spec['name']} 320")
    pg.context.close()

    # the column split at 1440: 50/50 for a short intro, 40/60 for a long one; the description spans its column; no description keeps one column
    def split(pg, tag, want_l, want_r):
        rl, rr_, hd = rect(pg, ".hd-l"), rect(pg, ".hd-r"), rect(pg, "header")
        tot = rl["w"] + rr_["w"]
        check(abs(rl["w"] - tot * want_l) <= 2 and abs(rr_["w"] - tot * want_r) <= 2, f"{tag}: columns are {rl['w']:.1f} and {rr_['w']:.1f}, expected {want_l:.0%}/{want_r:.0%}")
        cs = ev(pg, "()=>{const c=getComputedStyle(document.querySelector('.hd-r'));return c.maxWidth}")
        check(cs == "none", f"{tag}: .hd-r has a max-width of {cs}")
        inner = ev(pg, "()=>[...document.querySelectorAll('#intro,#subintro')].filter(x=>x.textContent.trim()).map(x=>x.getBoundingClientRect().width)")
        check(all(abs(x - rr_["w"]) <= 1 for x in inner), f"{tag}: a description does not fill its column ({rr_['w']:.1f}): {inner}")
    short_url = render_mut(e, lambda s: s.update(intro="A short description of the platform."), "introshort").as_uri()
    long_url = render_mut(e, lambda s: s.update(intro="A long description. " * 20), "introlong").as_uri()
    for url, name, want in ((short_url, "short", (0.5, 0.5)), (long_url, "long", (0.4, 0.6))):
        pg = e.open(1440, 900, url=url)
        check(ev(pg, "document.querySelector('header').dataset.intro") == name, f"{e.spec['name']} {name} intro: data-intro is not {name}")
        split(pg, f"{e.spec['name']} {name} intro 1440", *want)
        pg.context.close()
    url = render_mut(e, lambda s: (s.pop("intro", None), s.pop("subintro", None)), "nointro").as_uri()
    pg = e.open(1440, 900, url=url)
    check(ev(pg, "document.querySelector('header').classList.contains('solo')") and len(ev(pg, "getComputedStyle(document.querySelector('header')).gridTemplateColumns").split()) == 1, f"{e.spec['name']} no description: the header does not keep one column")
    pg.context.close()
    url = render_mut(e, lambda s: s.update(intro="A long description. " * 20), "introlong").as_uri()
    pg = e.open(390, 800, url=url)
    check(len(ev(pg, "getComputedStyle(document.querySelector('header')).gridTemplateColumns").split()) == 1, f"{e.spec['name']} phone long intro: the header is not one column")
    pg.context.close()


def sc_keys(e):
    pg = e.open(1440, 900)
    val = lambda: ev(pg, "+document.querySelector('#scrub').value")
    for sel, key in (("#pv", "Left arrow"), ("#nx", "Right arrow")):
        check(key in attr(pg, sel, "data-tip"), f"{sel} tip does not name the {key}")
    press_chip(pg, flow_ids(pg)[0])
    n = int(attr(pg, "#scrub", "max"))
    ev(pg, "document.activeElement&&document.activeElement.blur()")
    pg.keyboard.press("ArrowLeft")
    check(val() == 0, "Left at the overview moved the scrubber")
    pg.keyboard.press("ArrowRight")
    check(val() == 1 and txt(pg, "#hop").startswith(f"Arrow {step_name(pg, 1)}: "), "Right did not start the walk")
    if n > 1:
        pg.keyboard.press("ArrowRight")
        check(val() == 2, "Right did not step forward")
        pg.keyboard.press("ArrowLeft")
        check(val() == 1, "Left did not step back")
    pg.keyboard.press("ArrowLeft")
    check(val() == 0 and not cls(pg, ".sheet", "walk"), "Left from step 1 is not the overview")
    for _ in range(n + 2):
        pg.keyboard.press("ArrowRight")
    check(val() == n, f"Right past the end: {val()}")
    # focus on the scrubber: the range input steps itself, so one key press is exactly one step
    pg.locator("#scrub").fill(str(max(n - 1, 1)))
    start = val()
    pg.locator("#scrub").focus()
    pg.keyboard.press("ArrowLeft")
    check(val() == start - 1, f"one Left on #scrub moved {start} -> {val()}")
    pg.keyboard.press("ArrowRight")
    check(val() == start, f"one Right on #scrub moved to {val()}, want {start}")
    # focus on a button: the keys still walk
    pg.locator("#f-all").focus()
    pg.keyboard.press("ArrowRight")
    check(val() == min(start + 1, n), "Right with a chip focused did not walk")
    # a text field keeps its own arrow keys
    ev(pg, "(()=>{const i=document.createElement('input');i.type='text';i.id='tf';i.value='abc';document.body.append(i);i.focus()})()")
    before = val()
    pg.keyboard.press("ArrowLeft")
    pg.keyboard.press("ArrowRight")
    check(val() == before, "arrow keys walked while a text field had focus")
    ev(pg, "document.querySelector('#tf').remove()")


SVGNS = "{http://www.w3.org/2000/svg}"
WALK_CLASSES = {"now", "past", "seen", "off", "on", "link", "me", "near", "sel", "walk", "nb"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def export(pg, fmt, expect=None):
    """open the menu, pick a format, return (suggested file name, bytes)."""
    pg.locator("#dl").click()
    with pg.expect_download(timeout=40000) as d:
        pg.locator(f'#dlmenu [data-fmt="{fmt}"]').click()
    dl = d.value
    name = dl.suggested_filename
    data = Path(dl.path()).read_bytes()
    check(not ev(pg, "document.querySelector('#hop').textContent").startswith("The picture could not"), "export reported a failure")
    return name, data


def style_of(el):
    out = {}
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def flow_elems(root):
    return [el for el in root.iter(f"{SVGNS}path") if "flow" in (el.get("class") or "").split()]


def screen_flow_state(pg):
    return ev(pg, """()=>[...document.querySelectorAll('path.flow')].map(p=>{const c=getComputedStyle(p);return [+c.opacity,parseFloat(c.strokeWidth),c.stroke]})""")


def screen_node_opacity(pg):
    return ev(pg, "()=>[...document.querySelectorAll('.node')].map(n=>+getComputedStyle(n).opacity)")


def vb_size(pg):
    return ev(pg, "(()=>{const v=document.querySelector('.sheet svg').viewBox.baseVal;return [Math.round(v.width),Math.round(v.height)]})()")


def check_svg(pg, data, tag, want_flow, fonts):
    """the exported SVG is a standalone, still drawing of the overview as the screen shows it."""
    text = data.decode("utf-8")
    root = ET.fromstring(text)
    check(root.tag == f"{SVGNS}svg" and root.get("viewBox"), f"{tag}: not an svg with a viewBox")
    for el in root.iter():
        toks = set((el.get("class") or "").split())
        check(not (toks & WALK_CLASSES), f"{tag}: walk or hover class {toks & WALK_CLASSES} on <{el.tag.split('}')[1]}>")
        check(el.tag != f"{SVGNS}animateMotion" and "pkt" not in toks, f"{tag}: packet or animateMotion in the picture")
        check(el.tag not in (f"{SVGNS}animate", f"{SVGNS}set", f"{SVGNS}animateTransform"), f"{tag}: animation element in the picture")
        check(el.get("tabindex") is None, f"{tag}: tabindex left in the picture")
    check("<script" not in text and "href=\"http" not in text and "url(http" not in text and "stylesheet" not in text, f"{tag}: the picture refers to something outside itself")
    check(not re.search(r"var\(--", text), f"{tag}: the picture still uses a page custom property")
    st = [style_of(el) for el in flow_elems(root)]
    scr = want_flow
    check(len(st) == len(scr), f"{tag}: {len(st)} flow paths in the picture, {len(scr)} on the screen")
    for i, (a, b) in enumerate(zip(st, scr)):
        check(abs(float(a["opacity"]) - b[0]) < 0.02, f"{tag}: arrow {i} opacity {a['opacity']} != screen {b[0]}")
        check(abs(float(a["stroke-width"].replace("px", "")) - b[1]) < 0.05, f"{tag}: arrow {i} stroke-width {a['stroke-width']} != screen {b[1]}")
        check(a["stroke"] == b[2], f"{tag}: arrow {i} stroke {a['stroke']} != screen {b[2]}")
    if fonts:
        check_faces(text, tag)
    return root


def check_faces(text, tag):
    if True:
        faces = re.findall(r"@font-face\s*\{[^}]*\}", text)
        fam = set()
        for f in faces:
            if "src:url(data:font/" in f:
                lo_hi = [int(x) for x in re.search(r"font-weight:\s*([\d ]+);", f).group(1).split()]
                fam |= {(re.search(r'font-family:\s*"([^"]+)"', f).group(1), w) for w in (400, 500, 600, 700) if lo_hi[0] <= w <= lo_hi[-1]}
        want = {("IBM Plex Sans", w) for w in (400, 500, 600, 700)} | {("IBM Plex Mono", 500)}
        check(fam == want, f"{tag}: embedded faces {sorted(fam)} != {sorted(want)}")
        check(all(len(re.search(r"base64,([^)]*)\)", f).group(1)) > 5000 for f in faces), f"{tag}: an embedded font is too small")


IMG_JS = """async ([b,mime])=>{const i=new Image();await new Promise((ok,no)=>{i.onload=ok;i.onerror=no;i.src='data:'+mime+';base64,'+b});
  const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const g=c.getContext('2d');g.drawImage(i,0,0);
  return {w:i.naturalWidth,h:i.naturalHeight,px:[...g.getImageData(12,12,1,1).data]}}"""


def decode_img(pg, data, mime):
    return ev(pg, IMG_JS, [base64.b64encode(data).decode(), mime])


def net_up():
    try:
        urllib.request.urlopen("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans", timeout=6).read(100)
        return True
    except Exception:
        return False


NET = {}


def have_net():
    if "up" not in NET:
        NET["up"] = net_up()
    return NET["up"]


def menu_state(pg):
    return ev(pg, "()=>({hidden:document.querySelector('#dlmenu').hidden,exp:document.querySelector('#dl').getAttribute('aria-expanded')})")


def check_menu(pg, w, h, tag):
    """open, position, keyboard, Escape, outside tap and pick of the download menu."""
    btn = rect(pg, "#dl")
    check(attr(pg, "#dl", "aria-haspopup") == "menu" and attr(pg, "#dl", "aria-expanded") == "false", f"{tag}: #dl attributes")
    check(attr(pg, "#dl", "aria-label") and ev(pg, "document.querySelector('#dl').dataset.tip"), f"{tag}: #dl has no label or tip")
    check(ev(pg, "document.querySelector('#dl use').getAttribute('href')") == "#i-download", f"{tag}: #dl icon")
    check(menu_state(pg)["hidden"], f"{tag}: menu open on load")
    pg.locator("#dl").click()
    s = menu_state(pg)
    check(not s["hidden"] and s["exp"] == "true", f"{tag}: click did not open the menu: {s}")
    m, bar = rect(pg, "#dlmenu"), rect(pg, "#bar")
    btn = rect(pg, "#dl")
    if w > 700 and ev(pg, "document.body.classList.contains('fit')"):
        check(m["r"] <= btn["l"] + 0.5 and m["t"] >= btn["t"] - 0.5, f"{tag}: menu not left of its button: {m} {btn}")
    else:
        check(m["t"] >= btn["b"] - 0.5, f"{tag}: menu not below its button: {m} {btn}")
    check(inside(m, w, h), f"{tag}: menu outside the viewport: {m}")
    check(apart(m, bar), f"{tag}: menu covers the player: {m} {bar}")
    for i in ev(pg, "[...document.querySelectorAll('.chip')].map(c=>c.id)"):
        if ev(pg, "i=>getComputedStyle(document.querySelector('#'+i)).position", i) == "fixed":
            check(apart(m, rect(pg, "#" + i)), f"{tag}: menu covers rail chip {i}")
    items = ev(pg, "[...document.querySelectorAll('#dlmenu [data-fmt]')].filter(b=>!b.hidden).map(b=>b.dataset.fmt)")
    check(items[:2] == ["svg", "png"], f"{tag}: menu items {items}")
    check(ev(pg, "document.activeElement.dataset.fmt") == "svg", f"{tag}: focus not on the first item after opening")
    # keyboard: Down and Up move inside the menu, Left and Right do not walk the arrows
    pg.keyboard.press("ArrowDown")
    check(ev(pg, "document.activeElement.dataset.fmt") == "png", f"{tag}: ArrowDown did not reach PNG")
    pg.keyboard.press("ArrowUp")
    check(ev(pg, "document.activeElement.dataset.fmt") == "svg", f"{tag}: ArrowUp did not return to SVG")
    pg.keyboard.press("End")
    check(ev(pg, "document.activeElement.dataset.fmt") == items[-1], f"{tag}: End did not reach the last item")
    pg.keyboard.press("ArrowRight")
    check(not cls(pg, ".sheet", "walk"), f"{tag}: ArrowRight in the menu walked the arrows")
    # Escape closes and returns focus
    pg.keyboard.press("Escape")
    check(menu_state(pg)["hidden"] and active(pg) == "dl" and attr(pg, "#dl", "aria-expanded") == "false", f"{tag}: Escape: {menu_state(pg)} focus {active(pg)!r}")
    # outside tap
    pg.locator("#dl").click()
    pg.mouse.click(3, h - 3 if w < 700 else 3)
    check(menu_state(pg)["hidden"] and active(pg) == "dl", f"{tag}: outside tap: {menu_state(pg)} focus {active(pg)!r}")
    # the button toggles
    pg.locator("#dl").click()
    pg.locator("#dl").click()
    check(menu_state(pg)["hidden"], f"{tag}: second click on the button did not close the menu")
    # keyboard reach: Enter opens, Enter on an item downloads, the menu closes and focus returns
    pg.locator("#dl").focus()
    pg.keyboard.press("Enter")
    check(not menu_state(pg)["hidden"], f"{tag}: Enter did not open the menu")
    with pg.expect_download(timeout=40000):
        pg.keyboard.press("Enter")
    check(menu_state(pg)["hidden"] and active(pg) == "dl", f"{tag}: a pick left the menu open or focus elsewhere: {menu_state(pg)} {active(pg)!r}")
    # Tab out closes
    pg.keyboard.press("Enter")
    pg.keyboard.press("End")
    pg.keyboard.press("Tab")
    check(menu_state(pg)["hidden"], f"{tag}: Tab out of the menu left it open")


def sc_download(e):
    spec = e.spec["name"]
    pg = e.open()
    title = ev(pg, "document.title")
    fids = flow_ids(pg)
    check(ev(pg, "document.querySelector('[data-fmt=webp]').hidden") == (not ev(pg, "document.createElement('canvas').toDataURL('image/webp').startsWith('data:image/webp')")), "WebP item visibility does not follow the encoder")
    check_menu(pg, 1440, 900, f"{spec} 1440x900")
    # Fit: the menu sits below the button inside the viewport
    pg.locator("#fitbtn").click()
    pg.mouse.move(1439, 899)
    pg.wait_for_timeout(250)
    check_menu(pg, 1440, 900, f"{spec} Fit 1440x900")
    pg.locator("#fitbtn").click()
    pg2 = e.open(1100, 800)
    check_menu(pg2, 1100, 800, f"{spec} 1100x800")
    pg3 = e.open(1280, 600)
    pg3.locator("#fitbtn").click()
    pg3.mouse.move(1279, 599)
    pg3.wait_for_timeout(250)
    check_menu(pg3, 1280, 600, f"{spec} Fit 1280x600")
    pg4 = e.open(390, 800)
    check_menu(pg4, 390, 800, f"{spec} 390x800")
    # formats and names
    W, H = vb_size(pg)
    base = slug(title)
    # All: every arrow drawn at full strength; a walk step and a hover must not show in the picture
    scr_all = screen_flow_state(pg)
    nodes_all = screen_node_opacity(pg)
    check(all(r[0] == 1 for r in scr_all), "arrows not all at full strength on the screen at the overview")
    pg.locator("#nx").click()
    nid, x, y = pick_node(pg, edge_nodes(pg))
    pg.mouse.move(x, y)
    # the page runs with the font hosts stubbed empty here, so these pictures use the system font; the embedded faces are checked in font_checks
    fonts = False
    name, data = export(pg, "svg")
    check(name == f"{base}.svg", f"SVG file name {name!r}, want {base + '.svg'!r}")
    root = check_svg(pg, data, f"{spec} svg All", scr_all, fonts)
    check(all(abs(float(style_of(g)["opacity"]) - o) < 0.01 for g, o in zip([g for g in root.iter(f"{SVGNS}g") if "node" in (g.get("class") or "").split()], nodes_all)), "node opacities differ from the screen at All")
    check(int(root.get("width")) == W and int(root.get("height")) == H and root.get("viewBox").split()[2:] == [str(W), str(H)], "picture size is not the viewBox size")
    pg.keyboard.press("Escape")
    # PNG and WebP: 2x the viewBox
    name, data = export(pg, "png")
    check(name == f"{base}.png", f"PNG file name {name!r}")
    im = decode_img(pg, data, "image/png")
    check([im["w"], im["h"]] == [2 * W, 2 * H], f"PNG is {im['w']}x{im['h']}, want {2 * W}x{2 * H}")
    check(sum(im["px"][:3]) > 700, f"light PNG corner is not light: {im['px']}")
    if not ev(pg, "document.querySelector('[data-fmt=webp]').hidden"):
        name, data = export(pg, "webp")
        check(name == f"{base}.webp", f"WebP file name {name!r}")
        check(data[:4] == b"RIFF" and data[8:12] == b"WEBP", "WebP file is not WebP")
        im = decode_img(pg, data, "image/webp")
        check([im["w"], im["h"]] == [2 * W, 2 * H], f"WebP is {im['w']}x{im['h']}, want {2 * W}x{2 * H}")
    # a pressed flow: that flow highlighted, the others dimmed, with the name of the flow in the file name
    f = fids[0]
    press_chip(pg, f)
    until(lambda: opacities(pg, f"path.flow:not(.f-{f})"), lambda v: all(abs(o - 0.1) < 0.005 for o in v), "other flows dimmed and settled")
    until(lambda: screen_node_opacity(pg), lambda v: all(abs(o - 0.35) < 0.005 or o == 1 for o in v), "nodes settled")
    scr_f = screen_flow_state(pg)
    nodes_f = screen_node_opacity(pg)
    pg.locator("#nx").click()
    pg.mouse.move(x, y)
    name, data = export(pg, "svg")
    check(name == f"{base}-{slug(f)}.svg", f"pressed-flow file name {name!r}, want {base}-{slug(f)}.svg")
    root = check_svg(pg, data, f"{spec} svg flow {f}", scr_f, fonts)
    ops = [float(style_of(p)["opacity"]) for p in flow_elems(root)]
    check(any(o == 1 for o in ops) and any(o < 0.5 for o in ops), f"flow {f}: picture does not show one flow lit and the others dimmed: {sorted(set(ops))}")
    got = [float(style_of(g)["opacity"]) for g in root.iter(f"{SVGNS}g") if "node" in (g.get("class") or "").split()]
    check(all(abs(a - b) < 0.01 for a, b in zip(got, nodes_f)), f"node opacities differ from the screen with a flow pressed: {[(i, a, b) for i, (a, b) in enumerate(zip(got, nodes_f)) if abs(a - b) >= 0.01][:5]} {len(got)} {len(nodes_f)}")
    name, data = export(pg, "png")
    check(name == f"{base}-{slug(f)}.png", f"pressed-flow PNG file name {name!r}")
    pg.keyboard.press("Escape")
    press_chip(pg, "")
    # Night: dark sheet and tiles
    pg.locator("#neon").click()
    pg.mouse.move(1439, 899)
    pg.wait_for_timeout(300)
    name, data = export(pg, "png")
    im = decode_img(pg, data, "image/png")
    check(sum(im["px"][:3]) < 150, f"Night PNG corner is not dark: {im['px']}")
    name, data = export(pg, "svg")
    root = ET.fromstring(data.decode("utf-8"))
    check(len([r for r in root.iter(f"{SVGNS}rect") if "tile" in (r.get("class") or "").split() and style_of(r)["fill"] == "rgb(255, 255, 255)"]) > 0, "Night picture has no white icon tiles")
    check("radialGradient" in data.decode("utf-8"), "Night picture has no gradient sheet")
    pg.locator("#neon").click()
    if have_net():
        font_checks(e)
    else:
        print("  SKIP download font checks: the network to fonts.googleapis.com is down", flush=True)


def font_checks(e):
    """the first export fetches the Plex files, later exports (also after a reload) make no request, an offline export still completes."""
    ctx = e.browser.new_context(viewport={"width": 1440, "height": 900})
    pg = e.open(net=True, ctx=ctx)
    pg.wait_for_timeout(500)
    n0 = len(e.gf)
    first_data = export(pg, "svg")[1]
    first = len(e.gf) - n0
    check_faces(first_data.decode("utf-8"), "first export")
    check(first >= 1, "the first export made no request to the font hosts")
    n1 = len(e.gf)
    name, data = export(pg, "svg")
    check(len(e.gf) == n1, f"a second export made {len(e.gf) - n1} request(s) to the font hosts: {e.gf[n1:]}")
    check(b"data:font/woff2;base64" in data, "second export lost the embedded fonts")
    export(pg, "png")
    check(len(e.gf) == n1, "a PNG export made a font request")
    cached = ev(pg, "(async()=>{const c=await caches.open('awsk-fonts');return (await c.keys()).map(r=>r.url)})()")
    check(sum(u.startswith("https://fonts.gstatic.com/") for u in cached) >= 2, f"cache holds {len(cached)} entries: {cached}")
    pg.reload()
    pg.wait_for_load_state("load")
    pg.wait_for_timeout(500)
    n2 = len(e.gf)
    name, data = export(pg, "svg")
    check(len(e.gf) == n2, f"an export after a reload made {len(e.gf) - n2} request(s) to the font hosts: {e.gf[n2:]}")
    check(data.count(b"data:font/woff2;base64") == 2, "export after a reload lost the embedded fonts")
    # the same context offline: the cache still serves the fonts
    ctx.set_offline(True)
    pg.reload()
    pg.wait_for_load_state("load")
    name, data = export(pg, "svg")
    check(data.count(b"data:font/woff2;base64") == 2, "offline export with a filled cache lost the fonts")
    ctx.close()
    # a fresh context offline has an empty cache: the export completes with the system font
    ctx = e.browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.set_offline(True)
    pg = e.open(net=True, ctx=ctx)
    for fmt in ("svg", "png"):
        name, data = export(pg, fmt)
        check(len(data) > 1000, f"offline {fmt} export is empty")
        if fmt == "svg":
            check(b"@font-face" not in data, "offline export with an empty cache embeds fonts")
            check(b"IBM Plex Sans" in data, "offline export lost the font stack")
    e.errors[:] = [x for x in e.errors if "net::ERR" not in x]
    ctx.close()
    # no Cache Storage: the fonts are kept in memory for the page load
    ctx = e.browser.new_context(viewport={"width": 1440, "height": 900})
    pg = e.open(net=True, ctx=ctx, init="Object.defineProperty(window,'caches',{value:undefined,configurable:true})")
    check(ev(pg, "typeof caches") == "undefined", "caches was not removed for the fallback check")
    export(pg, "svg")
    n3 = len(e.gf)
    name, data = export(pg, "svg")
    check(len(e.gf) == n3 and data.count(b"data:font/woff2;base64") == 2, f"without Cache Storage a second export made {len(e.gf) - n3} request(s) or lost fonts")
    ctx.close()


def plain_colour(pg):
    return ev(pg, "(()=>{const p=document.querySelector('path.plain');return p?getComputedStyle(p).stroke:null})()")


def neutral_state(pg):
    return ev(pg, """()=>{const q=s=>[...document.querySelectorAll(s)];
      return {arrows:q('path.flow').map(p=>getComputedStyle(p).stroke),badges:q('.badge .bg').map(c=>getComputedStyle(c).fill),labels:q('.flabel').map(t=>getComputedStyle(t).fill),
        marks:q('marker path[class]').map(m=>getComputedStyle(m).fill),
        chips:q('.chip[data-f]').map(c=>getComputedStyle(c).borderTopColor),segs:q('#segs .sg').map(t=>getComputedStyle(t).backgroundImage)}}""")


def sc_neutral(e):
    pg = e.open()
    fids = flow_ids(pg)
    check(attr(pg, "#neutral", "aria-pressed") == "false" and not cls(pg, "body", "neutral"), "Neutral on at load")
    check(attr(pg, "#neutral", "aria-label") and ev(pg, "document.querySelector('#neutral').dataset.tip"), "Neutral button has no label or tip")
    check(ev(pg, "document.querySelector('#neutral use').getAttribute('href')") in ("#i-droplet-off", "#i-palette"), "Neutral icon")
    grey = plain_colour(pg) or PLAIN_RGB
    check(grey == PLAIN_RGB, f"plain arrow colour {grey}")
    press_chip(pg, fids[0])
    pg.mouse.move(1439, 899)
    pg.wait_for_timeout(300)
    off = neutral_state(pg)
    check(any(c != grey for c in off["arrows"]) and any(c != grey for c in off["labels"]) and any(c != grey for c in off["badges"]), "flow colours are already grey before Neutral")
    for night in (False, True):
        if night:
            pg.locator("#neon").click()
            off = neutral_state(pg)
        pg.locator("#neutral").click()
        check(attr(pg, "#neutral", "aria-pressed") == "true" and cls(pg, "body", "neutral"), "Neutral did not turn on")
        on = neutral_state(pg)
        tag = "night" if night else "light"
        for k in ("arrows", "badges", "labels", "marks"):
            check(on[k] and all(c == grey for c in on[k]), f"{tag}: Neutral left a {k[:-1]} coloured: {sorted(set(on[k]))}")
        for k in ("chips", "segs"):
            check(on[k] == off[k], f"{tag}: Neutral changed the {k}: {on[k]} vs {off[k]}")
        # a download taken with Neutral on is neutral
        name, data = export(pg, "svg")
        root = ET.fromstring(data.decode("utf-8"))
        for p in flow_elems(root):
            check(style_of(p)["stroke"] == grey, f"{tag}: exported arrow stroke {style_of(p)['stroke']}")
        badge_shapes = [c for c in root.iter(f"{SVGNS}path") if "bg" in (c.get("class") or "").split()]
        check(badge_shapes or not count(pg, ".badge"), f"{tag}: exported picture has no badge shapes")
        for c in badge_shapes:
            check(style_of(c)["fill"] == grey, f"{tag}: exported badge fill {style_of(c)['fill']}")
        labels = [t for t in root.iter(f"{SVGNS}text") if "flabel" in (t.get("class") or "").split()]
        check(labels and all(style_of(t)["fill"] == grey for t in labels), f"{tag}: exported labels not grey")
        check(all(style_of(m.find(f"{SVGNS}path"))["fill"] == grey for m in root.iter(f"{SVGNS}marker")), f"{tag}: exported markers not grey")
        pg.locator("#neutral").click()
        check(attr(pg, "#neutral", "aria-pressed") == "false" and not cls(pg, "body", "neutral"), "Neutral did not turn off")
        back = neutral_state(pg)
        check(back == off, f"{tag}: colours not restored after Neutral off")
        name, data = export(pg, "svg")
        root = ET.fromstring(data.decode("utf-8"))
        check(any(style_of(p)["stroke"] != grey for p in flow_elems(root)), f"{tag}: exported arrows grey with Neutral off")
    pg.locator("#neon").click()
    # not stored
    pg.locator("#neutral").click()
    check(ev(pg, "Object.keys(localStorage).filter(k=>/neutral/.test(k)).length") == 0, "Neutral is stored")
    pg.reload()
    pg.wait_for_load_state("load")
    check(attr(pg, "#neutral", "aria-pressed") == "false" and not cls(pg, "body", "neutral"), "Neutral came back after a reload")


def slim_tools(e, w, h):
    pg = e.open(w, h)
    cb = rect(pg, "#chipbar")
    r = {i: rect(pg, "#" + i) for i in TOOLS}
    names = list(r)
    for i, a in enumerate(names):
        check(inside(r[a], w, h) and within(r[a], cb) and r[a]["w"] > 0, f"{w}x{h}: #{a} outside the chip bar or viewport: {r[a]} {cb}")
        check(abs(r[a]["t"] - r[names[0]]["t"]) < 1, f"{w}x{h}: #{a} not on the tool row")
        for b in names[i + 1:]:
            check(apart(r[a], r[b]), f"{w}x{h}: #{a} overlaps #{b}")
    ch = rect(pg, ".chips")
    check(ch["r"] <= r["fitbtn"]["l"] + 0.5, f"{w}x{h}: the chip strip overlaps the tools: {ch} {r['fitbtn']}")
    check(ev(pg, "document.querySelector('#chipbar').scrollWidth<=document.querySelector('#chipbar').clientWidth"), f"{w}x{h}: chip bar scrolls sideways")
    no_hscroll(pg, f"{w}x{h} slim tools")


def spec_json(e):
    return json.loads(Path(e.spec["json"]).read_text(encoding="utf-8"))


def pane_state(pg):
    """Per tab: [title, aria-selected, tabindex, role of the tab, role of its pane, pane hidden]."""
    return ev(pg, """[...document.querySelectorAll('.pn-tab')].map(t=>{const p=document.getElementById(t.getAttribute('aria-controls'));
      return [t.textContent,t.getAttribute('aria-selected'),t.tabIndex,t.getAttribute('role'),p&&p.getAttribute('role'),p?p.hidden:null]})""")


def at_end(pg):
    """True when the page is scrolled to its end, where the last section cannot reach the top."""
    return ev(pg, "innerHeight+scrollY>=document.documentElement.scrollHeight-2")


def sc_panels(e):
    spec = spec_json(e)
    panels = spec.get("panels", [])
    if not panels:
        return "SKIP"
    pg = e.open()
    check(count(pg, "details") == 0 and count(pg, "summary") == 0, "a details panel is still in the page")
    check(count(pg, ".panels") == 1, "no .panels region")
    tabs_spec = [p for p in panels if p.get("presentation", "tabs") == "tabs"]
    story_spec = [p for p in panels if p.get("presentation") == "story"]
    # every element type of the spec renders as many times as the spec writes it
    want = {"paragraph": ".pn-para", "callout": ".pn-callout", "list": ".pn-list", "steps": ".pn-steps", "facts": ".pn-facts", "compare": ".pn-cmp", "quote": ".pn-quote"}
    for t, sel in want.items():
        n = sum(1 for p in panels for el in p["elements"] if el["type"] == t)
        check(count(pg, sel) == n, f"{t}: {count(pg, sel)} rendered, {n} in the spec")
    # sub-titles are sentence case, never upper-cased by a style
    for sel in (".pn-bt", ".pn-k", ".pn-tab", ".pn-toc a", ".pn-sec h2", ".pn-tg"):
        if count(pg, sel):
            check(ev(pg, "s=>getComputedStyle(document.querySelector(s)).textTransform", sel) == "none", f"{sel} is transformed to another case")
    # tabs
    if tabs_spec:
        st = pane_state(pg)
        check(len(st) == len(tabs_spec), f"tab count {len(st)} != {len(tabs_spec)}")
        check(count(pg, ".pn-tabs[role=tablist]") == 1, "no tablist")
        check(all(s[3] == "tab" and s[4] == "tabpanel" for s in st), f"tab or tabpanel roles missing: {st}")
        check([s[0] for s in st] == [p["title"] for p in tabs_spec], f"tab order differs from the spec: {[s[0] for s in st]}")
        check([s[1] for s in st] == ["true"] + ["false"] * (len(st) - 1) and [s[5] for s in st] == [False] + [True] * (len(st) - 1), f"first tab is not the only open one on load: {st}")
        arch = [p for p in tabs_spec if p["title"].lower() == "architecture explained"]
        if arch:
            check(tabs_spec[0] is arch[0] and st[0][0] == "Architecture explained", "Architecture explained is not the first tab")
        for k in range(len(st)):
            pg.locator(".pn-tab").nth(k).click()
            s2 = pane_state(pg)
            check([s[1] for s in s2] == ["true" if i == k else "false" for i in range(len(s2))], f"click on tab {k}: {s2}")
            check([s[5] for s in s2] == [i != k for i in range(len(s2))], f"click on tab {k}: panes {s2}")
            check([s[2] for s in s2] == [0 if i == k else -1 for i in range(len(s2))], f"click on tab {k}: tabindex {s2}")
        if len(st) > 1:
            pg.locator(".pn-tab").nth(0).click()
            pg.locator(".pn-tab").nth(0).focus()
            pg.keyboard.press("ArrowRight")
            check(pane_state(pg)[1][1] == "true" and active(pg) == "tab-" + attr(pg, ".pn-tab[aria-selected=true]", "id")[4:], "ArrowRight did not select and focus the next tab")
            check(not cls(pg, ".sheet", "walk") and ev(pg, "+document.querySelector('#scrub').value") == 0, "ArrowRight on a tab also walked the diagram")
            pg.keyboard.press("ArrowLeft")
            check(pane_state(pg)[0][1] == "true", "ArrowLeft did not go back")
            pg.keyboard.press("End")
            check(pane_state(pg)[-1][1] == "true", "End did not select the last tab")
            pg.keyboard.press("Home")
            check(pane_state(pg)[0][1] == "true", "Home did not select the first tab")
    # story contents
    if story_spec:
        links = count(pg, ".pn-toc a")
        check(links == len(story_spec) and count(pg, ".pn-sec") == links, f"story: {links} links for {len(story_spec)} panels")
        for k in range(links):
            pg.locator(".pn-toc a").nth(k).click()
            top = ev(pg, "k=>document.querySelectorAll('.pn-sec')[k].getBoundingClientRect().top", k)
            check(-2 <= top <= 220 or (at_end(pg) and top < 800), f"story link {k} did not bring its section to the top: top={top}")
            check(ev(pg, "k=>document.activeElement===document.querySelectorAll('.pn-sec h2')[k]", k), f"story link {k} did not focus its title")
            until(lambda: ev(pg, "[...document.querySelectorAll('.pn-toc a')].map(a=>a.getAttribute('aria-current'))"), lambda v: v.count("true") == 1 and v.index("true") == k, f"the contents mark on link {k}")
    # icons: every use points at a symbol that exists once and has drawing content, and the svg has size
    ev(pg, "document.querySelectorAll('.pn-pane').forEach(p=>p.hidden=false)")
    icons = ev(pg, """[...document.querySelectorAll('.panels use,.bs-in use')].map(u=>{const id=u.getAttribute('href').slice(1),s=document.getElementById(id),r=u.ownerSVGElement.getBoundingClientRect();
      return [id,!!s&&s.children.length>0,document.querySelectorAll('[id="'+id+'"]').length,r.width]})""")
    # every icon the spec names is drawn once (a Lucide icon only when the fixture cache holds it), as title icon, item icon or quote icon
    have = {p.stem for p in LUCIDE_CACHE.glob("*.svg")}

    def shown(v):
        return bool(v) and (not v.startswith("lucide:") or v[len("lucide:"):] in have)
    n_icons = sum(1 for p in panels for el in p["elements"] for it in (el.get("items") or [el]) if isinstance(it, dict) and shown(it.get("icon")))
    n_icons += sum(1 for p in panels for el in p["elements"] if el.get("title") and shown(el.get("title_icon")))
    check(len(icons) == n_icons, f"icons rendered: {len(icons)}, in the spec: {n_icons}")
    for id_, has, uniq, w in icons:
        check(has and uniq == 1 and w >= (16 if id_.startswith("l-") else 20), f"icon {id_} does not resolve: content {has}, ids {uniq}, width {w}")
    # the Lucide licence sits once in the page when Lucide symbols are inlined, and not at all otherwise
    html = e.spec["html"].read_text(encoding="utf-8")
    used = renderer().lucide_names(spec)
    check(html.count("lucide-static 1.73.0 - LICENSE") == (1 if used else 0), f"the Lucide licence comment appears {html.count('lucide-static 1.73.0 - LICENSE')} times for {len(used)} Lucide icons")
    check(not used or (html.index("lucide-static 1.73.0 - LICENSE") < html.index('id="l-') and "ISC License" in html), "the Lucide licence does not stand before the Lucide symbols")
    check(not ev(pg, "[...document.querySelectorAll('.pn-body')].some(b=>getComputedStyle(b).columnCount!=='auto')"), "a panel body still uses CSS columns")
    check(not ev(pg, "[...document.querySelectorAll('.pn-ti,.pn-lt')].some(t=>!t.querySelector('use'))"), "an icon tile is empty")
    dup = ev(pg, "(()=>{const c={};document.querySelectorAll('[id]').forEach(x=>c[x.id]=(c[x.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)})()")
    check(not dup, f"duplicate ids in the page: {dup}")
    # Night keeps the cards dark
    pg.locator("#neon").click()
    rgb = ev(pg, "getComputedStyle(document.querySelector('.pn-el')).backgroundColor")
    nums = [int(x) for x in re.findall(r"\d+", rgb)[:3]]
    check(sum(nums) < 300, f"panel block stays light in Night: {rgb}")
    no_hscroll(pg, "1440x900 panels")


def sc_captions(e):
    spec = spec_json(e)
    pg = e.open()
    check("sections" not in spec, "the spec still carries sections")
    flows = spec["flows"]
    check(count(pg, ".chip[data-f]:not(#f-all)") == len(flows), "chip count differs from the flows")
    for f in flows:
        press_chip(pg, f["id"])
        want = norm((f.get("lead", "") + " " + f.get("caption", "")).strip())
        check(norm(txt(pg, "#cap")) == want, f"caption of {f['id']}: {norm(txt(pg, '#cap'))!r} != {want!r}")
    # a caption holds its lead in bold and nothing from the panels
    lead = flows[0].get("lead")
    press_chip(pg, flows[0]["id"])
    if lead:
        check(norm(txt(pg, "#cap b")) == lead, "the lead of the first caption is not bold")
    ev(pg, "document.querySelector('.panels')&&document.querySelector('.panels').remove()")
    press_chip(pg, flows[-1]["id"])
    check(norm(txt(pg, "#cap")) == norm((flows[-1].get("lead", "") + " " + flows[-1].get("caption", "")).strip()), "a caption depends on the panels")


def run_check(e, mutate):
    spec = spec_json(e)
    mutate(spec)
    out = SUITE / e.spec["name"] / "mut.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec), encoding="utf-8")
    r = subprocess.run(["uv", "run", str(RENDER), str(out), "--check"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stderr


def sc_check(e):
    rc, err = run_check(e, lambda s: s.setdefault("sections", [{"title": "Old", "items": [{"text": "x"}]}]))
    check(rc == 1 and "sections" in err and "panel" in err, f"--check did not reject sections: {rc} {err[:200]!r}")
    # the first arrow of the spec has the label of its flow's letter and 1 (A1 when the first flow has arrows)
    flows = [f["id"] for f in spec_json(e).get("flows", [])]
    first = next((ed["flow"] for ed in spec_json(e).get("edges", []) if ed.get("flow")), None)
    if first:
        step = chr(65 + flows.index(first)) + "1"
        item = lambda **kw: {"type": "list", "items": [dict({"text": "x"}, **kw)]}
        rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "beside", "elements": [item(step=step)]}]))
        check(rc == 0, f"a beside item with a real step is refused: {rc} {err[:200]!r}")
        rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "beside", "elements": [item(step="Z99")]}]))
        check(rc == 1 and "names no flow arrow" in err, f"an unknown step is not refused: {rc} {err[:200]!r}")
        rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "beside", "elements": [item(step="a2")]}]))
        check(rc == 1 and "arrow label" in err, f"a malformed step is not refused: {rc} {err[:200]!r}")
        rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "tabs", "elements": [item(step=step)]}]))
        check(rc == 1 and "'beside'" in err, f"a step in a tabs panel is not refused: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "sidebar", "elements": [{"type": "paragraph", "text": "x"}]}]))
    check(rc == 1 and "unknown presentation" in err, f"an unknown presentation is not refused: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "elements": [{"type": "table", "text": "x"}]}]))
    check(rc == 1 and "type must be one of" in err, f"unknown element type not refused: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "elements": [{"type": "list", "items": [{"text": "x", "icon": "no-such-icon"}]}]}]))
    check(rc == 1 and "unknown icon" in err, f"unknown icon not refused: {rc} {err[:200]!r}")
    # panel layout, title icons and Lucide names
    one = lambda **kw: [{"title": "A", **kw.pop("panel", {}), "elements": [dict({"type": "paragraph", "text": "x"}, **kw)]}]
    for good in ("grid", "rail"):
        rc, err = run_check(e, lambda s, g=good: s.__setitem__("panels", one(panel={"layout": g})))
        check(rc == 0, f"layout {good!r} is refused: {rc} {err[:200]!r}")
    for bad in ("columns", "", 5, None):
        rc, err = run_check(e, lambda s, b=bad: s.__setitem__("panels", one(panel={"layout": b})))
        check(rc == 1 and "unknown layout" in err, f"layout {bad!r} is not refused: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "presentation": "beside", "layout": "rail", "elements": [{"type": "paragraph", "text": "x"}]}]))
    check(rc == 0 and "layout" not in err, f"a layout on a beside panel is refused or warned about: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", one(title_icon="lucide:route")))
    check(rc == 1 and "title_icon" in err and "needs a 'title'" in err, f"a title_icon without a title is not an error: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", one(title="T")))
    check(rc == 0 and "no 'title_icon'" in err, f"a title without a title_icon is not warned about with exit 0: {rc} {err[:200]!r}")
    for good in ("lucide:route", "lucide:shield-check", "lucide:x", "lucide:a-arrow-down", "amazon-simple-queue-service"):
        rc, err = run_check(e, lambda s, g=good: s.__setitem__("panels", one(title="T", title_icon=g)))
        check(rc == 0 and "no 'title_icon'" not in err, f"title_icon {good!r} is refused or warned about: {rc} {err[:200]!r}")
    for bad in ("lucide:", "lucide:Route", "lucide:two_words", "lucide:two--hyphens", "lucide:-lead", "lucide:trail-", "lucide:a b", "lucide:../x", "lucide:x.svg"):
        rc, err = run_check(e, lambda s, b=bad: s.__setitem__("panels", one(title="T", title_icon=b)))
        check(rc == 1 and "Lucide icon name" in err, f"title_icon {bad!r} is not refused as a bad Lucide name: {rc} {err[:200]!r}")
        rc, err = run_check(e, lambda s, b=bad: s.__setitem__("panels", [{"title": "A", "elements": [{"type": "list", "items": [{"text": "x", "icon": b}]}]}]))
        check(rc == 1 and "Lucide icon name" in err, f"an item icon {bad!r} is not refused as a bad Lucide name: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", one(title="T", title_icon="no-such-icon")))
    check(rc == 1 and "unknown icon" in err, f"an unknown AWS id as title_icon is not an error: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", [{"title": "A", "elements": [{"type": "quote", "text": "x", "source": "y", "icon": "lucide:Bad"}]}]))
    check(rc == 1 and "Lucide icon name" in err, f"a quote icon with a bad Lucide name is not refused: {rc} {err[:200]!r}")
    # elements keep the order written: a paragraph after the first element is not the lead and is warned about in tabs and story, not in a beside list
    late = [{"type": "callout", "text": "first"}, {"type": "paragraph", "text": "second"}]
    for pres, warned in (("tabs", True), ("story", True), ("beside", False)):
        rc, err = run_check(e, lambda s, p=pres: s.__setitem__("panels", [{"title": "A", "presentation": p, "elements": late}]))
        check(rc == 0 and ("is not the lead" in err) == warned, f"a later paragraph in a {pres} panel: exit {rc}, warned {'is not the lead' in err}, want {warned}")
    rc, err = run_check(e, lambda s: s.__setitem__("panels", one()))
    check(rc == 0 and "is not the lead" not in err, f"a paragraph written first is warned about: {rc} {err[:200]!r}")
    # the page shows the elements in the order written and gives a later paragraph no lead
    url = render_mut(e, lambda s: s.__setitem__("panels", [{"title": "Architecture explained", "elements": late}]), "late-para").as_uri()
    pg = e.open(1440, 900, url=url)
    seen = ev(pg, "[...document.querySelector('.pn-body').children].map(b=>b.querySelector('.pn-callout')?'callout':b.querySelector('.pn-para')?'paragraph':'?')")
    check(seen == ["callout", "paragraph"], f"the elements are not shown in the order written: {seen}")
    check(ev(pg, "document.querySelectorAll('.pn-lead').length") == 0, "a paragraph written second became the lead")
    pg.context.close()
    # the header's optional fields: facts is an object with a non-empty region and a positive whole azs and no other key; intro and subintro are strings
    for bad, word in (({"region": ""}, "region"), ({"region": 5}, "region"), ({"azs": 0}, "azs"), ({"azs": 2.5}, "azs"), ({"azs": True}, "azs"), ({"azs": "2"}, "azs"),
                      ({"services": 0}, "services"), ({"services": 2.5}, "services"), ({"services": True}, "services"), ({"services": "9"}, "services"),
                      ({"region": "ap-southeast-1", "zone": 1}, "unknown key"), ("ap-southeast-1", "object"), ([], "object")):
        rc, err = run_check(e, lambda s, b=bad: s.__setitem__("facts", b))
        check(rc == 1 and word in err, f"--check did not reject facts {bad!r}: {rc} {err[:200]!r}")
    for good in ({"region": "ap-southeast-1", "azs": 2}, {"azs": 3}, {"region": "eu-west-1"}, {}):
        rc, err = run_check(e, lambda s, g=good: s.__setitem__("facts", g))
        check(rc == 0, f"--check refused facts {good!r}: {rc} {err[:200]!r}")
    # facts.services overrides the derived count; --check warns when it differs, naming both numbers, and stays quiet when it matches
    sys.path.insert(0, str(RENDER.parent))
    import render as rr
    derived = rr.service_count(spec_json(e), rr.load_index())
    rc, err = run_check(e, lambda s: s.__setitem__("facts", {"services": derived + 3}))
    check(rc == 0 and "facts.services" in err and str(derived + 3) in err and str(derived) in err, f"a mismatching facts.services is not warned about with both numbers: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("facts", {"services": derived}))
    check(rc == 0 and "facts.services" not in err, f"a matching facts.services is warned about: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("subintro", 5))
    check(rc == 1 and "subintro" in err, f"--check did not reject a numeric subintro: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: (s.pop("intro", None), s.__setitem__("subintro", "Only a sub description.")))
    check(rc == 0 and "subintro without intro" in err, f"a subintro without intro is not warned about: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.__setitem__("hint", "Tap any box."))
    check(rc == 0 and "'hint'" in err and "no longer read" in err, f"a spec with hint does not give the warning with exit 0: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: s.pop("hint", None))
    check(rc == 0 and "'hint'" not in err, f"a spec without hint is warned about hint: {rc} {err[:200]!r}")
    rc, err = run_check(e, lambda s: None)
    check(rc == 0, f"the unchanged spec fails --check: {rc} {err[:200]!r}")


def layout_panels():
    """Two tabs panels with the same content, one per layout: a lead, a short list beside a long steps block, then two more lists."""
    def panel(title, layout):
        return {"title": title, "presentation": "tabs", "layout": layout, "elements": [
            {"type": "paragraph", "text": "This is the lead paragraph of the panel. It carries the main idea in a few sentences, so a reader who stops here has the point, and it must read as the biggest thing in the panel before any other block."},
            {"type": "list", "title": "A short block", "title_icon": "lucide:route", "items": [{"lead": "One row.", "text": "A single short row of text.", "icon": "lucide:database"}]},
            {"type": "steps", "title": "A longer block", "title_icon": "amazon-simple-queue-service", "items": [{"text": f"Step {k} of the longer block says one thing in a sentence of about this length." } for k in range(1, 7)]},
            {"type": "list", "title": "A third block", "title_icon": "lucide:shapes", "items": [{"lead": "Another row.", "text": "Some text for it."}, {"lead": "A second row.", "text": "More text for it."}]},
            {"type": "list", "title": "A fourth block", "title_icon": "lucide:layout-grid", "items": [{"lead": "Last row.", "text": "The final text."}]},
        ]}
    return [panel("Grid test", "grid"), panel("Rail test", "rail")]


# geometry of one panel body: the body, the lead and its font size, and per block the box, the title box and the card box
LAYOUT_GEOM = """pid=>{const p=document.getElementById(pid),b=p.querySelector('.pn-body'),
  R=x=>{const r=x.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}},
  lead=b.querySelector('.pn-lead'),li=b.querySelector('.pn-list li');
  return {layout:b.dataset.layout,body:R(b),lead:R(lead),leadSize:parseFloat(getComputedStyle(lead).fontSize),bodySize:parseFloat(getComputedStyle(li).fontSize),
    blks:[...b.querySelectorAll(':scope>.pn-blk')].map(k=>{const t=k.querySelector('.pn-bt'),c=k.querySelector('.pn-el');return {blk:R(k),title:t?R(t):null,card:c?R(c):null}})}}"""

# the height of a card against the height its content needs: the bottom of its last row plus its own padding and border
CARD_FIT = """pid=>{const c=document.getElementById(pid).querySelector('.pn-body>.pn-blk:nth-child(2) .pn-el'),cs=getComputedStyle(c),r=c.getBoundingClientRect(),
  last=c.lastElementChild.getBoundingClientRect();return [r.height,last.bottom-r.top+parseFloat(cs.paddingBottom)+parseFloat(cs.borderBottomWidth)]}"""

# the title of every titled element: size, weight, colour, and the tile in front of it
TITLE_STYLE = """pid=>[...document.getElementById(pid).querySelectorAll('.pn-bt')].map(t=>{const s=getComputedStyle(t),k=t.querySelector('.pn-ti'),u=k&&k.querySelector('use');
  return {size:parseFloat(s.fontSize),weight:+s.fontWeight,color:s.color,tile:k?k.getBoundingClientRect().width:0,icon:!!u,upper:s.textTransform}})"""


def close(a, b, tol=1.5):
    return abs(a - b) <= tol


def sc_layouts(e):
    h = render_mut(e, lambda s: s.__setitem__("panels", layout_panels()), "layouts")
    pg = e.open(url=h.as_uri())
    ink = ev(pg, "getComputedStyle(document.body).color")
    # grid: the lead spans the width and is the biggest text; the first two blocks sit side by side and fill both columns; a short card keeps its content height
    g = ev(pg, LAYOUT_GEOM, "tp-grid-test")
    check(g["layout"] == "grid", f"the first panel is not a grid panel: {g['layout']}")
    check(close(g["lead"]["w"], g["body"]["w"]) and close(g["lead"]["l"], g["body"]["l"]), f"the lead does not span the full width: {g['lead']} in {g['body']}")
    check(g["leadSize"] >= g["bodySize"] + 3, f"the lead is not clearly larger than the body text: {g['leadSize']} against {g['bodySize']}")
    b1, b2, b3, b4 = (k["blk"] for k in g["blks"][1:5])
    col = (g["body"]["w"] - 20) / 2
    check(close(b1["l"], g["body"]["l"]) and close(b2["r"], g["body"]["r"]) and close(b1["w"], col) and close(b2["w"], col) and close(b1["t"], b2["t"]) and b1["r"] < b2["l"], f"the first two blocks do not fill both columns side by side: {b1} {b2}")
    check(close(b3["l"], g["body"]["l"]) and b3["t"] >= max(b1["b"], b2["b"]), f"the third block does not start the next row at the left: {b3}")
    check(close(b4["r"], g["body"]["r"]) and close(b3["t"], b4["t"]), f"the third and fourth blocks do not sit side by side: {b3} {b4}")
    card, need = ev(pg, CARD_FIT, "tp-grid-test")
    check(abs(card - need) <= 2, f"the short card is stretched: height {card:.1f}, content {need:.1f}")
    check(g["blks"][2]["card"]["h"] > g["blks"][1]["card"]["h"] + 40, "the pair is not uneven, so the stretch check proves nothing")
    # element titles are clear headings with an icon tile
    title_px = 0
    for tab, pid in (("Grid test", "tp-grid-test"), ("Rail test", "tp-rail-test")):
        pg.get_by_role("tab", name=tab).click()
        for t in ev(pg, TITLE_STYLE, pid):
            check(t["size"] >= g["bodySize"] + 2 and t["weight"] >= 700 and t["color"] == ink and t["upper"] == "none", f"{tab}: a title is not a clear heading: {t} (body {g['bodySize']}px, ink {ink})")
            check(t["tile"] >= 28 and t["icon"], f"{tab}: a title has no icon tile: {t}")
            title_px = t["size"]
    r_pre = ev(pg, LAYOUT_GEOM, "tp-rail-test")
    print(f"    sizes at 1440: title {title_px:g}px, grid lead {g['leadSize']:g}px, rail lead {r_pre['leadSize']:g}px, body {g['bodySize']:g}px")
    # rail: the title sits left of its content, the lead opens the panel across both
    r = ev(pg, LAYOUT_GEOM, "tp-rail-test")
    check(r["layout"] == "rail" and r["leadSize"] >= r["bodySize"] + 3, f"the second panel is not a rail panel or its lead is small: {r['layout']} {r['leadSize']}")
    for k in r["blks"][1:]:
        check(k["title"]["r"] <= k["card"]["l"] + 0.5 and abs(k["title"]["t"] - k["card"]["t"]) <= 8, f"a rail title does not sit left of its content: {k['title']} {k['card']}")
        check(close(k["card"]["r"], r["body"]["r"]) and k["card"]["l"] - r["body"]["l"] >= 200, f"rail content does not fill the right column: {k['card']} in {r['body']}")
    # on a phone both layouts stack: one column, the title above its content
    pp = e.open(390, 800, url=h.as_uri())
    for tab, pid in (("Grid test", "tp-grid-test"), ("Rail test", "tp-rail-test")):
        pp.get_by_role("tab", name=tab).click()
        s = ev(pp, LAYOUT_GEOM, pid)
        check(s["leadSize"] >= s["bodySize"] + 2, f"{tab}: the phone lead is not larger than the body: {s['leadSize']} {s['bodySize']}")
        check(close(s["lead"]["w"], s["body"]["w"]), f"{tab}: the phone lead does not span the width")
        for k in s["blks"][1:]:
            check(k["title"]["b"] <= k["card"]["t"] + 0.5 and close(k["title"]["l"], k["card"]["l"], 2), f"{tab}: a title does not stack above its content on a phone: {k['title']} {k['card']}")
            check(close(k["blk"]["l"], s["body"]["l"]) and close(k["blk"]["r"], s["body"]["r"]), f"{tab}: a block is not full width on a phone: {k['blk']}")
        ts = ev(pp, TITLE_STYLE, pid)
        check(all(t["size"] >= s["bodySize"] + 2 and t["weight"] >= 700 for t in ts), f"{tab}: a phone title is not a clear heading: {ts[0]}")
        print(f"    {tab} at 390: title {ts[0]['size']:g}px, lead {s['leadSize']:g}px, body {s['bodySize']:g}px")
        no_hscroll(pp, f"390x800 {tab}")


def sc_fallback(e):
    """A Lucide icon missing from the cache: the render still ends with exit 0, warns once per name, and the element shows without a tile."""
    d = SUITE / e.spec["name"]
    spec = spec_json(e)
    spec["panels"] = [{"title": "Fallback test", "elements": [
        {"type": "paragraph", "text": "The lead."},
        {"type": "list", "title": "Missing icons", "title_icon": "lucide:not-in-the-cache", "items": [
            {"lead": "No icon.", "text": "The icon of this row is missing.", "icon": "lucide:not-in-the-cache"},
            {"lead": "Icon.", "text": "The icon of this row is cached.", "icon": "lucide:route"}]}]}]
    j, h = d / "fallback.json", d / "fallback.html"
    j.write_text(json.dumps(spec), encoding="utf-8")
    # offline by the switch, and as a failed fetch: the proxy refuses every connection at once, into an empty cache
    online = {k: v for k, v in os.environ.items() if k != "AWSKETCH_OFFLINE"}
    # the offline case runs last: its page keeps the cached icon, and the checks below read it
    cases = [("failed fetch", dict(online, HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9", AWSKETCH_ICON_CACHE=str(d / "empty-cache")), d / "empty-cache"),
             ("AWSKETCH_OFFLINE", dict(os.environ), None)]
    for tag, cenv, cache in cases:
        if cache:
            shutil.rmtree(cache, ignore_errors=True)
        r = subprocess.run(["uv", "run", str(RENDER), str(j), "-o", str(h)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=cenv)
        check(r.returncode == 0, f"{tag}: the render of a missing Lucide icon did not exit 0: {r.returncode} {r.stderr[:300]!r}")
        check(r.stderr.count("'not-in-the-cache'") == 1 and "warning: Lucide icon" in r.stderr, f"{tag}: want one warning naming the icon: {r.stderr!r}")
        if cache:
            check(not list(cache.glob("*.svg")), f"{tag}: something was cached though nothing was fetched")
    pg = e.open(url=h.as_uri())
    check(ev(pg, "document.querySelector('.pn-bt').children.length") == 1 and ev(pg, "document.querySelectorAll('.pn-ti').length") == 0, "the title kept an empty tile or a gap where its icon is missing")
    check(txt(pg, ".pn-bt") == "Missing icons", f"the title text changed: {txt(pg, '.pn-bt')!r}")
    check(ev(pg, "document.querySelectorAll('.pn-list li')[0].querySelector('.pn-ic,.pn-lt')")is None, "a row without its icon keeps an icon slot")
    check(count(pg, ".pn-list li .pn-lt") == 1, "the row with a cached icon lost it")
    check(not ev(pg, "[...document.querySelectorAll('.pn-ti,.pn-lt,.pn-ic')].some(t=>!t.querySelector('use')&&t.tagName!=='svg')"), "an empty icon tile is left in the page")
    check(ev(pg, "document.querySelector('.pn-list li div').getBoundingClientRect().left-document.querySelector('.pn-list').getBoundingClientRect().left") < ev(pg, "document.querySelectorAll('.pn-list li div')[1].getBoundingClientRect().left-document.querySelector('.pn-list').getBoundingClientRect().left"), "the row without an icon does not start further left than the row with one")
    no_hscroll(pg, "1440x900 fallback")


def sc_lucide(e):
    """The fetched file is untrusted: only drawing elements and geometry attributes reach the page."""
    rr = renderer()
    raw = (FIXTURES / "lucide" / "unsafe.svg").read_text(encoding="utf-8")
    inner = rr.sanitise_lucide(raw)
    check(inner is not None, "the unsafe fixture was refused whole; its drawing elements should survive")
    low = inner.lower()
    for bad in ("script", "href", "onload", "onclick", "style", "foreignobject", "javascript", "alert", "<a "):
        check(bad not in low, f"the sanitiser kept {bad!r}: {inner}")
    check(rr.sanitise_lucide("<svg") is None and rr.sanitise_lucide("") is None and rr.sanitise_lucide("<html></html>") is None, "an unparsable or non-SVG file is not refused")
    check(rr.sanitise_lucide('<!DOCTYPE svg [<!ENTITY a "b">]><svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"/></svg>') is None, "a file with a DOCTYPE is not refused")
    check(rr.sanitise_lucide('<svg xmlns="http://www.w3.org/2000/svg"><g><path d="M0 0"/></g></svg>') is None, "a nested drawing element survived")
    spec = spec_json(e)
    spec["panels"] = [{"title": "Unsafe icon", "elements": [{"type": "list", "title": "Unsafe", "title_icon": "lucide:unsafe", "items": [{"text": "A row.", "icon": "lucide:unsafe"}]}]}]
    d = SUITE / e.spec["name"]
    j, h = d / "unsafe.json", d / "unsafe.html"
    j.write_text(json.dumps(spec), encoding="utf-8")
    r = subprocess.run(["uv", "run", str(RENDER), str(j), "-o", str(h)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    check(r.returncode == 0, f"the render with the unsafe icon failed: {r.stderr[:300]!r}")
    pg = e.open(url=h.as_uri())
    st = ev(pg, """(()=>{const s=document.getElementById('l-unsafe');if(!s)return null;const all=[...s.querySelectorAll('*')];
      return {tags:[...new Set(all.map(x=>x.tagName.toLowerCase()))],attrs:[...new Set(all.flatMap(x=>[...x.attributes].map(a=>a.name)))],html:s.innerHTML}})()""")
    check(st is not None, "the symbol of the unsafe icon is missing")
    check(set(st["tags"]) <= {"path", "circle", "rect", "line", "polyline", "polygon", "ellipse"} and st["tags"], f"a disallowed element is in the symbol: {st['tags']}")
    check(all(a in rr.LUCIDE_ATTRS for a in st["attrs"]) and not any(a.startswith("on") or "href" in a for a in st["attrs"]), f"a disallowed attribute is in the symbol: {st['attrs']}")
    page = h.read_text(encoding="utf-8")
    sym = page[page.index('<symbol id="l-unsafe"'):page.index("</symbol>", page.index('<symbol id="l-unsafe"'))]
    check("script" not in sym.lower() and "onload" not in sym.lower() and "href" not in sym.lower(), f"the unsafe markup reached the page: {sym}")


def sc_phonepanels(e):
    spec = spec_json(e)
    if not spec.get("panels"):
        return "SKIP"
    pg = e.open(390, 800)
    no_hscroll(pg, "390x800 panels load")
    if count(pg, ".pn-tab"):
        tb = rect(pg, ".pn-tabs")
        pg.locator(".pn-tabs").scroll_into_view_if_needed()
        tb = rect(pg, ".pn-tabs")
        check(tb["l"] >= 0 and tb["r"] <= 390.5, f"tab bar outside the viewport: {tb}")
        hs = ev(pg, "[...document.querySelectorAll('.pn-tab')].map(t=>t.getBoundingClientRect().height)")
        check(all(h >= 43.5 for h in hs), f"a tab is under 44 high on a phone: {hs}")
        last = count(pg, ".pn-tab") - 1
        pg.locator(".pn-tab").nth(last).click()
        check(pane_state(pg)[last][1] == "true", "the last tab does not select on a phone")
        check(ev(pg, "scrollX") == 0, "the page scrolled sideways when the last tab was chosen")
        blk = ev(pg, "[...document.querySelectorAll('.pn-pane:not([hidden]) .pn-blk')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=390.5})")
        check(blk, "a block of the open tab leaves the viewport")
        check(ev(pg, "(()=>{const t=document.querySelector('.pn-tab[aria-selected=true]'),r=t.getBoundingClientRect(),b=t.parentElement.getBoundingClientRect();return r.left>=b.left-1&&r.right<=b.right+1})()"), "the selected tab is not inside the tab bar after the choice")
        no_hscroll(pg, "390x800 after tabs")
    if count(pg, ".pn-toc a"):
        pg.locator(".pn-toc").scroll_into_view_if_needed()
        ts = rect(pg, ".pn-toc")
        check(ts["l"] >= 0 and ts["r"] <= 390.5, f"contents row outside the viewport: {ts}")
        hs = ev(pg, "[...document.querySelectorAll('.pn-toc a')].map(t=>t.getBoundingClientRect().height)")
        check(all(h >= 43.5 for h in hs), f"a contents link is under 44 high on a phone: {hs}")
        last = count(pg, ".pn-toc a") - 1
        pg.locator(".pn-toc a").nth(last).click()
        top = ev(pg, "k=>document.querySelectorAll('.pn-sec')[k].getBoundingClientRect().top", last)
        check(-2 <= top <= 220 or (at_end(pg) and top < 700), f"the contents link did not bring its section up on a phone: {top}")
        check(ev(pg, "document.querySelectorAll('.pn-sec')[%d].getBoundingClientRect().right<=390.5" % last), "a story section leaves the viewport")
        no_hscroll(pg, "390x800 after story")


def beside_steps(e):
    """Steps named by the items of the spec's beside panels, in document order; (panels, steps)."""
    panels = [p for p in spec_json(e).get("panels", []) if p.get("presentation") == "beside"]
    return panels, [it["step"] for p in panels for el in p["elements"] for it in el.get("items", []) if isinstance(it, dict) and it.get("step")]


def bs_state(pg):
    """Which items and chips are marked, whether the walk is on, which arrow is current and which flow is pressed."""
    return ev(pg, """(()=>{const n=document.querySelector('path.flow.now');return {act:[...document.querySelectorAll('.has-step.act')].map(x=>x.dataset.step),
      chips:[...document.querySelectorAll('.bs-chip.act')].map(x=>x.dataset.step),pressed:[...document.querySelectorAll('.has-step.act,.bs-chip.act')].every(x=>x.getAttribute('aria-pressed')==='true'),
      walk:document.querySelector('.sheet').classList.contains('walk'),now:n?n.dataset.step:null,flow:document.body.dataset.flow||'',scrub:+document.querySelector('#scrub').value}})()""")


def arrow_order(pg):
    """Arrow labels in the order the walk takes them with All pressed."""
    return ev(pg, "[...document.querySelectorAll('path.flow')].filter(p=>p.dataset.step).map(p=>p.dataset.step)")


def drag_divider(pg, x_to):
    d = rect(pg, ".bs-div")
    x, y = d["l"] + d["w"] / 2, d["t"] + d["h"] / 2
    pg.mouse.move(x, y)
    pg.mouse.down()
    pg.mouse.move(x_to, y, steps=8)
    pg.mouse.up()
    return rect(pg, ".bs")["w"]


def sc_beside(e):
    panels, steps = beside_steps(e)
    pg = e.open()
    if not panels:
        # a page without a beside panel keeps its layout: no list, no divider, no launcher, and the stage adds no box
        check(count(pg, ".bs") == 0 and count(pg, ".bs-div") == 0 and count(pg, "#bs-open") == 0 and count(pg, ".has-bs") == 0, "a page without a beside panel has beside markup")
        check(ev(pg, "getComputedStyle(document.querySelector('.stage')).display") == "contents", "the stage adds a box on a page without a beside panel")
        return
    check(count(pg, ".stage.has-bs") == 1 and count(pg, ".bs") == 1 and count(pg, ".bs-div") == 1, "the stage, list or divider is missing")
    check([t for t in ev(pg, "[...document.querySelectorAll('.bs-pt')].map(x=>x.textContent)")] == [p["title"] for p in panels], "the panel titles of the list differ from the spec")
    check(ev(pg, "[...document.querySelectorAll('.bs .has-step')].map(x=>x.dataset.step)") == steps, "the stepped items differ from the spec")
    check(ev(pg, "[...document.querySelectorAll('.bs .has-step .bs-st')].map(x=>x.textContent)") == steps, "an item does not show its step label")
    # sub-titles and pills are never upper-cased by a style, and no box or button has a coloured edge on one side only
    for sel in (".bs-pt", ".bs-st", ".bs .pn-bt", ".bs-chip"):
        if count(pg, sel):
            check(ev(pg, "s=>getComputedStyle(document.querySelector(s)).textTransform", sel) == "none", f"{sel} is transformed to another case")
    for sel in (".bs-pn", ".bs .has-step", ".bs-div"):
        w = ev(pg, "s=>{const c=getComputedStyle(document.querySelector(s));return [c.borderLeftWidth,c.borderTopWidth,c.borderLeftColor,c.borderTopColor]}", sel)
        check(w[0] == w[1] and (w[0] == "0px" or w[2] == w[3]), f"{sel} has a one-sided edge: {w}")
    # the split is 1:3 at 1440, the list sits clear of the divider, the chip bar and the player
    bs, dv, sh = rect(pg, ".bs"), rect(pg, ".bs-div"), rect(pg, ".sheet")
    check(abs(sh["w"] / bs["w"] - 3) < 0.05, f"list to sheet is not 1:3: {bs['w']:.1f} : {sh['w']:.1f}")
    check(bs["r"] <= dv["l"] + 0.5 and dv["r"] <= sh["l"] + 0.5, f"list, divider and sheet overlap: {bs} {dv} {sh}")
    cb, bar = rect(pg, "#chipbar"), rect(pg, "#bar")
    check(bs["t"] >= cb["b"] - 0.5 and bs["b"] <= bar["t"] + 0.5, f"the list runs under the chip bar or the player: {bs} {cb} {bar}")
    # scrolled down a tall drawing, the list sticks under the chip bar and above the player
    ev(pg, "window.scrollTo(0,150)")
    pg.wait_for_timeout(300)
    bs, cb, bar = rect(pg, ".bs"), rect(pg, "#chipbar"), rect(pg, "#bar")
    check(bs["t"] >= cb["b"] - 0.5 and bs["b"] <= bar["t"] + 0.5 and bs["h"] >= 320 - 0.5, f"scrolled, the list runs under the chip bar or the player: {bs} {cb} {bar}")
    ev(pg, "window.scrollTo(0,0)")
    pg.wait_for_timeout(300)
    check(not ev(pg, "getComputedStyle(document.querySelector('#bs-open')).display!=='none'||getComputedStyle(document.querySelector('.bs-top')).display!=='none'"), "the phone launcher or sheet header shows on a wide screen")
    check(ev(pg, "s=>getComputedStyle(document.querySelector(s)).display", ".bs-chips") == "none" if count(pg, ".bs-chips") else True, "the chip row shows on a wide screen")
    no_hscroll(pg, "1440x900 beside")
    # an item that names a step shows that arrow the way the player's walk does
    order = arrow_order(pg)
    s2 = steps[1] if len(steps) > 1 else steps[0]
    pg.locator(f'.bs .has-step[data-step="{s2}"]').click()
    st = bs_state(pg)
    check(st["walk"] and st["now"] == s2 and st["act"] == [s2] and st["chips"] == [s2] and st["pressed"], f"item {s2} did not show its arrow: {st}")
    check(st["scrub"] == order.index(s2) + 1, f"the scrubber is not on {s2}: {st['scrub']}")
    check(txt(pg, "#hop").startswith(f"Arrow {s2} of"), f"the player did not announce {s2}: {txt(pg, '#hop')!r}")
    check(ev(pg, "!document.querySelector('#pv').disabled"), "Back is disabled in a walk the list started")
    # the player moves on from there, and the mark follows
    pg.keyboard.press("ArrowRight")
    nxt = order[order.index(s2) + 1]
    st = bs_state(pg)
    check(st["now"] == nxt and st["act"] == ([nxt] if nxt in steps else []), f"ArrowRight from the item did not move the walk and the mark: {st}")
    pg.locator("#pv").click()
    check(bs_state(pg)["act"] == [s2], "Back did not return the mark to the item")
    # prose and headings do nothing to the diagram
    before = bs_state(pg)
    for sel in (".bs .pn-para", ".bs-pt"):
        if count(pg, sel):
            pg.locator(sel).first.click()
    check(bs_state(pg) == before, f"a click on text moved the diagram: {before} -> {bs_state(pg)}")
    # the keyboard presses an item (Enter and Space)
    s3 = steps[2] if len(steps) > 2 else steps[0]
    pg.locator(f'.bs .has-step[data-step="{s3}"]').focus()
    pg.keyboard.press("Enter")
    check(bs_state(pg)["now"] == s3, "Enter on an item did not show its arrow")
    pg.locator(f'.bs .has-step[data-step="{s2}"]').focus()
    pg.keyboard.press("Space")
    check(bs_state(pg)["now"] == s2, "Space on an item did not show its arrow")
    # Escape ends the walk and clears the mark
    pg.keyboard.press("Escape")
    check(bs_state(pg)["act"] == [] and not bs_state(pg)["walk"], f"Escape left a mark or the walk: {bs_state(pg)}")
    # walking the player marks the item of each arrow that has one
    for s in steps:
        ev(pg, "v=>{const r=document.querySelector('#scrub');r.value=v;r.oninput()}", order.index(s) + 1)
        st = bs_state(pg)
        check(st["now"] == s and st["act"] == [s] and st["chips"] == [s], f"the player at {s} did not mark its item: {st}")
    other = next((a for a in order if a not in steps), None)
    if other:
        ev(pg, "v=>{const r=document.querySelector('#scrub');r.value=v;r.oninput()}", order.index(other) + 1)
        check(bs_state(pg)["act"] == [] and bs_state(pg)["walk"], f"an arrow with no item left a mark: {bs_state(pg)}")
    # an arrow of another flow than the pressed one: its flow is pressed first
    flow_of = ev(pg, "s=>[...document.querySelector('path.flow[data-step=\"'+s+'\"]').classList].find(c=>c.startsWith('f-')).slice(2)", s2)
    others = [f for f in flow_ids(pg) if f != flow_of]
    if others:
        press_chip(pg, others[-1])
        pg.locator(f'.bs .has-step[data-step="{s2}"]').click()
        st = bs_state(pg)
        check(pressed(pg) == [flow_of] and st["now"] == s2 and st["act"] == [s2], f"an item of another flow did not press its flow: {pressed(pg)} {st}")
    pg.keyboard.press("Escape")
    press_chip(pg, "")
    # the divider: drag, keyboard, limits, memory
    stage = rect(pg, ".stage")["w"]
    w0 = rect(pg, ".bs")["w"]
    w1 = drag_divider(pg, rect(pg, ".bs-div")["l"] + 6 + 120)
    check(abs(w1 - (w0 + 120)) < 10, f"a drag of 120 moved the list from {w0:.0f} to {w1:.0f}")
    check(rect(pg, ".bs-div")["l"] >= w1 - 1 and abs(rect(pg, ".sheet")["l"] - rect(pg, ".bs-div")["r"]) < 1, "the sheet did not follow the divider")
    check(abs(int(attr(pg, "#bs-div", "aria-valuenow")) - w1) <= 1, "aria-valuenow does not follow the drag")
    check(drag_divider(pg, 1430) <= stage / 2 + 1.5, "the list grew past half of the stage")
    check(drag_divider(pg, 0) >= 219, "the list shrank under 220px")
    pg.reload()
    pg.wait_for_load_state("load")
    wmin = rect(pg, ".bs")["w"]
    check(abs(wmin - 220) <= 1.5, f"the width was not remembered across a reload: {wmin}")
    drag_divider(pg, 600)
    pg.locator("#bs-div").focus()
    w = rect(pg, ".bs")["w"]
    pg.keyboard.press("ArrowRight")
    check(abs(rect(pg, ".bs")["w"] - (w + 24)) <= 1.5, "ArrowRight did not widen the list by 24")
    pg.keyboard.press("ArrowLeft")
    check(abs(rect(pg, ".bs")["w"] - w) <= 1.5, "ArrowLeft did not narrow it again")
    check(not bs_state(pg)["walk"] and bs_state(pg)["scrub"] == 0, "an arrow key on the divider also walked the diagram")
    pg.keyboard.press("Home")
    check(abs(rect(pg, ".bs")["w"] - 220) <= 1.5, "Home did not give the minimum")
    pg.keyboard.press("End")
    check(abs(rect(pg, ".bs")["w"] - stage / 2) <= 2, "End did not give the maximum")
    check(attr(pg, "#bs-div", "role") == "separator" and attr(pg, "#bs-div", "aria-orientation") == "vertical", "the divider is not a vertical separator")
    pg.locator("#bs-div").dblclick()
    bs, sh = rect(pg, ".bs"), rect(pg, ".sheet")
    check(abs(sh["w"] / bs["w"] - 3) < 0.05, "a double click did not restore 1:3")
    # scrolling the list moves the diagram: the item that passes the line near the top of the list is shown
    pg.add_style_tag(content=".bs .has-step{padding-top:60px!important;padding-bottom:60px!important}")
    check(ev(pg, "(()=>{const i=document.querySelector('#bs-in');return i.scrollHeight>i.clientHeight+50})()"), "the list does not scroll")
    pg.wait_for_timeout(600)
    # a viewer's scroll starts with a hand on the list; the wheel event stands for it, then the scroll position is set exactly
    HAND = "document.querySelector('#bs-in').dispatchEvent(new WheelEvent('wheel',{bubbles:true}))"
    ev(pg, f"(()=>{{{HAND};const i=document.querySelector('#bs-in');i.scrollTop=i.scrollHeight}})()")
    last = steps[-1]
    until(lambda: bs_state(pg), lambda s: s["now"] == last and s["act"] == [last], f"the end of the list to show {last}")
    pg.wait_for_timeout(600)
    mid = steps[len(steps) // 2 - 1] if len(steps) > 3 else steps[0]
    ev(pg, "s=>{" + HAND + ";const i=document.querySelector('#bs-in'),it=document.querySelector('.has-step[data-step=\"'+s+'\"]');i.scrollTop+=it.getBoundingClientRect().top-i.getBoundingClientRect().top-10}", mid)
    until(lambda: bs_state(pg), lambda s: s["now"] == mid and s["act"] == [mid], f"a scroll to {mid} to show it")
    # a scroll of the list with no hand on it (the list resized under its position, a smooth scroll of ours that runs long) never moves the walk: following it pressed another flow's chip by itself
    pg.wait_for_timeout(1200)
    ev(pg, "document.querySelector('#bs-in').scrollTop=0")
    pg.wait_for_timeout(600)
    s = bs_state(pg)
    check(s["now"] == mid and s["act"] == [mid], f"a scroll with no hand on the list moved the walk: {s}")
    # walking the player brings the marked item into view in the list
    ev(pg, "v=>{const r=document.querySelector('#scrub');r.value=v;r.oninput()}", order.index(last) + 1)
    until(lambda: ev(pg, "(()=>{const r=document.querySelector('.has-step.act').getBoundingClientRect(),c=document.querySelector('#bs-in').getBoundingClientRect();return r.top>=c.top-1&&r.bottom<=c.bottom+1})()"), lambda v: v, "the marked item to scroll into view")
    # Night keeps the cards dark
    pg.keyboard.press("Escape")
    pg.locator("#neon").click()
    nums = [int(x) for x in re.findall(r"\d+", ev(pg, "getComputedStyle(document.querySelector('.bs-pn')).backgroundColor"))[:3]]
    check(sum(nums) < 300, f"the list card stays light in Night: {nums}")
    pg.locator("#neon").click()
    # Fit hides the list and the divider; leaving Fit brings them back
    pg.locator("#fitbtn").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "none" and ev(pg, "getComputedStyle(document.querySelector('.bs-div')).display") == "none", "the list shows in Fit")
    sh = rect(pg, ".sheet")
    check(sh["l"] <= 6 and sh["r"] >= 1434, f"the sheet in Fit does not span the window: {sh}")
    chips = ev(pg, "[...document.querySelectorAll('.chips .chip')].every(c=>{const r=c.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return t&&c.contains(t)})")
    check(chips, "a Fit chip is covered")
    pg.locator("#fitbtn").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "block", "the list did not come back after Fit")
    no_hscroll(pg, "1440x900 beside end")


def sc_phonebeside(e):
    panels, steps = beside_steps(e)
    if not panels:
        return "SKIP"
    pg = e.open(390, 800)
    no_hscroll(pg, "390x800 beside load")
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "none", "the sheet is open on load")
    check(ev(pg, "getComputedStyle(document.querySelector('.bs-div')).display") == "none", "the divider shows on a phone")
    bar = rect(pg, "#bar")
    ob = rect(pg, "#bs-open")
    check(ob["b"] <= bar["t"] and ob["l"] >= 0 and ob["h"] >= 40 - 0.5, f"the launcher is not above the player or too small: {ob} {bar}")
    pg.locator("#bs-open").click()
    check(ev(pg, "document.body.classList.contains('bs-open')") and attr(pg, "#bs-open", "aria-expanded") == "true", "the launcher did not open the sheet")
    bs = rect(pg, ".bs")
    check(bs["l"] >= 0 and bs["r"] <= 390.5 and bs["b"] <= bar["t"] + 0.5 and bs["t"] >= rect(pg, "#chipbar")["b"], f"the sheet leaves the viewport or covers the player or chip bar: {bs} {bar}")
    check(bs["h"] <= 0.5 * 800, f"the sheet takes more than half of the screen: {bs['h']}")
    check(active(pg) == "bs-x", f"focus did not move into the sheet: {active(pg)}")
    # the chips: one per stepped item, touch sized, in the order of the items
    check(ev(pg, "[...document.querySelectorAll('.bs-chip')].map(x=>x.dataset.step)") == steps, "the chips differ from the items")
    check(all(h >= 39.5 for h in ev(pg, "[...document.querySelectorAll('.bs-chip')].map(x=>x.getBoundingClientRect().height)")), "a chip is under 40 high")
    s2 = steps[1] if len(steps) > 1 else steps[0]
    pg.locator(f'.bs-chip[data-step="{s2}"]').click()
    st = bs_state(pg)
    check(st["now"] == s2 and st["act"] == [s2] and st["chips"] == [s2], f"chip {s2} did not move the walk: {st}")
    mine = [p for p in panels if any(it.get("step") == s2 for el in p["elements"] for it in el.get("items", []) if isinstance(it, dict))][0]
    check(txt(pg, "#bs-ttl") == mine["title"], f"the sheet header names {txt(pg, '#bs-ttl')!r}")
    pos = steps.index(s2) + 1
    check(txt(pg, "#bs-cnt") == f"{pos} of {len(steps)}", f"the sheet count reads {txt(pg, '#bs-cnt')!r}")
    # the item of the chip is in view in the list
    ok = until(lambda: ev(pg, "(()=>{const r=document.querySelector('.has-step.act').getBoundingClientRect(),c=document.querySelector('#bs-in').getBoundingClientRect();return r.top>=c.top-1&&r.bottom<=c.bottom+1})()"), lambda v: v, "the item of the chip to be in view")
    # the arrow stays visible between the chip bar and the sheet
    until(lambda: ev(pg, "(()=>{const r=document.querySelector('path.flow.now').getBoundingClientRect(),t=document.querySelector('#chipbar').getBoundingClientRect().bottom,b=document.querySelector('.bs').getBoundingClientRect().top;return r.bottom>t&&r.top<b})()"), lambda v: v, "the arrow to stay above the sheet")
    # the player stays usable: its controls are the topmost element at their centres, and Next moves the walk and the chip
    for sel in ("#pv", "#nx", "#scrub"):
        r = rect(pg, sel)
        check(ev(pg, "([s,x,y])=>{const t=document.elementFromPoint(x,y);return !!t&&!!t.closest('#bar')&&(t===document.querySelector(s)||document.querySelector(s).contains(t))}", [sel, r["l"] + r["w"] / 2, r["t"] + r["h"] / 2]), f"{sel} is covered by the sheet")
    order = arrow_order(pg)
    pg.locator("#nx").click()
    nxt = order[order.index(s2) + 1]
    st = bs_state(pg)
    check(st["now"] == nxt and st["chips"] == ([nxt] if nxt in steps else []), f"Next did not move the mark: {st}")
    # an item of the list works as well as a chip
    s1 = steps[0]
    pg.locator(f'.bs .has-step[data-step="{s1}"]').click()
    check(bs_state(pg)["now"] == s1, "an item tap did not show its arrow")
    no_hscroll(pg, "390x800 sheet open")
    # close by button (focus goes back to the launcher) and by Escape; Escape leaves the walk for its own press
    pg.locator("#bs-x").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "none" and active(pg) == "bs-open", f"the close button did not close the sheet: {active(pg)}")
    check(bs_state(pg)["walk"], "closing the sheet ended the walk")
    pg.locator("#bs-open").click()
    pg.keyboard.press("Escape")
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "none" and bs_state(pg)["walk"], "Escape did not close the sheet and keep the walk")
    pg.keyboard.press("Escape")
    check(not bs_state(pg)["walk"], "a second Escape did not end the walk")
    # Fit and the sheet do not meet: Fit closes it and hides the launcher
    pg.locator("#bs-open").click()
    pg.locator("#fitbtn").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.bs')).display") == "none" and ev(pg, "getComputedStyle(document.querySelector('#bs-open')).display") == "none", "the sheet or launcher shows in Fit")
    pg.locator("#fitbtn").click()
    check(not ev(pg, "document.body.classList.contains('bs-open')"), "the sheet came back open after Fit")
    no_hscroll(pg, "390x800 beside end")


def sc_records(e):
    # one record set per run is enough: it follows the first spec only
    if e.spec["name"] != "ecommerce":
        return "SKIP"
    d = SUITE / "records"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    spec = spec_json(e)
    (d / "rec.json").write_text(json.dumps(spec), encoding="utf-8")
    run = lambda *a: subprocess.run(["uv", "run", str(ROOT / "awsketch" / "scripts" / "records.py"), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    r = run("init", str(d / "rec.json"), "--prefix", "TST")
    check(r.returncode == 0, f"records init failed: {r.stderr[:200]}")
    src = d / "rec.sources.md"
    lines = src.read_text(encoding="utf-8").splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("| R1 |"))
    panels = spec["panels"]
    by_id = next(p for p in panels if p.get("id"))
    by_title = [p for p in panels if p["title"] != by_id["title"]][0]
    extra = [f"| R98 | panel:{by_id['id']} | - | - | - |", f"| R97 | panel:{by_title['title']} | - | - | - |", "| R96 | section:Architecture explained | - | - | - |", "| R95 | panel:no-such-panel | - | - | - |"]
    src.write_text("\n".join(lines[:i + 1] + extra + lines[i + 1:]) + "\n", encoding="utf-8")
    out = run("lint", str(d)).stdout
    # a panel routes by its id and by its title
    check("route R98: node" not in out, f"panel:<id> did not resolve:\n{out[:600]}")
    check("route R97: node" not in out, f"panel:<title> did not resolve:\n{out[:600]}")
    # an old section route is a finding that names the fix; an unknown panel is a plain finding
    old = [ln for ln in out.splitlines() if "route R96" in ln and "removed sections list" in ln]
    check(old and "panel:" in old[0], f"the section: route is not reported with its fix:\n{out[:800]}")
    check(any("route R95" in ln and "not a node, clickable pool or panel" in ln for ln in out.splitlines()), f"an unknown panel route is not reported:\n{out[:800]}")
    rd = (ROOT / "awsketch" / "references" / "records.md").read_text(encoding="utf-8")
    check("reads sections" not in rd and "still reads a `section:" not in rd and "panel:" in rd, "records.md still says records.py reads sections, or does not document panel: routes")


def foot_end(pg, label):
    """Scroll to the end of the page; the footer is whole on screen, clear of the player, and its link is the topmost element at its centre."""
    ev(pg, "window.scrollTo(0,document.documentElement.scrollHeight)")
    until(lambda: at_end(pg), lambda v: v, f"the page end at {label}")
    foot, link, bar = rect(pg, ".sf"), rect(pg, ".sf-gh"), rect(pg, "#bar")
    check(foot["t"] >= 0 and foot["b"] <= bar["t"] + 0.5, f"the footer is under the player or off screen at {label}: {foot} {bar}")
    check(link["b"] <= bar["t"] + 0.5, f"the link is under the player at {label}: {link} {bar}")
    check(ev(pg, "(()=>{const r=document.querySelector('.sf-gh').getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!t&&!!t.closest('.sf-gh')})()"), f"the link is covered at {label}")
    # the other floating controls (the panels launcher on a phone) stay clear of the footer too
    for sel in ("#bs-open", "#zoom"):
        if count(pg, sel) and ev(pg, "s=>getComputedStyle(document.querySelector(s)).display!=='none'&&!document.querySelector(s).hidden", sel):
            o = rect(pg, sel)
            check(o["r"] <= link["l"] + 0.5 or o["l"] >= link["r"] - 0.5 or o["b"] <= foot["t"] + 0.5 or o["t"] >= link["b"] - 0.5, f"{sel} covers the link at {label}: {o} {link}")
    return foot


def sc_footer(e):
    pg = e.open(1440, 900)
    check(count(pg, ".sf") == 1 and count(pg, ".sf-gh") == 1, "no footer or no link")
    check(ev(pg, "document.querySelector('.sf').parentElement===document.querySelector('main.wrap')&&document.querySelector('.sf')===document.querySelector('main.wrap').lastElementChild"), "the footer is not the last part of the page")
    # the wordmark is text: aw and sketch, no mark of any kind next to it
    check(txt(pg, ".sf-wm") == "awsketch" and txt(pg, ".sf-wm .aw") == "aw" and txt(pg, ".sf-wm .sk") == "sketch", f"the wordmark reads {txt(pg, '.sf-wm')!r}")
    check(count(pg, ".sf svg") == 1 and count(pg, ".sf-wm svg") == 0 and count(pg, ".sf img") == 0, "the footer holds more than the GitHub mark")
    check(attr(pg, ".sf-gh svg", "aria-hidden") == "true" and ev(pg, "document.querySelector('.sf-gh svg path').getAttribute('fill')") == "currentColor", "the GitHub mark is not a hidden currentColor path")
    # the link names the repository and points at it
    check(attr(pg, ".sf-gh", "href") == "https://github.com/the-khiem7/AWSketch", f"the href is {attr(pg, '.sf-gh', 'href')!r}")
    check(norm(txt(pg, ".sf-gh")) == "the-khiem7/AWSketch", f"the link text is {txt(pg, '.sf-gh')!r}")
    check("noopener" in (attr(pg, ".sf-gh", "rel") or ""), "the link has no rel=noopener")
    for sel in (".sf-wm", ".sf-gh", ".sf-ul"):
        check(ev(pg, "s=>getComputedStyle(document.querySelector(s)).textTransform", sel) == "none", f"{sel} is transformed to another case")
    check(ev(pg, "[...document.querySelectorAll('.sf *')].every(x=>getComputedStyle(x).borderLeftWidth==='0px')"), "a footer box has a left bar")
    # centred under the whole page, full width: the stage and the panels end above it
    foot = rect(pg, ".sf")
    check(abs((foot["l"] + foot["r"]) / 2 - 720) <= 1 and foot["w"] >= 1440 - 40, f"the footer is not centred and full width: {foot}")
    check(abs((rect(pg, ".sf-wm")["l"] + rect(pg, ".sf-wm")["r"]) / 2 - 720) <= 1 and abs((rect(pg, ".sf-gh")["l"] + rect(pg, ".sf-gh")["r"]) / 2 - 720) <= 1, "the wordmark or the link is off centre")
    check(rect(pg, ".sf-wm")["b"] <= rect(pg, ".sf-gh")["t"] + 1, "the wordmark is not above the link")
    last = ev(pg, "(()=>{const p=document.querySelector('.panels'),s=document.querySelector('.stage');return Math.max(s.getBoundingClientRect().bottom,p?p.getBoundingClientRect().bottom:0)})()")
    check(last <= foot["t"] + 0.5, f"the footer starts above the end of the stage or panels: {last} {foot}")
    # light colours
    check(ev(pg, "getComputedStyle(document.querySelector('.sf-wm .aw')).color") == "rgb(22, 32, 43)" and ev(pg, "getComputedStyle(document.querySelector('.sf-wm .sk')).color") == "rgb(224, 122, 0)", "the light wordmark colours are not ink and orange")
    # a visible focus ring on the keyboard path
    pg.keyboard.press("Shift+Tab")
    check(ev(pg, "document.activeElement===document.querySelector('.sf-gh')"), f"the link is not the last stop of the Tab order: {active(pg)}")
    ring = ev(pg, "(()=>{const s=getComputedStyle(document.querySelector('.sf-gh'));return [s.outlineStyle,parseFloat(s.outlineWidth),s.outlineColor]})()")
    check(ring[0] == "solid" and ring[1] >= 2, f"no visible focus ring: {ring}")
    until(lambda: ev(pg, "getComputedStyle(document.querySelector('.sf-ul')).backgroundSize"), lambda v: v.startswith("100%"), "the underline to draw on focus")
    pg.locator(".sf-gh").blur()
    until(lambda: ev(pg, "getComputedStyle(document.querySelector('.sf-ul')).backgroundSize"), lambda v: v.startswith("0"), "the underline to rest without focus")
    # hover draws the underline and steps the colour
    rest = ev(pg, "getComputedStyle(document.querySelector('.sf-gh')).color")
    foot_end(pg, "1440x900 hover")
    pg.locator(".sf-gh").hover()
    until(lambda: ev(pg, "getComputedStyle(document.querySelector('.sf-gh')).color"), lambda v: v != rest, "the link colour to step on hover")
    until(lambda: ev(pg, "getComputedStyle(document.querySelector('.sf-ul')).backgroundSize"), lambda v: v.startswith("100%"), "the underline to draw on hover")
    pg.mouse.move(5, 5)
    # Fit hides it and gives it back
    ev(pg, "window.scrollTo(0,0)")
    pg.locator("#fitbtn").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.sf')).display") == "none", "the footer shows in Fit")
    pg.locator("#fitbtn").click()
    check(ev(pg, "getComputedStyle(document.querySelector('.sf')).display") != "none", "the footer did not come back after Fit")
    # the end of the page: the player never covers it
    foot_end(pg, "1440x900")
    no_hscroll(pg, "1440x900 footer")
    # Night: light ink on the dark page, the accent stays orange, and the link keeps its ring
    pg.locator("#neon").click()
    aw = [int(x) for x in re.findall(r"\d+", ev(pg, "getComputedStyle(document.querySelector('.sf-wm .aw')).color"))[:3]]
    check(sum(aw) > 600, f"the Night wordmark ink is not light: {aw}")
    check(ev(pg, "getComputedStyle(document.querySelector('.sf-wm .sk')).color") == "rgb(245, 158, 11)", "the Night accent is not the Night orange")
    # the link colour eases over 150ms, so wait for it
    until(lambda: sum(int(x) for x in re.findall(r"\d+", ev(pg, "getComputedStyle(document.querySelector('.sf-gh')).color"))[:3]), lambda v: v > 400, "the Night link colour to turn light")
    foot_end(pg, "1440x900 night")
    # a phone and a narrow phone: the end of the page, no sideways scroll, a 44px tap target
    for w, h in ((390, 800), (320, 700)):
        pp = e.open(w, h)
        no_hscroll(pp, f"{w}x{h} footer load")
        foot_end(pp, f"{w}x{h}")
        check(rect(pp, ".sf-gh")["h"] >= 43.5, f"the link is under 44 high at {w}: {rect(pp, '.sf-gh')}")
        check(rect(pp, ".sf")["l"] >= -0.5 and rect(pp, ".sf")["r"] <= w + 0.5, f"the footer leaves the screen at {w}")
        no_hscroll(pp, f"{w}x{h} footer end")
        pp.locator("#fitbtn").click()
        check(ev(pp, "getComputedStyle(document.querySelector('.sf')).display") == "none", f"the footer shows in Fit at {w}")


SCENARIOS = [
    ("chips", sc_chips), ("labels", sc_labels), ("walk", sc_walk), ("hover", sc_hover), ("card", sc_card), ("pause", sc_pause),
    ("night", sc_night), ("neutral", sc_neutral), ("download", sc_download), ("icons", sc_icons), ("fit", sc_fit), ("plain", sc_plain), ("phone", sc_phone), ("phonelist", sc_phonelist),
    ("width", sc_width), ("counter", sc_counter), ("segs", sc_segs), ("header", sc_header), ("title", sc_title), ("keys", sc_keys),
    ("errors", sc_errors),
    ("panels", sc_panels), ("captions", sc_captions), ("check", sc_check), ("phonepanels", sc_phonepanels),
    ("layouts", sc_layouts), ("fallback", sc_fallback), ("lucide", sc_lucide),
    ("beside", sc_beside), ("phonebeside", sc_phonebeside), ("records", sc_records), ("footer", sc_footer),
]


# ---------------------------------------------------------------- rendering and runner

def render(spec):
    out = SUITE / spec["name"] / "page.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["uv", "run", str(RENDER), str(spec["json"]), "-o", str(out)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"render failed for {spec['name']}: {r.stderr.strip() or r.stdout.strip()}")
    spec["html"] = out
    return out


def active_specs(only_spec):
    out = []
    for name, path in SPECS:
        if only_spec and name not in only_spec:
            continue
        if path is None or not path.exists():
            if name == "atlantic":
                print("SKIP atlantic")
                continue
            print(f"FAIL spec {name}: missing {path}")
            sys.exit(2)
        out.append({"name": name, "json": path})
    return out


def run_scenarios(browser, specs, only):
    fails, passes, skips = 0, 0, 0
    for spec in specs:
        for name, fn in SCENARIOS:
            if only and name not in only:
                continue
            env = Env(browser, spec, name)
            t0 = time.time()
            status, msg = "PASS", ""
            try:
                r = fn(env)
                if r == "SKIP":
                    status = "SKIP"
                    msg = "not applicable to this spec"
                if env.errors:
                    status, msg = "FAIL", "; ".join(env.errors[:3])
            except Exception as ex:
                status = "FAIL"
                msg = (str(ex) or ex.__class__.__name__).splitlines()[0][:600]
                if not isinstance(ex, AssertionError):
                    msg += " | " + traceback.format_exc().strip().splitlines()[-3].strip()
                if env.errors:
                    msg += " | errors: " + "; ".join(env.errors[:2])
            finally:
                env.close()
            print(f"{status} {name} {spec['name']} ({time.time() - t0:.1f}s)" + (f" - {msg}" if msg else ""), flush=True)
            if status == "FAIL":
                fails += 1
            elif status == "SKIP":
                skips += 1
            else:
                passes += 1
    return passes, fails, skips


# ---------------------------------------------------------------- screenshots

FREEZE = """()=>{const svg=document.querySelector('.sheet svg');svg.pauseAnimations();
  const NS='http://www.w3.org/2000/svg';const by={};
  svg.querySelectorAll('circle.pkt').forEach(c=>{const a=c.querySelector('animateMotion');if(!a)return;const d=a.getAttribute('path');(by[d]=by[d]||[]).push([c,a])});
  Object.entries(by).forEach(([d,list])=>{const p=document.createElementNS(NS,'path');p.setAttribute('d',d);const L=p.getTotalLength();
    list.forEach(([c,a],j)=>{a.remove();const pt=p.getPointAtLength(L*(j+0.5)/(list.length+1));c.setAttribute('cx',pt.x);c.setAttribute('cy',pt.y)})})}"""


def settle(pg):
    """wait until window and sheet scroll stop moving, then scroll the window to the top."""
    last, still = None, 0
    for _ in range(40):
        cur = ev(pg, "[scrollX,scrollY,document.querySelector('.sheet').scrollLeft,document.querySelector('.sheet').scrollTop,document.querySelector('.chips').scrollLeft]")
        still = still + 1 if cur == last else 0
        last = cur
        if still >= 4:
            break
        pg.wait_for_timeout(100)
    ev(pg, "(()=>{const s=document.querySelector('.sheet');s.scrollLeft=Math.round(s.scrollLeft);window.scrollTo(0,0)})()")


def state_setup(pg, state):
    fid = flow_ids(pg)[0]
    if state == "load":
        return
    if state in ("flow-step1", "flow-last"):
        press_chip(pg, fid)
        if state == "flow-step1":
            pg.locator("#nx").click()
        else:
            pg.locator("#scrub").fill(str(count(pg, f"path.flow.f-{fid}")))
    elif state == "card":
        nid = clickable_nodes(pg)[0]
        ev(pg, "id=>document.querySelector('.node[data-id=\"'+CSS.escape(id)+'\"]').dispatchEvent(new MouseEvent('click',{bubbles:true}))", nid)
    elif state == "night":
        pg.locator("#neon").click()
    elif state == "fit":
        pg.locator("#fitbtn").click()


SHOTS = [("load", 1440, 900), ("flow-step1", 1440, 900), ("flow-last", 1440, 900), ("card", 1440, 900),
         ("night", 1440, 900), ("fit", 1440, 900), ("load", 390, 800), ("flow-step1", 390, 800)]


def take_shots(browser, spec, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    env = Env(browser, spec, "shots")
    names = []
    try:
        for state, w, h in SHOTS:
            pg = env.open(w, h, instant=True)
            state_setup(pg, state)
            pg.mouse.move(w - 1, h - 1)
            pg.wait_for_timeout(600)
            settle(pg)
            pg.add_style_tag(content="*,*::before,*::after{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;animation:none!important;transition:none!important;will-change:auto!important}")
            ev(pg, FREEZE)
            # a resize and back makes the browser lay out and raster everything once more, so no tile keeps a raster from mid-transition
            pg.set_viewport_size({"width": w + 1, "height": h})
            pg.wait_for_timeout(100)
            pg.set_viewport_size({"width": w, "height": h})
            pg.wait_for_timeout(300)
            settle(pg)
            pg.wait_for_timeout(100)
            name = f"{state}-{w}x{h}"
            for _ in range(2):  # the first capture of a page can differ by a few pixels in icon raster; keep the second
                pg.screenshot(path=str(outdir / f"{name}.png"), full_page=True, animations="disabled")
            names.append(name)
            pg.context.close()
        if env.errors:
            print(f"FAIL page errors while shooting {spec['name']}: {env.errors[:2]}")
    finally:
        env.close()
    return names, env.errors


CMP = """async ([a,b])=>{const load=s=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src='data:image/png;base64,'+s});
  const [x,y]=await Promise.all([load(a),load(b)]);
  if(x.width!==y.width)return {size:[x.width,x.height,y.width,y.height],diff:-1};
  const px=i=>{const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d');g.drawImage(i,0,0);return g.getImageData(0,0,i.width,i.height).data};
  const p=px(x),q=px(y),n=Math.min(p.length,q.length);let d=0,bx=[1e9,1e9,-1,-1];for(let k=0;k<n;k+=4){if(p[k]!==q[k]||p[k+1]!==q[k+1]||p[k+2]!==q[k+2]||p[k+3]!==q[k+3]){d++;const i=k/4,u=i%x.width,v=Math.floor(i/x.width);bx=[Math.min(bx[0],u),Math.min(bx[1],v),Math.max(bx[2],u),Math.max(bx[3],v)]}}
  return {size:[x.width,x.height,y.width,y.height],diff:d,box:bx}}"""


def baseline(browser, specs, write):
    bad = 0
    cmp_page = None
    if not write:
        cmp_page = browser.new_context().new_page()
        cmp_page.set_default_timeout(120000)
    for spec in specs:
        render(spec)
        if write:
            d = BASE / spec["name"]
            d.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(spec["html"], d / "page.html")
            names, errs = take_shots(browser, spec, d)
            bad += bool(errs)
            for n in names:
                print(f"wrote {spec['name']}/{n}.png")
            print(f"wrote {spec['name']}/page.html")
        else:
            cur = SUITE / "shots" / spec["name"]
            names, errs = take_shots(browser, spec, cur)
            bad += bool(errs)
            for n in names:
                bp = BASE / spec["name"] / f"{n}.png"
                if not bp.exists():
                    print(f"MISSING {spec['name']}/{n} (no baseline)")
                    bad += 1
                    continue
                r = cmp_page.evaluate(CMP, [base64.b64encode(bp.read_bytes()).decode(), base64.b64encode((cur / f"{n}.png").read_bytes()).decode()])
                if r["diff"] == 0 and r["size"][1] == r["size"][3]:
                    print(f"same {spec['name']}/{n}")
                elif r["diff"] == 0:
                    print(f"DIFF {spec['name']}/{n}: page height {r['size'][1]} -> {r['size'][3]}, the shared rows are identical")
                    bad += 1
                elif r["diff"] < 0:
                    print(f"DIFF {spec['name']}/{n}: size {r['size'][:2]} -> {r['size'][2:]}")
                    bad += 1
                else:
                    print(f"DIFF {spec['name']}/{n}: {r['diff']} pixels differ, in x {r['box'][0]}-{r['box'][2]} y {r['box'][1]}-{r['box'][3]}" + (f", page height {r['size'][1]} -> {r['size'][3]}" if r["size"][1] != r["size"][3] else ""))
                    bad += 1
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma separated scenario names")
    ap.add_argument("--spec", help="comma separated spec names: " + ",".join(n for n, _ in SPECS))
    ap.add_argument("--baseline-write", action="store_true")
    ap.add_argument("--baseline-compare", action="store_true")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None
    if only:
        unknown = only - {n for n, _ in SCENARIOS}
        if unknown:
            print(f"unknown scenario: {sorted(unknown)}")
            return 2
    t0 = time.time()
    lucide_env()
    specs = active_specs(set(a.spec.split(",")) if a.spec else None)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=CHANNEL, args=BROWSER_ARGS)
        try:
            if a.baseline_write or a.baseline_compare:
                bad = baseline(browser, specs, a.baseline_write)
                print(f"baseline {'write' if a.baseline_write else 'compare'}: {'OK' if not bad else str(bad) + ' problem(s)'} in {time.time() - t0:.1f}s")
                return 1 if bad else 0
            for s in specs:
                render(s)
            ok, bad, skip = run_scenarios(browser, specs, only)
        finally:
            browser.close()
    print(f"SUMMARY {ok} passed, {bad} failed, {skip} skipped, {time.time() - t0:.1f}s ({', '.join(s['name'] for s in specs)})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
