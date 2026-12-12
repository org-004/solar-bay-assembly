"""//site:site_test: the site model on the current tree and on small sites made from it.

  - the same inputs give the same record, byte for byte;
  - every module of the site is placed, each bay once and in its row's order;
  - the record's rovers keep apart and keep off the rows (site_check.py), on a small site and
    on crowded cases (a big fleet, fast, the cell never moved);
  - the model reads the cell, the placing and the rover from the tree: changing them there
    changes its figure (it holds no copy);
  - the 200 m rule keeps every laden drive of the reference site within 200 m;
  - the traffic rules catch two rovers meeting head on in an aisle;
  - the picture is drawn from a record and says it is a simulation;
  - the record carries its commit, its case, the clock and a day line (sunrise, sunset) for
    every working day (task 334);
  - the film's last frame shows the record's totals: its counters of modules, MWdc and bays,
    and its day, are the summary's (task 334, R6);
  - the figure counts the modules the rovers set; the row-end crew sets each row's first bay, and
    the two together are the site's modules (task 339, R1);
  - a move's unpowered steps go on through the daily stop, and timing the zones to the stop builds
    the site no later than the plain rule; its record passes site_check (task 339, R3);
  - the crew (task 347): every trade the task names, each with people, low, high, basis and what it
    scales with; the trades sum to the crew; its person-hours are the record's working hours, the
    weather's stop added as paid (task 371), times the shift crews plus the record's moves times the move crew; the feeders cover the model's busy
    shares; the low case gives more modules a person-hour than the reference, the high fewer;
  - task 408: the hours worked are the weather's less the mud days; the staggered breaks lengthen each stop by
    the arithmetic of the site file; uncovered the cell stands through them; the first weeks add their days;
  - task 481: the start-month banks (weather/day_hours.csv and the US case's day file) average the model's own
    hours a calendar day, the award's breaks counted as the model counts them, within 1 %.

Run by Bazel in the runfiles tree (the inputs at the current commit), or by hand from the
repository's root: python3 site/site_test.py.
"""

import copy
import io
import json
import math
import os
import shutil
import sys
import tempfile

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "site"))

import site_check  # noqa: E402
import site_clock  # noqa: E402
import site_crew  # noqa: E402
import site_film  # noqa: E402
import site_geometry  # noqa: E402
import site_inputs  # noqa: E402
import site_model  # noqa: E402
import site_picture  # noqa: E402
import site_traffic  # noqa: E402
import site_run  # noqa: E402

failures = []


def check(ok, what):
    if not ok:
        failures.append(what)
        print("FAIL: " + what)


def small(inp, cols=2, bands=3, rows=6, bays=(9, 8, 9, 8)):
    i2 = copy.deepcopy(inp)
    lay = i2["site"]["layout"]
    lay["blocks_east_west"]["value"] = cols
    lay["blocks_north_south"]["value"] = bands
    lay["rows_per_block"]["value"] = rows
    lay["row_bays"]["value"] = list(bays)
    i2["site"]["operations"]["ramp_days"]["value"] = (
        0  # task 408: a whole site's first weeks; none on a small one
    )
    return i2


def record(inp, rows_per_zone, **kw):
    p = site_model.params(inp, **kw)
    f = io.StringIO()
    res = site_model.run(inp, p, rows_per_zone, write=site_model.Writer(f), rule="test")
    return res, f.getvalue()


def copy_tree(dst):
    for rel in site_inputs.read(ROOT)["files"]:
        os.makedirs(os.path.join(dst, os.path.dirname(rel)), exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, rel), os.path.join(dst, rel))


