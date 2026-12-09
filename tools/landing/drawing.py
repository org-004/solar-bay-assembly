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
