#!/usr/bin/env python3
"""site_cell_window.py: may the cell build bays after hours into a stock for the rovers to set by day,
and what that is worth (task 389; docs/site-cell-window/README.md).

Prints, from the tree:
  1. the cell's sound power alone after hours (site/cell_noise.json), with and without the cheaper cuts;
  2. its level at Bomen's non-associated residences from its stand(s), and the share of its days at stands
     that meet each reading of the out-of-hours rule (the Secretary's 35 dBA, an 'inaudible' 25 dBA);
  3. modules a day for each cell window (the reference, 07-22, 06-24) at each stand share, what limits it
     and the stock it needs (bays, stands, ground area);
  4. the after-hours crew and modules a paid person-hour beside the reference's;
  5. the deliveries the after-hours bays need and the pallet stock that stages them by day.

  python3 site/site_cell_window.py [--tree DIR] [--quick]

--quick stops each case after 3,000 bays (a check of the machinery, not the figures). Standard library;
about 20 s a case on one core, the cases run in parallel (at most 4 processes).
"""

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_crew  # noqa: E402
import site_inputs  # noqa: E402
import site_model  # noqa: E402
import site_run  # noqa: E402
from site_geometry import Site  # noqa: E402

UNLIMITED = 100000          # stands: the stock is not limited, to find what it needs
AFTER_CREW = (("cell attendant", 1, "clears the cell's stops first (cell_reset_min's 2 min try): the reset rule needs one at the cell"),
              ("technician", 1, "the 26 % of stops escalated (cell_reset_min's 10 min); and nobody works alone at night"),
              ("yard hand", 1, "a quarter pallet change, a tube and the rails a bay at the cell (yard_s_a_bay 45 s), from the kits staged by day"))
STAND_M = (1.0, 1.0, 6.0)   # clear length beyond the bay, clear width beside it, a lane at the stands' ends (m, ours)


def energy_sum(levels):
    return 10.0 * math.log10(sum(10.0 ** (x / 10.0) for x in levels)) if levels else -99.0


def cell_lw(noise, col=1, cuts=()):
    """The cell's sound power alone (dB(A)) at column col (0 low, 1 central, 2 high) with the named cuts."""
    out = []
    for it in noise["items"]:
        lw = it["lw"][col] + 10.0 * math.log10(it["count"] * it["duty"])
        for c in cuts:
            cut = noise["cuts"][c]
            if cut["on"] == "all" or cut["on"] == it["id"]:
                lw += cut["db"]
        out.append(lw)
    return energy_sum(out)


def receivers_from(site, noise, x, y):
    """[(id, distance m)] from a stand at (x, y): each receiver square off the nearest point of its side."""
    to_side = {"south": y, "north": site.height - y, "west": x, "east": site.width - x}
    return [(r["id"], to_side[r["side"]] + r["m"]) for r in noise["receivers"]["list"]]


def lp(lw, r):
    return lw - 20.0 * math.log10(r) - 8.0


def stands(inp, rows_per_zone):
    """[(x, y, share of the bays built there)] of the cell's stands under a zone width (None: never moved)."""
    site = Site(inp["site"], inp["rover"]["bay_length"])
    zs = site_model.zones(site, rows_per_zone)
    n = float(sum(len(rows) for _, rows in zs))
    return site, [(st[0], site.corridor_y(st[1]), len(rows) / n) for st, rows in zs]


def share(site, noise, sts, lw, limit_db):
    """The share of the cell's days at stands where every receiver gets at most limit_db, and the worst
    receiver's level and margin at the first stand."""
    ok = 0.0
    for x, y, w in sts:
        if max(lp(lw, r) for _, r in receivers_from(site, noise, x, y)) <= limit_db + 1e-9:
            ok += w
    return ok


def run_case(inp, window_h, stand_share, stock, quick, yard_kits=None):
    ov = {"cell_window_h": window_h, "cell_stand_share": stand_share, "stock_bays": stock}
    if yard_kits:
        ov["yard_kits"] = yard_kits
    p = site_model.params(inp, overrides=ov)
    if stock <= 0:
        return site_run.run_case(inp) if not quick else site_model.run(inp, p, None, rule="never",
                                                                         stop_after_bays=3000)
    return site_model.run(inp, p, None, rule="never", stop_after_bays=3000 if quick else None)