def main():
    inp = site_inputs.read(ROOT)
    check(
        inp["version"] is not None and set(inp["cell"]) == {8, 9},
        "the chosen version and both bay types",
    )

    # Same inputs, same record; all modules placed; the record keeps its own rules.
    s = small(inp)
    site = site_geometry.Site(s["site"], s["rover"]["bay_length"])
    a, rec_a = record(s, 6)
    b, rec_b = record(s, 6)
    check(rec_a == rec_b, "the same inputs give the same record")
    check(
        a["modules"] == a["site_modules"] == site.modules(),
        "modules placed %d of the site's %d" % (a["modules"], a["site_modules"]),
    )
    bays = [json.loads(x) for x in rec_a.splitlines() if '"type":"bay"' in x]
    check(
        len(bays) == len(site.rows()) * len(site.row_bays), "a bay line for every bay of the site"
    )
    check(len({(tuple(x["row"]), x["k"]) for x in bays}) == len(bays), "each bay set once")
    found = site_check.check(rec_a.splitlines())
    check(not found, "site_check on the small site: %s" % found[:3])
    check(a["moves"] == len(site_model.zones(site, 6)) - 1, "the cell moves between its stations")

    # Task 339, R1: the figure counts the modules the rovers set; each row's first bay is set by the
    # row-end crew, and the two together are the site's modules.
    check(
        a["rover_modules"] + a["others_modules"] == a["site_modules"],
        "rover-set %d + others' %d = the site's %d modules"
        % (a["rover_modules"], a["others_modules"], a["site_modules"]),
    )
    crew = [x for x in bays if x["by"] == "crew"]
    check(
        len(crew) == len(site.rows()) and sum(x["modules"] for x in crew) == a["others_modules"],
        "one crew-set bay a row: %d of %d rows" % (len(crew), len(site.rows())),
    )
    first = {}
    for x in sorted(bays, key=lambda x: x["set"]):
        first.setdefault(tuple(x["row"]), x)
    check(all(x["by"] == "crew" for x in first.values()), "the crew sets each row's first bay")
    check(
        abs(a["modules_per_day"] - a["rover_modules"] / a["days"]) < 1e-6
        and abs(a["modules_per_day"] + a["others_per_day"] - a["site_modules_per_day"]) < 1e-6,
        "modules a day: the rovers' %.1f + others' %.1f = the site's %.1f"
        % (a["modules_per_day"], a["others_per_day"], a["site_modules_per_day"]),
    )
    order = site_model.bay_order(
        site, site_model.zones(site, 6)[0][0], site_model.zones(site, 6)[0][1]
    )
    seen = set()
    for row, n, k, j in order:
        check(n == 0 or row in seen, "a row's first bay is built before its others")
        seen.add(row)
    check(
        len(order) == len(site_model.zones(site, 6)[0][1]) * len(site.row_bays),
        "every bay of a zone once",
    )

    # Task 339, R3: a move's unpowered steps go on through the daily stop; the rule that times the
    # zones to the stop builds the site no later than the plain rule, and its record keeps the rules.
    hr, H, S = 3600.0, 20 * 3600.0, 4 * 3600.0
    st = [(0.25 * hr, True), (3.42 * hr, False), (0.5 * hr, True)]
    for m0, plain, stop in ((10, 14.17, 14.17), (18, 22.17, 20.5), (19.9, 24.07, 24.07)):
        e0 = site_model.move_end(m0 * hr, st, H, S, False) / hr
        e1 = site_model.move_end(m0 * hr, st, H, S, True) / hr
        check(
            abs(e0 - plain) < 1e-6 and abs(e1 - stop) < 1e-6,
            "a move from %.2f h ends at %.2f h plain (want %.2f), %.2f h in the stop (want %.2f)"
            % (m0, e0, plain, e1, stop),
        )
    two = [(1.0 * hr, False), (1.0 * hr, False), (6.0 * hr, False)]
    check(
        abs(site_model.move_end(19.5 * hr, two, H, S, True) / hr - 23.5) < 1e-6,
        "unpowered steps share one stop (0.5 h of the day, 4 h of the stop, then 3.5 h)",
    )
    p_ref = site_model.params(s)
    try:
        site_model.run(s, p_ref, 2, in_stop=True)
        refused = False
    except ValueError:
        refused = True
    check(
        refused and not p_ref["move_in_stop"] and not site_run.rows_for("best", s, p_ref)[1],
        "the reference window allows no move step outside it (move_in_stop 0, task 375)",
    )
    p_s = site_model.params(s, overrides={"move_in_stop": 1})  # the night-work case's rule
    sizes, timed = site_model.timed_sizes(s, p_s, 2)
    plain = site_model.run(s, p_s, 2)
    check(
        timed["working_s"] <= plain["working_s"] + 1e-6 and timed["in_stop"],
        "moves timed to the stop: %.0f s against %.0f s plain"
        % (timed["working_s"], plain["working_s"]),
    )
    f = io.StringIO()
    site_model.run(s, p_s, 2, write=site_model.Writer(f), rule="test", in_stop=True, sizes=sizes)
    found = site_check.check(f.getvalue().splitlines())
    check(
        not found and json.loads(f.getvalue().splitlines()[0])["move_in_stop"],
        "site_check with moves in the stop: %s" % found[:3],
    )

    # Crowded: twenty rovers at 3 m/s with the cell never moved, and five at 1 m/s.
    for kw, n in (
        ({"fleet": 20, "speed": 3.0}, None),
        ({"fleet": 5, "speed": 1.0, "uptime": 1.0}, 12),
    ):
        r, rec = record(s, n, **kw)
        found = site_check.check(rec.splitlines())
        check(
            not found and r["modules"] == r["site_modules"], "site_check %s: %s" % (kw, found[:3])
        )

    # The 200 m rule on the reference site.
    ref = site_model.site_for(
        inp, moving=True
    )  # task 482: the corridors a moving cell stands in widened
    n200 = site_model.max200_rows(ref)
    longest, _ = site_model.drives(ref, site_model.zones(ref, n200))
    check(longest <= 200.0, "the 200 m rule's longest drive %.1f m" % longest)

    # Read, not copied: the figure moves with the tree's cell, placing and rover.
    with tempfile.TemporaryDirectory() as d:
        copy_tree(d)
        base = site_model.run(
            small(site_inputs.read(d)), site_model.params(small(site_inputs.read(d))), 6
        )
        check(
            abs(base["modules_per_day"] - a["modules_per_day"]) < 1e-6,
            "a copied tree gives the same figure",
        )
        v = site_inputs.chosen_version(d)
        path = os.path.join(d, v["scores"])
        card = json.load(open(path))
        for m in card["measures"]:
            if m["name"] == "cycle_s":
                m["value"] *= 0.5
        json.dump(card, open(path, "w"))
        env_path = os.path.join(d, site_inputs.ENVELOPE)
        env = json.load(open(env_path))
        for fld in env["fields"]:
            if fld["name"] == "speed_travel":
                fld["value"] = 2.0
        json.dump(env, open(env_path, "w"))
        i3 = site_inputs.read(d)
        check(
            i3["cell"][9]["cycle_s"] == inp["cell"][9]["cycle_s"] * 0.5
            and i3["rover"]["speed_travel"] == 2.0,
            "the tree's cell and rover are what the model reads",
        )
        moved = site_model.run(small(i3), site_model.params(small(i3)), 6)
        check(
            moved["modules_per_day"] > base["modules_per_day"] * 1.05,
            "a faster cell and rover at the tree raise the figure: %.0f -> %.0f"
            % (base["modules_per_day"], moved["modules_per_day"]),
        )
        os.remove(os.path.join(d, site_inputs.SWEEP))
        try:
            site_inputs.read(d)
            check(False, "a tree without the placing record is refused")
        except site_inputs.InputError:
            pass

    # Task 361: the cell's uptime is derived from its stops' reset time and its hardware, not given;
    # the rovers keep their own; a shorter reset raises the figure; --uptime still sets one uptime.
    p0 = site_model.params(s)
    c9 = s["cell"][9]
    want = 1.0 / (
        1.0
        + p0["cell_hardware_q"]
        + c9["failures_per_bay"]
        * (p0["cell_reset_min"] + p0["break_reset_extra_min"])
        * 60.0
        / c9["cycle_s"]
    )
    check(
        p0["uptime"] is None
        and abs(site_model.cell_uptime(p0, c9) - want) < 1e-9
        and 0.0 < want < 1.0,
        "the cell's uptime 1 / (1 + q + stops a second x (reset + the breaks' minutes)): %.4f"
        % want,
    )
    check(
        abs(p0["cell_hardware_q"] - site_inputs.cell_hardware(ROOT)["q"]) < 1e-12
        and p0["cell_hardware_q"] > 0,
        "the hardware's downtime is the parts table's",
    )
    check(
        p0["rover_uptime"] == site_inputs.value(inp["site"]["operations"], "rover_uptime"),
        "the rovers have their own uptime",
    )
    fast = site_model.run(s, site_model.params(s, overrides={"cell_reset_min": 1.0}), 6)
    slow = site_model.run(s, site_model.params(s, overrides={"cell_reset_min": 10.0}), 6)
    check(
        fast["modules_per_day"] > a["modules_per_day"] > slow["modules_per_day"]
        and fast["uptime"] > a["uptime"] > slow["uptime"],
        "a shorter reset raises the figure: 1 / %g / 10 min: %.0f / %.0f / %.0f"
        % (
            p0["cell_reset_min"],
            fast["modules_per_day"],
            a["modules_per_day"],
            slow["modules_per_day"],
        ),
    )
    given = site_model.run(s, site_model.params(s, uptime=0.85), 6)
    check(
        abs(given["uptime"] - 0.85) < 1e-9
        and given["rover_uptime"] == 0.85
        and given["uptime_given"],
        "--uptime sets the cell's and each rover's uptime",
    )

    # Head on in an aisle: a conflict, cleared by waiting until the other has left.
    t = site_traffic.Traffic(1.0)
    w = ("A", 0, 0, 1)
    t.commit([site_traffic.Usage(w, 20.0, 80.0, 0.0, 60.0, 5.3, 1)])
    head_on = [site_traffic.Usage(w, 80.0, 20.0, 10.0, 70.0, 2.6, 2)]
    check(t.needed(head_on) > 0, "two rovers head on in an aisle conflict")
    behind = [site_traffic.Usage(w, 20.0, 80.0, 30.0, 90.0, 2.6, 2)]
    check(t.needed(behind) == 0, "a rover following 30 m behind does not")

    # The picture.
    svg = site_picture.svg(rec_a.splitlines())
    check(svg.startswith("<svg") and "Simulation, not a photograph" in svg, "the picture")

    films(inp, rec_a)
    crew_check(s, a, rec_a)
    stock_check(s)
    losses_check(inp)
    start_banks_check(inp)
    layout_check(inp)

    print("site_test: %s" % ("ok" if not failures else "%d failures" % len(failures)))
    return 1 if failures else 0


