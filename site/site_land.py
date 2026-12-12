#!/usr/bin/env python3
"""site_land.py (task 482): the land the reference site's layout takes, against Bomen Solar Farm as built.

  python3 site/site_land.py [--json docs/site-figures/land.json]    # under 1 s

The reference's land from its site file as site_geometry.py lays it out: the fence perimeter_m outside the tracks,
the row land (each row's length x the pitch), the east-west corridors (each its own width, across the tracks'
width; since task 491 bands paired back to back, Bomen's 3.8 m gaps between the pairs) and the north-south roads
(between the corridors). Bomen's from docs/site-layout/bomen_as_built.json:
measured on its Work As Executed drawing (BOM-CIVIL-DWG-001 rev G) by task 479's docs/site-layout/land_479.py
(--bomen writes the file; it downloads the drawing, this command does not). Land is counted the same way at both
(land_479.py, B). The extra land is the reference's corridor and road land beyond Bomen's share of row land: the
land the layout adds at a fixed capacity; at a fixed fence, the MWdc that land would hold as rows. The same for the
layout with every corridor at the cell's width (the reference before task 482) beside it.

site/site_figures.py --run land writes the JSON with the commit and a fingerprint of what it reads
(site_figures.fingerprint with this file and Bomen's), and the README's block "land" ("The reference site") from it.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_inputs  # noqa: E402
from site_geometry import Site  # noqa: E402

BOMEN = "docs/site-layout/bomen_as_built.json"  # site_figures.LAND_CODE names it and this file (the fingerprint's)


def land(data, bay_length):
    """The layout's land in m2 (and its MWdc)."""
    s = Site(data, bay_length)
    lay = data["layout"]
    per = site_inputs.value(lay, "perimeter_m")
    rows = len(s.rows()) * s.pitch * s.row_length
    corr = sum(s.cws) * s.width
    roads = (s.cols + 1) * s.rw * s.bands * s.row_length
    return {
        "widths_m": s.cws,
        "fence_m2": (s.width + 2 * per) * (s.height + 2 * per),
        "rows_m2": rows,
        "corridors_m2": corr,
        "roads_m2": roads,
        "tracks_m": [s.width, s.height],
        "perimeter_m": per,
        "mwdc": s.modules() * site_inputs.value(data["module"], "rating_w") / 1e6,
    }


def against(m, k_b):
    """The extra land of layout m at Bomen's share k_b of corridor and road land to row land."""
    cr = m["corridors_m2"] + m["roads_m2"]
    extra = cr - k_b * m["rows_m2"]
    lost = ((m["rows_m2"] + cr) / (1 + k_b) - m["rows_m2"]) * m["mwdc"] / m["rows_m2"]
    return dict(
        m,
        share=cr / m["rows_m2"],
        extra_m2=extra,
        extra_of_fence=extra / m["fence_m2"],
        mwdc_lost=lost,
    )


def figures(tree):
    data = site_inputs.site(tree)
    bay_length = site_inputs.rover(tree)["bay_length"]
    with open(os.path.join(tree, BOMEN), encoding="utf-8") as f:
        b = json.load(f)
    k_b = (b["corridors_m2"] + b["roads_m2"]) / b["rows_m2"]
    k_track = (b["corridors_m2"] + b["roads_m2"] + b["track_inside_fence_m2"]) / b["rows_m2"]
    ref = against(land(data, bay_length), k_b)
    cell_w = max(ref["widths_m"])
    uni = json.loads(json.dumps(data))
    uni["layout"].pop("corridor_widths_m", None)
    uni["layout"]["corridor_width_m"] = {"value": cell_w}
    before = against(land(uni, bay_length), k_b)
    ref["extra_with_track_m2"] = ref["corridors_m2"] + ref["roads_m2"] - k_track * ref["rows_m2"]
    return {
        "reference": ref,
        "every_corridor_at_the_cell": before,
        "bomen": dict(b, share=k_b, share_with_track=k_track),
        "site": data["site"]["name"]["value"]
        if isinstance(data["site"]["name"], dict)
        else data["site"]["name"],
    }


def ha(m2):
    return m2 / 1e4


def widths(ws):
    runs = []
    for w in ws:
        if runs and runs[-1][0] == w:
            runs[-1][1] += 1
        else:
            runs.append([w, 1])
    return "/".join("%g" % w + (" x%d" % n if n > 1 else "") for w, n in runs)


def report(d, out=sys.stdout):
    r, u, b = d["reference"], d["every_corridor_at_the_cell"], d["bomen"]
    w = lambda s: print(s, file=out)
    w(
        "land (task 482): the reference's layout against Bomen as built (%s, measured by task 479's land_479.py: %s)"
        % (b["drawing"], BOMEN)
    )
    w(
        "%-34s %9s %8s %8s %9s %13s %9s %10s"
        % (
            "layout",
            "fence ha",
            "rows ha",
            "corr ha",
            "roads ha",
            "corr+rd ha",
            "% rows",
            "extra ha",
        )
    )
    for name, m in (
        ("reference (%s m)" % widths(r["widths_m"]), r),
        ("every corridor %g m (before 482)" % max(u["widths_m"]), u),
    ):
        w(
            "%-34s %9.1f %8.1f %8.1f %9.1f %13.1f %8.1f%% %10.1f"
            % (
                name,
                ha(m["fence_m2"]),
                ha(m["rows_m2"]),
                ha(m["corridors_m2"]),
                ha(m["roads_m2"]),
                ha(m["corridors_m2"] + m["roads_m2"]),
                100 * m["share"],
                ha(m["extra_m2"]),
            )
        )
    w(
        "%-34s %9.1f %8.1f %8.1f %9.1f %13.1f %8.1f%% %10s"
        % (
            "Bomen as built",
            ha(b["fence_m2"]),
            ha(b["rows_m2"]),
            ha(b["corridors_m2"]),
            ha(b["roads_m2"]),
            ha(b["corridors_m2"] + b["roads_m2"]),
            100 * b["share"],
            "-",
        )
    )
    w(
        "reference: fence %.1f ha, corridors and roads %.1f ha, %.1f %% of its row land (Bomen %.1f %%), extra land "
        "%.1f ha (%.1f %% of its fence; %.1f MWdc at a fixed fence); every corridor at %g m: fence %.1f ha, %.1f %%, "
        "extra %.1f ha; with Bomen's %.1f ha of 4 m track counted (%.1f %%): extra %.1f ha"
        % (
            ha(r["fence_m2"]),
            ha(r["corridors_m2"] + r["roads_m2"]),
            100 * r["share"],
            100 * b["share"],
            ha(r["extra_m2"]),
            100 * r["extra_of_fence"],
            r["mwdc_lost"],
            max(u["widths_m"]),
            ha(u["fence_m2"]),
            100 * u["share"],
            ha(u["extra_m2"]),
            ha(b["track_inside_fence_m2"]),
            100 * b["share_with_track"],
            ha(r["extra_with_track_m2"]),
        )
    )


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    tree = os.path.abspath(a.tree)
    d = figures(tree)
    import site_figures

    d["fingerprint"], d["commit"] = site_figures.fingerprint(tree, site_figures.LAND_CODE)
    d["command"] = "python3 site/site_land.py"
    report(d)
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(d, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
