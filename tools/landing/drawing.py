"""drawing.py: the landing page's drawings: the site from the site model's record, the joint
from the rail's design, and two schematics: the project's concept of a rivet that needs no
clip, and the clip and rivet another maker has published.

plan(lines, share) draws the reference site from above at the moment `share` of its bays are
set: one user unit is one metre, every row at its place and width, the set bays filled, the
cell's pad, each rover where the record puts it at that moment. Colours come from the page's
stylesheet (classes), so the drawing follows the page's light and dark themes. It returns the
SVG and the facts its caption states (bays set, bays, the working day).
"""

import json

MARGIN = 14.0      # metres of paper around the site
FOOT = 86.0        # metres below the site for the scale bar
BAR = 200.0        # the scale bar's length, metres


def _at(points, t):
    for (ta, xa, ya), (tb, xb, yb) in zip(points, points[1:]):
        if ta <= t <= tb:
            f = 0.0 if tb <= ta else (t - ta) / (tb - ta)
            return xa + (xb - xa) * f, ya + (yb - ya) * f
    return None


def _n(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def plan(lines, share=0.5):
    header, rows, bays, rovers, cells = None, [], [], [], []
    for s in lines:
        if not s.strip():
            continue
        r = json.loads(s)
        kind = r.get("type")
        if kind == "header":
            header = r
        elif kind == "row":
            rows.append(r)
        elif kind == "bay":
            bays.append(r)
        elif kind == "rover":
            rovers.append(r)
        elif kind == "cell":
            cells.append(r)
    g = header["geometry"]
    W, H = g["width_m"], g["height_m"]
    sets = sorted(b["set"] for b in bays)
    n_set = max(1, int(len(sets) * share))
    t = sets[n_set - 1]
    width = g["module_m"][0]
    length = {int(k): v for k, v in g["bay_length_m"].items()}

    def Y(y):
        return H - y

    built = {}
    for b in bays:
        if b["set"] <= t:
            built.setdefault(tuple(b["row"]), []).append(b)
    todo, done = [], []
    for r in rows:
        todo.append("M%s %sV%s" % (_n(r["x"]), _n(Y(r["y1"])), _n(Y(r["y0"]))))
        got = built.get(tuple(r["row"]), [])
        if got:   # the set bays of a row are one run from its served end
            lo = min(b["y"] - length[b["modules"]] / 2 for b in got)
            hi = max(b["y"] + length[b["modules"]] / 2 for b in got)
            done.append("M%s %sV%s" % (_n(r["x"]), _n(Y(hi)), _n(Y(lo))))
    cell = [c for c in cells if c["t"] <= t][-1]
    pad = g["cell_pad_m"]
    out = ['<svg class="plan" viewBox="%s %s %s %s" role="img" aria-labelledby="plan-title">' % (
        _n(-MARGIN), _n(-MARGIN), _n(W + 2 * MARGIN), _n(H + 2 * MARGIN + FOOT)),
           '<title id="plan-title">The reference site seen from above, half built, drawn to scale '
           'from the simulation\'s record</title>',
           '<path class="todo" stroke-width="%s" d="%s"/>' % (_n(width), "".join(todo)),
           '<path class="done" stroke-width="%s" d="%s"/>' % (_n(width), "".join(done)),
           '<circle class="ring" cx="%s" cy="%s" r="46"/>' % (_n(cell["x"]), _n(Y(cell["y"]))),
           '<rect class="cell" x="%s" y="%s" width="%s" height="%s"/>' % (
               _n(cell["x"] - pad[0] / 2), _n(Y(cell["y"] + pad[1] / 2)), _n(pad[0]), _n(pad[1]))]
    for r in rovers:
        p = _at(r["points"], t)
        if p is not None:
            out.append('<circle class="rover%s" cx="%s" cy="%s" r="6.5"/>' % (
                " laden" if r["laden"] else "", _n(p[0]), _n(Y(p[1]))))
    y = H + MARGIN + 34
    out.append('<path class="bar" d="M0 %sV%sM0 %sH%sM%s %sV%s"/>' % (
        _n(y - 9), _n(y + 9), _n(y), _n(BAR), _n(BAR), _n(y - 9), _n(y + 9)))
    out.append('<text class="barlabel" x="%s" y="%s">%d m</text>' % (_n(BAR + 22), _n(y + 11), BAR))
    out.append("</svg>")
    day = t / (header["params"]["hours_a_day"] * 3600.0)
    return "\n".join(out), {"bays_set": n_set, "bays": len(sets), "day": day}


def joint(rail):
    """The module's joint in section, drawn from the rail design's own dimensions (the module
    `rail`: docs/rover-cell-rail-790/rail.py). One user unit is one millimetre; Z is measured
    from the rail's top face. Cut parts are hatched as on a drawing and broken off where they
    run on; the labels state the thicknesses the design's arithmetic uses."""
    t, ct, ft = rail.T, rail.CLIP_T, rail.FLANGE_T
    half = rail.TOP_W / 2
    yh = rail.Y_HOLE
    lip = 33.0                       # the flange's lip, as the design's own drawing places it
    top = 2 * ct + ft                # the top of the clip's upper leg above the rail's top face
    hd, bd = rail.RIVET_HEAD, rail.RIVET_BODY
    left, low, high = -9.0, -15.0, 15.0   # where the rail's top, its web and the frame's wall break off

    def R(cls, y0, z0, y1, z1):      # a rectangle from (y0, z0) to (y1, z1), z up
        fill = ' fill="url(#%s)"' % cls if cls in ("steel", "alu") else ""
        return '<rect class="%s"%s x="%s" y="%s" width="%s" height="%s"/>' % (
            cls, fill, _n2(y0), _n2(-z1), _n2(y1 - y0), _n2(z1 - z0))
    o = ['<svg class="section" viewBox="-13 -21 132 42" role="img" aria-labelledby="joint-title">',
         '<title id="joint-title">Section through the joint: a blind rivet set from below through the '
         'rail and a clip on the module frame\'s flange</title>',
         '<defs><pattern id="steel" width=".8" height=".8" patternUnits="userSpaceOnUse" '
         'patternTransform="rotate(45)"><rect class="ground" width=".8" height=".8"/>'
         '<path class="hatch" d="M0 0V.8"/></pattern>'
         '<pattern id="alu" width=".5" height=".5" patternUnits="userSpaceOnUse" '
         'patternTransform="rotate(-45)"><rect class="ground" width=".5" height=".5"/>'
         '<path class="hatch" d="M0 0V.5"/></pattern></defs>']
    # the rail: its top running on to the left, its web running on below
    o.append(R("steel", left - 2, -t, half, 0))
    o.append(R("steel", half - t, low - 2, half, -t))
    # the module's frame: its flange on the rail, its wall running on above
    o.append(R("alu", 5, ct, lip, ct + ft))
    o.append(R("alu", 3, ct + ft, 5, high + 2))
    # the clip round the flange's lip
    o.append(R("clip", lip - rail.CLIP_LEG, 0, lip, ct))
    o.append(R("clip", lip - rail.CLIP_LEG, ct + ft, lip, top))
    o.append(R("clip", lip, 0, lip + 1.6, top))
    # the rivet: head under the rail, body through the stack, bulb formed on the clip
    o.append(R("rivet", yh - bd / 2, -t, yh + bd / 2, top))
    o.append(R("rivet", yh - hd / 2, -t - 3.3, yh + hd / 2, -t))
    o.append('<ellipse class="rivet" cx="%s" cy="%s" rx="8" ry="2.2"/>' % (_n2(yh), _n2(-(top + 2.0))))
    o.append('<path class="axis" d="M%s %sV%s"/>' % (_n2(yh), _n2(-(top + 8)), _n2(t + 8)))
    # where the parts run on
    o.append('<path class="cut" d="M%s %sv%sM%s %sh%sM%s %sh%s"/>' % (
        _n2(left - 1), _n2(-1.5), _n2(t + 3), _n2(half - t - 1.5), _n2(-(low - 1)), _n2(t + 3),
        _n2(1.5), _n2(-(high + 1)), _n2(5)))
    # the labels, each led to its part
    labels = [
        (top + 2.0, yh + 8, "rivet bulb, formed on the clip"),
        (top - ct / 2, lip + 1.6, "clip %s mm, stainless" % _n(ct)),
        (ct + ft / 2, lip - 3, "frame flange %s mm, aluminium" % _n(ft)),
        (-t / 2, lip + 6, "rail top %s mm, steel" % _n(t)),
        (-t - 1.65, yh + hd / 2, "rivet head %s mm, set from below" % _n(hd)),
    ]
    for (z, y, text), ty in zip(labels, [-14.0, -7.0, 0.0, 7.0, 14.0]):
        o.append('<path class="lead" d="M%s %sL60 %sH64"/>' % (_n2(y), _n2(-z), _n2(ty)))
        o.append('<circle class="dot" cx="%s" cy="%s" r=".45"/>' % (_n2(y), _n2(-z)))
        o.append('<text x="66" y="%s">%s</text>' % (_n2(ty + .9), text))
    o.append('<text class="quiet" x="7" y="-13.2">module frame</text>')
    o.append('<text class="quiet" x="-8" y="6.4">rail</text>')
    o.append("</svg>")
    return "\n".join(o)


def _rect(cls, x0, y0, x1, y1, fill=""):
    fill = ' fill="url(#%s)"' % fill if fill else ""
    return '<rect class="%s"%s x="%s" y="%s" width="%s" height="%s"/>' % (
        cls, fill, _n2(x0), _n2(y0), _n2(x1 - x0), _n2(y1 - y0))


def _steps_open(key, title, desc, steps):
    """The head of a three-step schematic (rivet_guide, rivet_clip): its paper's hatches, the
    names of its steps, each lit in its turn by the stylesheet, and a line of what happens in
    each. One user unit is about a millimetre, but nothing is to scale."""
    o = ['<svg class="section rivetfilm" viewBox="-46 -31 112 62" role="img" '
         'aria-labelledby="%s-title %s-desc">' % (key, key),
         '<title id="%s-title">%s</title>' % (key, title),
         '<desc id="%s-desc">%s</desc>' % (key, desc),
         '<defs><pattern id="%s-steel" width=".8" height=".8" patternUnits="userSpaceOnUse" '
         'patternTransform="rotate(45)"><rect class="ground" width=".8" height=".8"/>'
         '<path class="hatch" d="M0 0V.8"/></pattern>'
         '<pattern id="%s-alu" width=".5" height=".5" patternUnits="userSpaceOnUse" '
         'patternTransform="rotate(-45)"><rect class="ground" width=".5" height=".5"/>'
         '<path class="hatch" d="M0 0V.5"/></pattern></defs>' % (key, key)]
    for k, ((name, words), x) in enumerate(zip(steps, (-44, -18, 8)), 1):
        o.append('<text class="quiet rf-s%d" x="%d" y="-26">%02d %s</text>' % (k, x, k, name))
        o.append('<text class="rf-c%d" x="-44" y="-21.5">%s</text>' % (k, words))
    return o


def _labels(labels):
    """Labels down the right of a schematic, each led to its part: ((x, y), row, text, class)."""
    o = []
    for (x, y), ty, text, cls in labels:
        o.append('<g%s><path class="lead" d="M%s %sL30 %sH32.5"/><text x="34" y="%s">%s</text></g>' % (
            ' class="%s"' % cls if cls else "", _n2(x), _n2(y), _n2(ty), _n2(ty + .9), text))
    return o


BODY, FLANGE, STEM = 3.2, 7.2, 0.9   # half widths in both schematics: a rivet's body, flange and stem


def _tool(cls):
    """A setting tool from below: its nose on the rivet's flange, two jaws on the stem."""
    return '<g class="%s">%s%s%s%s</g>' % (
        cls, _rect("rf-jaw", -4.6, 5, -1.5, 10), _rect("rf-jaw", 1.5, 5, 4.6, 10),
        _rect("rf-jaw", -9, 10, -1.5, 40), _rect("rf-jaw", 1.5, 10, 9, 40))


def rivet_guide():
    """The project's concept of a joint with no clip, in three steps: a blind rivet with a tapered
    nose waits in the rail on its tool, the module lands on the nose and is led onto the rail's
    hole, and the rivet is set on the bare flange, ribs on its body cutting into the hole's edge
    to ground the frame. A schematic of an idea: nothing in it is calculated, and build.py marks
    it so. The picture as written is the module landed on the rivet; the motion is the
    stylesheet's (`.rivetfilm`, the `rg-` keyframes), so the page still runs no script."""
    o = _steps_open(
        "guide", "A blind rivet that needs no clip: insert, locate, set",
        "A section through a rail and a module frame's flange. A blind rivet with a tapered nose is "
        "pushed up through the rail by its tool and waits there. The module comes down a little to one "
        "side; its hole meets the nose and the taper leads it onto the rail's hole. The tool then pulls "
        "the rivet's stem: a wide bulb forms on the bare flange, ribs on the rivet's body cut into the "
        "edge of the hole, and the stem breaks off.",
        (("Insert", "The rivet stands in the rail on its tool, nose up."),
         ("Locate", "The module lands on the tapered nose and is led onto the hole."),
         ("Set", "The stem is pulled: a wide bulb on the bare flange, the ribs bite.")))
    o.append('<g class="rf-all">')
    o.append('<path class="axis" d="M0 -18.5V12"/>')
    o.append(_rect("steel", -50, 0, -3.5, 3, "guide-steel"))
    o.append(_rect("steel", 3.5, 0, 30, 3, "guide-steel"))
    # the module's frame: its flange, which comes down to one side and is led onto the hole
    o.append('<g class="rg-frame">')
    o.append(_rect("alu", -50, -2.4, -3.5, 0, "guide-alu"))
    o.append(_rect("alu", 3.5, -2.4, 18, 0, "guide-alu"))
    o.append('<text class="quiet rg-seated" x="-43" y="-4.4">module frame</text>')
    o.append('</g>')
    # the rivet and its tool, which come up through the rail together
    o.append('<g class="rg-rise">')
    for cls, x in (("rg-rib-l", -BODY), ("rg-rib-r", BODY)):      # the ribs, inside the body until it is set
        o.append('<polygon class="clip %s" points="%s,-2.3 %s,-.1 %s,-1.2"/>' % (
            cls, _n2(x), _n2(x), _n2(x + (1.5 if x > 0 else -1.5))))
    o.append(_rect("rivet rg-top", -BODY, -8, BODY, -2))
    o.append('<ellipse class="rivet rg-bulb" cx="0" cy="-4.3" rx="7.6" ry="1.9"/>')
    o.append(_rect("rivet rg-swell", -BODY, -2.4, BODY, 3))
    o.append(_rect("rivet", -FLANGE, 3, FLANGE, 5))
    o.append('<g class="rg-stem-up"><polygon class="rivet" points="%s,-8 %s,-8 1.1,-13 -1.1,-13"/>%s</g>' % (
        _n2(-BODY), _n2(BODY), _rect("rf-stem", -STEM, -8, STEM, 0)))
    o.append(_rect("rf-stem rg-stem-low", -STEM, 0, STEM, 16))
    o.append(_tool("rg-tool"))
    o.append('</g>')
    o.append('</g>')
    o.append('<path class="cut" d="M-44.5 -1.5v6M26.5 -1.5v6"/>')
    o.append('<text class="quiet" x="-43" y="7.6">rail</text>')
    o += _labels((((1.6, -11.5), -13.0, "tapered nose", "rg-early"), ((6.4, -5), -13.0, "wide bulb", "rg-late"),
                  ((BODY + 1.1, -1.2), -4.0, "grounding ribs", ""), ((FLANGE, 4), 9.0, "blind rivet", "")))
    o.append("</svg>")
    return "\n".join(o)


def rivet_clip():
    """A clip that holds a blind rivet before it is set, in three steps: insert, retain, set.
    The clip is another maker's (build.py's CLIP_PATENT names the published application); the
    drawing is ours, after that application's figures, and is a schematic: no dimension in it is
    the application's or this project's. It shows the form the application describes first and
    uses in its method's figures: a base on the flange and an arm under it, joined round the
    flange's lip, so the arm lies between the frame and the rail and the rivet passes through
    both. (The application also describes forms with no arm.) Parts are hatched and labelled as
    in joint(). The picture as written is the retained rivet; the motion is the stylesheet's
    (`.rivetfilm`, the `rf-` keyframes), so the page still runs no script and a reader who asks
    for less motion sees the retained rivet, still."""
    arm = 1.2                         # the arm's thickness, which lifts the flange off the rail
    f0, f1 = -arm - 2.4, -arm         # the flange's top and bottom faces
    c0, c1 = f0 - 1.6, f0             # the base's, seated
    o = _steps_open(
        "clip", "A clip that holds a blind rivet before it is set: insert, retain, set",
        "A section through a rail, a module frame's flange and a clip that wraps the flange's lip: "
        "its base on top of the flange, its arm between the flange and the rail. A blind rivet is "
        "pushed up through the rail, the arm, the flange and the base, and lifts two spring tabs on "
        "the base. The tabs hold the rivet while the frame slides to line up. A tool then pulls the "
        "rivet's stem: a bulb forms on the base, the tabs fold flat, tabs under the base bite into "
        "the frame, and the stem breaks off.",
        (("Insert", "Pushed through rail, clip and frame. The tabs lift."),
         ("Retain", "The tabs hold it. The frame can still slide to line up."),
         ("Set", "The stem is pulled: a bulb on the clip, its tabs bite the frame.")))
    o.append('<g class="rf-all">')
    o.append('<path class="axis" d="M0 -19.5V12"/>')
    # the rail: a plate running on both ways, its slot longer than the rivet's body is wide
    o.append(_rect("steel", -50, 0, -5.2, 3, "clip-steel"))
    o.append(_rect("steel", 5.2, 0, 30, 3, "clip-steel"))
    # the module's frame and the clip on it, which slide on the rail together
    o.append('<g class="rf-frame">')
    o.append(_rect("alu", -50, f0, -4.2, f1, "clip-alu"))
    o.append(_rect("alu", 4.2, f0, 18, f1, "clip-alu"))
    o.append('<text class="quiet" x="-43" y="%s">module frame</text>' % _n2(c0 - 1.4))
    # the clip's arm under the flange and its turn round the lip: these do not move as it is set
    o.append(_rect("clip", -14, f1, -3.5, 0))
    o.append(_rect("clip", 3.5, f1, 20, 0))
    o.append(_rect("clip", 18.4, c0, 20, f1))
    # its base on the flange, with a grounding tab under each side and a spring tab each side of
    # its hole; the tabs are drawn before the rivet, which hides their tips once they lie flat
    o.append('<g class="rf-clip">')
    o.append(_rect("clip", -14, c0, -3.5, c1))
    o.append(_rect("clip", 3.5, c0, 20, c1))
    for x in (-11, 11):
        o.append('<polygon class="clip" points="%s,%s %s,%s %s,%s"/>' % (
            _n2(x - 1), _n2(c1), _n2(x + 1), _n2(c1), _n2(x), _n2(c1 + 1.1)))
    o.append(_rect("clip rf-tab-l", -9.5, c0 - .9, -2.2, c0))
    o.append(_rect("clip rf-tab-r", 2.2, c0 - .9, 9.5, c0))
    o.append('</g>')
    # the rivet: the end that bulbs, the bulb, the body in the stack, the flange under the rail,
    # and the stem in two lengths, the lower one broken off and taken away by the tool
    top = c0 - 10                     # the rivet's end, inserted
    o.append('<g class="rf-rivet">')
    o.append(_rect("rivet rf-top", -BODY, top, BODY, c0 + 1))
    o.append('<ellipse class="rivet rf-bulb" cx="0" cy="%s" rx="7.6" ry="2.2"/>' % _n2(c0 - .9 - 2.2))
    o.append(_rect("rivet", -BODY, c0 + .8, BODY, 3))
    o.append(_rect("rivet", -FLANGE, 3, FLANGE, 5))
    o.append('<g class="rf-stem-up">%s%s</g>' % (_rect("rf-stem", -1.9, top + .7, 1.9, top + 1.8),
                                                 _rect("rf-stem", -STEM, top + 1.8, STEM, 0)))
    o.append(_rect("rf-stem rf-stem-low", -STEM, 0, STEM, 16))
    o.append('<g class="rf-pusher">%s%s</g>' % (_rect("rf-jaw", -6.5, 5, -1.5, 8), _rect("rf-jaw", 1.5, 5, 6.5, 8)))
    o.append('</g>')
    o.append('</g>')
    o.append(_tool("rf-tool"))
    o.append('</g>')
    o.append('<path class="cut" d="M-44.5 -1.5v6M26.5 -1.5v6"/>')
    o.append('<text class="quiet" x="-43" y="7.6">rail</text>')
    o += _labels((((9, c0 - 1.6), -14.0, "retention tab", ""), ((15, c0 + .2), -8.5, "clip, its base", ""),
                  ((11.6, c1 + .2), -3.0, "grounding tab", ""), ((16, -arm / 2), 3.0, "clip, its arm", ""),
                  ((FLANGE, 4), 9.0, "blind rivet", "")))
    o.append("</svg>")
    return "\n".join(o)


def _n2(v):
    s = "%.2f" % v
    return s.rstrip("0").rstrip(".") if "." in s else s