def stock_check(s):
    """Task 389: a cell window without a stock changes nothing; with a stock and the cell's own hours the
    site is built sooner, every module still placed once, the stock never over its limit, and the rovers
    lift no bay outside the placing window (the record's bay 'set' times are placing time)."""
    base, rec0 = record(s, None)
    w, rec1 = record(s, None, overrides={"cell_window_h": 15})
    strip = lambda rec: [x for x in rec.splitlines() if '"type":"header"' not in x]  # noqa: E731
    check(
        strip(rec0) == strip(rec1),
        "a cell window without a stock (stock_bays 0) leaves the record unchanged",
    )
    short = {"hours_a_day": 2.0}  # working days of 2 h: the small site takes several
    base, _ = record(s, None, overrides=short)
    st, _ = record(s, None, overrides=dict(short, cell_window_h=15, stock_bays=20))
    check(
        st["modules"] == base["modules"] and st["working_s"] < base["working_s"],
        "with a stock and 4 h of the cell's own hours the small site is built sooner (%.0f < %.0f s)"
        % (st["working_s"], base["working_s"]),
    )
    check(0 < st["stock_max"] <= 20, "the stock stays within its limit: %d of 20" % st["stock_max"])
    none, _ = record(
        s, None, overrides=dict(short, cell_window_h=15, stock_bays=20, cell_stand_share=0.0)
    )
    check(
        none["stock_max"] >= 0 and none["night_bays_max"] == 0,
        "no stand where it may work: no bay begun after hours",
    )


