"""drawing.py: the landing page's drawings, made from the site model's record alone.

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


def _n2(v):
    s = "%.2f" % v
    return s.rstrip("0").rstrip(".") if "." in s else s