def _job(a):
    return a[0], run_case(*a[1:])


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--tree", default=os.path.dirname(HERE))
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    inp = site_inputs.read(a.tree)
    noise = json.load(open(os.path.join(a.tree, "site", "cell_noise.json")))
    ops = inp["site"]["operations"]
    w = print

    # 1. Sound power.
    w("1. The cell alone after hours (%s, site/cell_noise.json): sound power LwA, low / central / high" % inp["version"])
    cut_sets = (("no cuts", ()), ("bowl hoods", ("bowl_hoods",)), ("bowl hoods and an enclosure", ("bowl_hoods", "enclosure")))
    lws = {}
    for name, cuts in cut_sets:
        lws[name] = [cell_lw(noise, c, cuts) for c in range(3)]
        w("   %-28s %5.1f / %5.1f / %5.1f dB(A)" % (name, *lws[name]))
    for it in noise["items"]:
        w("     %-20s %5.1f dB(A) central (%d x %.1f, duty %.3f)" % (
            it["id"], it["lw"][1] + 10 * math.log10(it["count"] * it["duty"]), it["count"], it["lw"][1], it["duty"]))

    # 2. Levels at the receivers and the stand share.
    site, ref_st = stands(inp, None)
    x, y, _ = ref_st[0]
    w("\n2. Levels at Bomen's residences from the reference stand (the cell never moves: x %.0f, y %.0f m; "
      "Lp = Lw - 20 log r - 8)" % (x, y))
    for rid, r in receivers_from(site, noise, x, y):
        w("   %-20s %5.0f m: %s" % (rid, r, ", ".join("%s %.1f" % (n, lp(lws[n][1], r)) for n, _ in cut_sets)))
    shares = {}
    w("   share of the cell's days at stands meeting the level at every residence (never moved / a station each "
      "104 rows / each 52 rows, if it moved), central / high Lw:")
    for cname, cr in noise["criteria"].items():
        for name, _ in cut_sets:
            got = []
            for n in (None, 104, 52):
                s2, sts = stands(inp, n)
                got.append((share(s2, noise, sts, lws[name][1], cr["db"]), share(s2, noise, sts, lws[name][2], cr["db"])))
            shares[(cname, name)] = got[0]
            w("   %-9s %4.0f dBA, %-28s %s" % (cname, cr["db"], name, " / ".join("%.2f-%.2f" % g for g in got)))
        worst = min(r for _, r in receivers_from(site, noise, x, y))
        w("     the reference stand meets it up to Lw %.1f dB(A) (the nearest residence at %.0f m)" % (
            cr["db"] + 8 + 20 * math.log10(worst), worst))

    # 3. The cases.
    windows = [("reference: the placing window 07-18", ops["hours_a_day"]["window_h"])]
    for k, (h0, h1) in ops["cell_window_h"]["cases"].items():
        windows.append(("cell %s" % k, h1 - h0))
    want = {}
    for label, wh in windows:
        for sh in sorted({round(v, 4) for g in shares.values() for v in g}):
            if wh == ops["hours_a_day"]["window_h"]:
                want[(wh, 1.0, 0)] = None
                break
            if sh <= 0:
                want[(wh, 0.0, 0)] = None
                continue
            want[(wh, sh, UNLIMITED)] = None
    # kits: the night's bays staged in the cell's yard by day (the shuttle runs by day only)
    kit = int(site_inputs.value(ops, "kit_bays"))
    cyc = sum(inp["cell"][m]["cycle_s"] for m in inp["cell"]) / len(inp["cell"])
    W = ops["hours_a_day"]["window_h"]

    def kits_for(wh):
        night = max(0, wh - W) * 3600.0 / cyc
        return max(int(site_inputs.value(ops, "yard_kits")), 2 + int(math.ceil(night / kit)))

    import concurrent.futures

    def run_all(keys):
        jobs = [((wh, sh, st), inp, wh, sh, st, a.quick, kits_for(wh) if st else None) for wh, sh, st in keys]
        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, min(4, len(jobs)))) as ex:
            return dict(ex.map(_job, jobs))
    # first: each case with a stock that is not limited, and the fleet alone (a cell that always has a bay
    # ready: a cell window of 1,000 h); then each case with its stock limited to one stretch of the cell's
    # own hours (the most bays it begins in one, rounded up to 10)
    FLEET = 1000
    res = run_all(list(want) + [(FLEET, 1.0, UNLIMITED)])
    fleet = res.pop((FLEET, 1.0, UNLIMITED))
    more = []
    for (wh, sh, st), r in list(res.items()):
        if st == UNLIMITED:
            cap = int(math.ceil(max(1, r["night_bays_max"]) / 10.0) * 10)
            more.append((wh, sh, cap))
    res.update(run_all(more))
    ref = res[(W, 1.0, 0)]
    mpd0 = ref["modules_per_day"]
    pallet = site_inputs.value(inp["site"]["module"], "per_pallet")
    bl = max(inp["rover"]["bay_length"].values())
    area_bay = (bl + 2 * STAND_M[0]) * (site.module_length + STAND_M[1]) + STAND_M[2] * (site.module_length + STAND_M[1])

    def limit_of(r):
        """The cell or its stops (no stock: site_run's rule); with a stock: the stock when the same window
        with a stock not limited places over 1 % more, else the fleet when the figure is within 3 % of the
        fleet alone's, else the cell's hours."""
        if r.get("stock_bays", 0) <= 0:
            return site_run.limit(r)
        unl = res.get((r["cell_window_h"], round(r["cell_stand_share"], 4), UNLIMITED))
        if unl is not None and unl["modules_per_day"] > 1.01 * r["modules_per_day"]:
            return "the stock"
        if r["modules_per_day"] >= 0.97 * fleet["modules_per_day"]:
            return "the fleet"
        return "the cell"
    w("\n3. Modules a day (rover-set) by cell window and stand share; the cell never moves, as at the reference. "
      "Stock 'any': not limited, to find what it needs; else limited to one stretch of the cell's own hours")
    w("   the fleet alone (the cell never makes a rover wait; stock not limited): %.0f a day (%+.1f %%)" % (
        fleet["modules_per_day"], 100 * (fleet["modules_per_day"] - mpd0) / mpd0))
    w("   %-38s %6s %6s %8s %8s %-11s %7s %7s %8s %6s" % ("window", "share", "limit", "a day", "vs ref", "limits",
                                                          "stock", "stands", "area m2", "kits"))
    table = []
    for label, wh in windows:
        for (wh2, sh, st), r in sorted(res.items(), key=lambda kv: (-kv[0][1], -kv[0][2])):
            if wh2 != wh:
                continue
            smax = r.get("stock_max", 0)
            table.append((label, wh, sh, st, r))
            w("   %-38s %6.2f %6s %8.0f %+7.1f%% %-11s %7d %7d %8.0f %6s" % (
                label, sh, "any" if st == UNLIMITED else str(st), r["modules_per_day"],
                100 * (r["modules_per_day"] - mpd0) / mpd0, limit_of(r), smax,
                smax + 1 if st else 0, (smax + 1) * area_bay if st else 0,
                r.get("yard_kits", "") if st else ""))
    w("   (stock: the most bays on stands; stands: one more, in the cell; area: %.0f m2 a stand with its share of a "
      "rovers' lane, ours; kits: the cell yard's loads of %d bays, staged by day)" % (area_bay, kit))

    # 4. Crew.
    w("\n4. People and paid hours (reference_site.json 'crew' by day; after hours: %s)" % ", ".join(
        "%s %d" % (n, k) for n, k, _ in AFTER_CREW))
    n_after = sum(k for _, k, _ in AFTER_CREW)
    hol = ops["hours_a_day"].get("public_holidays_a_year", 0) / 365.25
    w("   %-38s %6s %8s %10s %10s %10s %8s %8s" % ("window", "share", "a day", "ph system", "ph after", "ph site",
                                                     "mph sys", "mph site"))
    for label, wh, sh, st, r in table:
        c = site_crew.crew(inp, r)
        extra_paid = n_after * max(0, wh - ops["hours_a_day"]["window_h"]) * (1 - hol) * sh * r["days"] if st else 0.0
        ph_sys = c["person_hours"]["system"] + extra_paid
        ph_site = c["person_hours"]["site"] + extra_paid
        w("   %-38s %6.2f %8.0f %10.1f %10.1f %10.1f %8.1f %8.1f" % (
            label, sh, r["modules_per_day"], ph_sys / r["days"], extra_paid / r["days"], ph_site / r["days"],
            r["rover_modules"] / ph_sys, r["modules"] / ph_site))
    w("   (person-hours a calendar day of the build; after hours paid every hour of the cell's window beyond 18:00 "
      "(and before 07:00), the weather's stops and public holidays as by day; evening and night rates are dollars, "
      "not hours, and are not counted)")

    # 5. Deliveries.
    w("\n5. Deliveries by day only (trucks to standard hours) and the pallets staged for the night")
    for label, wh, sh, st, r in table:
        if not st:
            continue
        nb = r.get("night_bays_max", 0)
        mods = nb * sum(site.row_bays) / len(site.row_bays)
        w("   %-38s share %.2f, stock %s: %.0f modules, %.0f tubes, %.0f rails a day (%.1f pallets of %g, %.1f containers of 620); "
          "the most bays built in one stretch of the cell's own hours %d: %.0f modules (%.1f pallets), %d tubes and "
          "%.0f rails staged at the cell by 18:00" % (
              label, sh, "any" if st == UNLIMITED else st, r["site_modules_per_day"], r["tubes_per_day"], r["rails_per_day"],
              r["site_modules_per_day"] / pallet, pallet, r["site_modules_per_day"] / 620.0, nb, mods,
              mods / pallet, nb, nb * (mods / max(nb, 1) + 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