def layout_check(inp):
    """Task 482: the reference's corridors (task 479's widths): the cell never moved stands in the widest, which its
    door needs (19.8 m, task 479), every band is served from a corridor with lanes, the outer two serve none; the
    geometry states the widths; a moving cell's corridors are widened to the cell's; other band counts keep the roles."""
    ref = site_geometry.Site(inp["site"], inp["rover"]["bay_length"])
    j = site_model.never_station(ref)[1]
    check(
        ref.cws[j] == max(ref.cws) >= 19.8,
        "the cell stands in the widest corridor, %s m of %s" % (ref.cws[j], ref.cws),
    )
    served = {ref.corridor_of(b, ref.width / 2, j) for b in range(ref.bands)}
    check(
        all(ref.lane_offs[k] is not None for k in served) and not served & {0, ref.bands},
        "every band served from a corridor with lanes, the outer two from none: %s"
        % sorted(served),
    )
    g = ref.describe()
    check(
        g.get("corridor_widths_m") == ref.cws and len(g["lane_offsets_m"]) == ref.bands + 1,
        "the record states each corridor's width and its lanes' offset",
    )
    # Task 491: bands paired back to back, each band from the corridor the site file names (not the nearer end): a
    # corridor serving two bands at least the two-lane turn into both (19.48 m), one band the turn into one (15.03 m),
    # the corridors between pairs gaps without lanes; the file gives each corridor's basis; the record names them.
    lay = inp["site"]["layout"]
    bc = lay["band_corridors"]["value"]
    check(
        ref.serve == bc
        and [ref.corridor_of(b, 0.0, 0) for b in range(ref.bands)] == bc
        and g["band_corridors"] == bc,
        "each band from the corridor the site file names: %s" % bc,
    )
    for k in range(ref.bands + 1):
        n = bc.count(k)
        need = 19.48 if n == 2 else 15.03 if n == 1 else 0.0
        check(
            ref.cws[k] >= need and (n > 0 or ref.lane_offs[k] is None),
            "corridor %d serves %d bands at %s m (needs %s m)" % (k, n, ref.cws[k], need),
        )
    check(
        len(lay["corridor_widths_m"]["each"]) == ref.bands + 1,
        "the site file gives each corridor's width and basis",
    )
    check(
        sum(ref.cws) < 159.5 and site_model.never_station(ref)[1] == 5,
        "the paired corridors take %.1f m north to south (159.5 m before), the cell still in corridor 5"
        % sum(ref.cws),
    )
    # A road lane holds the edge aisle beside it over the bands it passes (task 491).
    k = 1
    x = ref.road_lane_x(k, "S")
    us = site_traffic.usages(
        ref, [(0.0, x, ref.band_y0(2) + 1.0), (60.0, x, ref.band_y0(1) - 1.0)], 5.0, "t"
    )
    beside = sorted(u.way for u in us if u.way[0] == "A")
    check(
        beside == [("A", k - 1, 1, ref.rows_per_block), ("A", k - 1, 2, ref.rows_per_block)],
        "a road lane beside two bands holds their edge aisles: %s" % beside,
    )
    mv = site_model.site_for(inp, moving=True)
    check(
        all(mv.cws[k] == max(ref.cws) for k in range(1, ref.bands + 1, 2)),
        "a moving cell's corridors at the cell's",
    )
    w = site_geometry.role_widths(ref.cws, 4)
    check(
        w == [ref.cws[0], max(ref.cws), ref.cws[1], ref.cws[-1]],
        "a site of three bands keeps the roles: %s" % w,
    )


