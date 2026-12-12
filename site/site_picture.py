"""site_picture.py: the site from above when half its bays are set, drawn from a record alone.

    python3 site/site_picture.py RECORD OUT.svg [--share 0.5]

Rows are outlined; the bays set by then are filled; the cell is the red box (its pad), each
rover a dot (filled when it carries a bay). The caption names the record's commit inputs, the
time and that it is a simulation (programs/site: everything shown is a run played back).
"""

import gzip
import json
import sys


def at(points, t):
    for (ta, xa, ya), (tb, xb, yb) in zip(points, points[1:]):
        if ta <= t <= tb:
            f = 0.0 if tb <= ta else (t - ta) / (tb - ta)
            return xa + (xb - xa) * f, ya + (yb - ya) * f
    return None


def svg(lines, share=0.5):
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
    sets = sorted(b["set"] for b in bays)
    t = sets[max(0, int(len(sets) * share) - 1)]
    W, H = g["width_m"], g["height_m"]
    scale = 900.0 / max(W, H)
    half_w = g["module_m"][0] / 2

    def X(x):
        return "%.1f" % (x * scale + 10)

    def Y(y):
        return "%.1f" % ((H - y) * scale + 10)

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif" font-size="12">'
        % (W * scale + 20, H * scale + 70),
        '<rect x="0" y="0" width="100%" height="100%" fill="#f4f1ea"/>',
    ]
    built = {}
    for b in bays:
        if b["set"] <= t:
            built.setdefault(tuple(b["row"]), []).append(b)
    L = {int(k): v for k, v in g["bay_length_m"].items()}
    for r in rows:
        x, y0, y1 = r["x"], r["y0"], r["y1"]
        out.append(
            '<rect x="%s" y="%s" width="%.1f" height="%.1f" fill="#ddd6c6"/>'
            % (X(x - half_w), Y(y1), 2 * half_w * scale, (y1 - y0) * scale)
        )
        got = built.get(tuple(r["row"]), [])
        if got:  # the set bays of a row are one run from its served end
            lo = min(b["y"] - L[b["modules"]] / 2 for b in got)
            hi = max(b["y"] + L[b["modules"]] / 2 for b in got)
            out.append(
                '<rect x="%s" y="%s" width="%.1f" height="%.1f" fill="#1f3f73"/>'
                % (X(x - half_w), Y(hi), 2 * half_w * scale, (hi - lo) * scale)
            )
    cell = [c for c in cells if c["t"] <= t][-1]
    pad = g["cell_pad_m"]
    out.append(
        '<rect x="%s" y="%s" width="%.1f" height="%.1f" fill="#c0392b"/>'
        % (X(cell["x"] - pad[0] / 2), Y(cell["y"] + pad[1] / 2), pad[0] * scale, pad[1] * scale)
    )
    for r in rovers:
        p = at(r["points"], t)
        if p is not None:
            out.append(
                '<circle cx="%s" cy="%s" r="3" fill="%s" stroke="#7a4a00"/>'
                % (X(p[0]), Y(p[1]), "#e67e22" if r["laden"] else "#ffffff")
            )
    day = t / (header["params"]["hours_a_day"] * 3600.0)
    out.append(
        '<text x="10" y="%.0f">Simulation, not a photograph: the site model\'s record (inputs: cell %s, %s), '
        "%d of %d bays set, working day %.1f.</text>"
        % (
            H * scale + 35,
            header["version"],
            header["rule"],
            len([s for s in sets if s <= t]),
            len(sets),
            day,
        )
    )
    out.append(
        '<text x="10" y="%.0f">Rows outlined, set bays filled; red: the cell; dots: rovers (orange carrying a bay).</text>'
        % (H * scale + 55)
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(argv):
    share = 0.5
    if "--share" in argv:
        i = argv.index("--share")
        share = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    opener = gzip.open if argv[0].endswith(".gz") else open
    with opener(argv[0], "rt", encoding="utf-8") as f:
        text = svg(f, share)
    with open(argv[1], "w", encoding="utf-8") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