def losses_check(inp):
    """Task 408: the mud days, the award's breaks and the first weeks, as the site file gives them."""
    ops = inp["site"]["operations"]
    p = site_model.params(inp)
    mud = ops["mud_days"]["value"]
    check(
        abs(p["hours_a_day"] - round(ops["hours_a_day"]["value"] * (1 - mud), 2)) < 1e-9
        and p["hours_weather"] == ops["hours_a_day"]["value"],
        "the hours worked are the weather's less the mud days: %.2f" % p["hours_a_day"],
    )
    b, rp = ops["breaks"], ops["breaks"]["reset_parts"]
    check(
        sum(b["minutes"]) == 50
        and abs(
            rp["attendant_try_min"]
            + rp["escalated_share"] * rp["escalation_min"]
            - ops["cell_reset_min"]["value"]
        )
        < 1e-9,
        "the breaks are 50 min a person; the reset's parts give cell_reset_min",
    )
    want = 50.0 / 660.0 * ((0.75 - 0.26 * 0.75) + 0.26 * (900 + 100 + 25 + 25) / 100.0)
    check(
        abs(p["break_reset_extra_min"] - want) < 1e-9,
        "covered breaks: each stop %.4f min longer (%.4f by hand)"
        % (p["break_reset_extra_min"], want),
    )
    c9 = inp["cell"][9]
    up_breaks = site_model.cell_uptime(p, c9)
    up_none = site_model.cell_uptime(
        site_model.params(inp, overrides={"break_reset_extra_min": 0.0}), c9
    )
    check(
        up_breaks < up_none,
        "covered breaks lower the cell's uptime: %.4f < %.4f" % (up_breaks, up_none),
    )
    u = site_model.params(inp, overrides={"break_cover": 0})
    lam = c9["failures_per_bay"] / c9["cycle_s"] * 60.0
    lost = sum(x - (1 - math.exp(-lam * x)) / lam for x in (30, 10, 5, 5)) / 660.0
    check(
        u["break_reset_extra_min"] == 0.0
        and abs(u["break_lost_share"] - lost) < 1e-12
        and abs(u["hours_a_day"] - round(ops["hours_a_day"]["value"] * (1 - mud) * (1 - lost), 2))
        < 1e-9
        and 0.025 < lost < 0.04,
        "uncovered breaks: the cell stands %.2f %% of the hours" % (100 * lost),
    )
    check(
        abs(site_model.ramp_days_lost(p) - 21 * 0.37 / 2) < 1e-9,
        "the first weeks lose 21 x 0.37 / 2 days",
    )
    none = site_model.params(
        inp, overrides={"mud_days": 0.0, "break_reset_extra_min": 0.0, "ramp_days": 0}
    )
    check(
        none["hours_a_day"] == ops["hours_a_day"]["value"]
        and site_model.ramp_days_lost(none) == 0.0,
        "without the three the model is as before task 408",
    )
    s = small(inp)
    pr = site_model.params(s, overrides={"hours_a_day": 2.0, "ramp_days": 21})
    res = site_model.run(s, pr, None)
    check(
        abs(
            res["days"]
            - res["working_s"] / (pr["hours_a_day"] * 3600.0)
            - site_model.ramp_days_lost(pr)
        )
        < 1e-9
        and abs(res["modules_per_day"] - res["rover_modules"] / res["days"]) < 1e-9,
        "the build's days are its working days plus the first weeks' loss, the figure over all of them",
    )


def start_banks_check(inp):
    """Task 481: each day file the start-month views bank (site_start_years.py, and start_month.csv from the same
    hours) holds over the model's years the hours a calendar day the model works, breaks counted as it counts them
    (covered: no hour lost, break_lost_share 0; were they taken out of the model's hours, so must they be from the
    day files'), within 1 %; the US case at its default window and the mud's mid rule, as site_start_years.py."""
    import site_case
    import site_start_years

    us_file = os.path.join("site", "sites", "fifth_standard.json")
    window = site_inputs.site(ROOT, us_file)["operations"]["hours_a_day"]["default_window"]
    us = site_inputs.read(ROOT, us_file, window)
    share = site_case.mud_table(os.path.join(ROOT, us_file[: -len(".json")] + ".weather.md"))[
        window
    ]["mid"][0]
    cases = (
        ("the reference", site_model.params(inp), site_start_years.DAY_HOURS),
        (
            "the US case",
            site_model.params(us, overrides={"mud_days": share}),
            site_start_years.site_day_hours(ROOT, us_file),
        ),
    )
    for name, p, day_file in cases:
        avg = site_start_years.year_average(
            site_start_years.day_hours(os.path.join(ROOT, day_file))
        )
        check(
            p["break_lost_share"] == 0.0 and abs(avg / p["hours_a_day"] - 1.0) < 0.01,
            "%s: %s averages %.3f h a calendar day, the model's %.2f h (breaks covered, none of its hours lost)"
            % (name, day_file, avg, p["hours_a_day"]),
        )


def films(inp, text):
    """The record's fields the films read, and the counters of the film's last frame."""
    lines = text.splitlines()
    head = json.loads(lines[0])
    summary = json.loads(lines[-1])
    check(head.get("commit") == inp["commit"], "the record names the tree's commit")
    check(head.get("case") == {}, "the reference case is said to be one: %s" % head.get("case"))
    days = [json.loads(x) for x in lines if '"type":"day"' in x]
    check(
        len(days) >= summary["days"] and [d["day"] for d in days] == list(range(len(days))),
        "a day line for every working day: %d for %.2f days" % (len(days), summary["days"]),
    )
    check(
        all(0.0 < d["sunrise_h"] < 12.0 < d["sunset_h"] < 24.0 for d in days),
        "sunrise before sunset",
    )
    H = summary["hours_a_day"] * 3600.0
    for t in (0.0, 100.0, H - 1.0, H, H + 5.0, 3 * H + 7.0):
        c = site_clock.clock_of(t, summary["hours_a_day"], 6.0)
        check(
            abs(site_clock.working_of(c, summary["hours_a_day"]) - t) < 1e-6,
            "the clock of %.0f s maps back" % t,
        )
    check(
        site_clock.label(0.0, 6.0) == (1, "06:00") and site_clock.label(86400.0 - 1.0, 6.0)[0] == 1,
        "day 1 starts at 06:00",
    )

    rec = site_film.Record(lines)
    drawn = []

    class Fonts:  # records what the frame writes instead of rasterising it (no ffmpeg here)
        def rows(self, ch, size, bold, fg, bg):
            return 1, []

    real = site_film.Canvas.text

    def text(canvas, x, y, s, size, *a, **kw):
        drawn.append(s)
        return real(canvas, x, y, s, size, *a, **kw)

    site_film.Canvas.text = text
    try:
        film = site_film.Film(rec, 320, 180, Fonts(), site_film.overview_box(rec))
        for c in site_film.clocks(0.0, rec.c_last, 5):
            drawn.clear()
            film.frame(c, 1e-4, 1.0)
    finally:
        site_film.Canvas.text = real
    # A palette (--palette) replaces colours the film has, each three bytes (NIGHT: three shares).
    for name, colours in site_film.PALETTES.items():
        for k, rgb in colours.items():
            top = 1.0 if k == "NIGHT" else 255
            check(
                hasattr(site_film, k) and len(rgb) == 3 and all(0 <= c <= top for c in rgb),
                "palette %s: %s is a colour of the film" % (name, k),
            )
    modules = sum(json.loads(x)["modules"] for x in lines if '"type":"bay"' in x)
    mw = modules * head["site"]["module_w"] / 1e6
    day = int(summary["working_s"] // H) + 1
    for want in (
        "{:,}".format(summary["modules"]),
        "%.1f of %.1f MWdc" % (mw, summary["site_mw"]),
        "%s bays of %s" % ("{:,}".format(summary["bays"]), "{:,}".format(summary["bays"])),
        "Day %d  " % day,
    ):
        check(
            modules == summary["modules"] and any(s.startswith(want) for s in drawn),
            "the last frame shows %r: %s" % (want, drawn),
        )
    got, totals = site_film.last_counters(rec, 1e-4)
    check(got == totals, "the last frame's counters %s are the record's totals %s" % (got, totals))


def crew_check(inp, res, rec):
    """Task 347: the crew by trade and its person-hours, against the record."""
    import math

    trades = site_crew.trades(inp)
    named = {t["trade"] for t in trades}
    for want in (
        "cell feeding",
        "cell supervision and recovery from faults",
        "rover fleet supervision",
        "pallet and feed delivery on site",
        "row-end bays (set by people, not the rovers)",
        "moving the cell",
    ):
        check(want in named, "the crew names the trade %r" % want)
    for t in trades:
        check(
            t["basis"] in ("ours", "published", "derived")
            and t["how"]
            and t["what"]
            and t["scales_with"] in ("shift", "fleet", "move")
            and t["part"] in ("system", "others")
            and t["low"] <= t["people"] <= t["high"],
            "trade %s: people, low <= people <= high, basis, scales" % t["id"],
        )
    summary = [json.loads(x) for x in rec.splitlines() if '"type":"summary"' in x][-1]
    check(res["moves"] > 0, "the crew's test case moves the cell")
    for case in site_crew.CASES:
        c = site_crew.crew(inp, res, case)
        shift_people = sum(r[4] for r in c["rows"] if r[3] != "move")
        check(
            c["shift"]["system"] + c["shift"]["others"] == c["shift"]["site"] == shift_people,
            "%s: the trades sum to the crew a shift (%d)" % (case, shift_people),
        )
        move = [t for t in trades if t["scales_with"] == "move"][0]
        n_move = site_crew.people(move, case)
        pay = site_crew.paid(inp, summary["hours_a_day"], summary["hours_weather"])
        check(
            abs(
                pay["paid_h_a_day"]
                - summary["hours_a_day"]
                - min(pay["stop_h"], pay["limit_h_a_day"])
                - pay["holiday_h"]
                - pay["mud_h"]
            )
            < 1e-9
            and pay["stop_h"] > 0
            and abs(pay["mud_h"] - (summary["hours_weather"] - summary["hours_a_day"])) < 1e-9,
            "%s: the shift crews are paid the weather's stop (task 371) and the mud days (task 408)"
            % case,
        )
        want = shift_people * summary["days"] * pay["paid_h_a_day"] + summary["moves"] * (
            n_move * summary["move_h"] + move["prep_person_hours"]
        )
        check(
            abs(c["person_hours"]["site"] - want) < 1e-6 * want,
            "%s: person-hours %.3f are the record's hours x the crews %.3f"
            % (case, c["person_hours"]["site"], want),
        )
        check(
            abs(c["per_day"]["site"] * summary["days"] - want) < 1e-6 * want,
            "%s: person-hours a day" % case,
        )
        from_rec = site_crew.crew(inp, summary, case)
        check(
            from_rec["mph"] == c["mph"],
            "%s: the same output per person from the record's summary" % case,
        )
        check(
            abs(c["mph"]["site"] * c["person_hours"]["site"] - summary["modules"])
            < 1e-6 * summary["modules"]
            and abs(c["mph"]["system"] * c["person_hours"]["system"] - summary["rover_modules"])
            < 1e-6 * summary["rover_modules"],
            "%s: modules a person-hour, the system's rover-set, the site's all" % case,
        )
    by = {t["id"]: t for t in trades}
    check(
        by["yard_hand"]["people"] >= math.ceil(res["yard_share"] - 1e-9),
        "the yard hands cover the yard's share",
    )
    check(
        by["delivery"]["people"]
        >= math.ceil(res["shuttle_share"] - 1e-9) + math.ceil(res["loader_share"] - 1e-9)
        and by["delivery"]["low"] >= math.ceil(res["shuttle_share"] + res["loader_share"] - 1e-9),
        "the delivery crew covers the shuttle's and the loader's shares",
    )
    check(res["crew_share"] <= 1.0, "one row-end crew keeps up")
    check(
        site_crew.people(by["fleet_supervisor"], fleet=20)
        == 2 * site_crew.people(by["fleet_supervisor"], fleet=10),
        "the fleet's supervision scales with the fleet",
    )
    lo, ref, hi = (site_crew.crew(inp, res, k)["mph"] for k in site_crew.CASES)
    check(
        lo["system"] > ref["system"] > hi["system"] and lo["site"] > ref["site"] > hi["site"],
        "the low crew gives more modules a person-hour, the high fewer",
    )
    text = "\n".join(site_crew.lines(inp, res))
    for want in (
        "people a shift",
        "person-hours a day",
        "modules a person-hour (simulated)",
        "(claimed",
    ):
        check(want in text, "site_run prints %r" % want)


if __name__ == "__main__":
    sys.exit(main())
