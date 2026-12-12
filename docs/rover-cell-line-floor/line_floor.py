#!/usr/bin/env python3
"""How fast a stop-and-go line of fixed stations could build bays (task 281).

    python3 -I docs/rover-cell-line-floor/line_floor.py            # the README's tables
    python3 -I docs/rover-cell-line-floor/line_floor.py --params   # every parameter, value, source
    python3 -I docs/rover-cell-line-floor/line_floor.py --svg F    # the sketch to scale (line.svg)
    python3 -I docs/rover-cell-line-floor/line_floor.py --trace L  # arrangement L's stops, one bay of 9

Standard library only. A rover holds the tube and indexes it past fixed stations; each stop
the rail station places, holds and straps rails and the module station sets modules, held
while four blind rivets are set at once from below. Rovers follow each other back to back.
The model is an event schedule, not a bound: each stop starts after the rover's index, each
task at a station's position waits for that position and for one of its arms, and an arm
spends its off-tube time (to the feed, take, back) between two tasks. The next rover moves
up as soon as its tube stays tube_gap_m behind the leader's. Counted as the scorecard counts
(layout/scorecard_mix.cc): cycle_s = three bays of one size back to back, first tube_in start
to last bay_out end, / 3; s_per_module = (cycle_s at 8 + cycle_s at 9) / 17.
"""

import math
import sys

# ---------------------------------------------------------------------------------------------
# Parameters: name -> value, floor value (process and motion floors only), source, why.
# A source starts with published, derived (the arithmetic follows) or ours.
P = {}


def par(name, value, source, floor=None):
    assert source.split()[0].rstrip(":") in ("published", "derived", "ours"), name
    P[name] = {"value": value, "floor": value if floor is None else floor, "source": source}


# Geometry (library/parts.md, rover.md)
par("pitch_m", 1.144, "derived: module 1.134 m wide (published) + 0.010 m gap (ours), parts.md")
par(
    "rail_end_m",
    0.160,
    "derived: rails at Y = 0.160 + 1.144 k on 10.616 / 9.472 m tubes: 0.160 m from each end at 9 and at 8 (parts.md)",
)
par(
    "tube_gap_m",
    0.462,
    "derived: run 139 (quoted by the task): the follower's tube 0.462 m behind the leader's",
)
par("cell_reference_s", 41.38, "derived: v45 rover_cell_v16_legs, scorecard s_per_module (planned)")
# The rover's index (rover-speed.md, rover.md, run 139)
par(
    "rover_accel",
    2.0,
    "derived: run 099, a stop inside a 4 m safety-scanner field (rover-speed.md)",
)
par("rover_speed", 3.0, "derived: run 099, laden on the cell floor (rover-speed.md)")
par(
    "index_settle_sense_s",
    1.487,
    "ours: run 139's expected index 3.0 s less its drive 1.513 s "
    "(settling of the ~3 Hz along mode 0.5-3.2 s by tyre stiffness, ~1.19 s taken, plus "
    "re-sensing 0.3 s); the floor has none",
    floor=0.0,
)
par(
    "tube_in_s",
    3.416667,
    "derived: v45 plan, 5.75 m from the feeder at 3.0 m/s, 2.0 m/s^2: 5.75/3 + 3/2",
)
par("align_s", 5.0, "ours: the cell's align_s (layout/layout_rover.cc), the first rover's clamp")
par("bay_out_s", 3.416667, "derived: v45 plan's bay_out, as tube_in")
# Rail station: one tab-located rail a position, held from above, strap bolt from below
par("rail_take_s", 2.0, "ours: the cell's process_s rail_take")
par("rail_set_s", 3.0, "ours: the cell's process_s rail_set (tab into the hole)")
par(
    "strap_bolt_s",
    6.0,
    "ours: the cell's process_s strap_bolt; rundown alone 1.0-1.3 s derived "
    "from Atlas Copco QST34 (mechanisms-and-fastening.md)",
)
par("holder_s", 0.3, "ours: a pneumatic hold-down from above, to engage (and again to release)")
par("rail_approach_s", 0.367, "derived: v45 plan, mean of 30 rail_set approaches (0.20 m leg)")
par("rail_retreat_s", 0.257, "derived: v45 plan, mean of 30 rail_set retreats (0.15 m)")
par("rail_take_approach_s", 0.398, "derived: v45 plan, mean of 30 rail_take approaches")
par("rail_take_retreat_s", 0.503, "derived: v45 plan, mean of 30 rail_take retreats")
par(
    "rail_move_to_set_s",
    3.591,
    "derived: v45 plan, 30 KR 210 moves rack -> rail_set: mean 3.591, "
    "min 2.792 (floor); a small fixed arm with a magazine beside it is not credited",
    floor=2.792,
)
par(
    "rail_move_to_take_s",
    3.263,
    "derived: v45 plan, 21 moves rail_set -> rack: mean 3.263, min 2.800 (floor)",
    floor=2.800,
)
par("bolt_approach_s", 0.334, "derived: v45 plan, bolt_arm's 30 strap_bolt approaches (0.10 m)")
par("bolt_retreat_s", 0.319, "derived: v45 plan, bolt_arm's 30 strap_bolt retreats (0.10 m)")
# Module station: a fixed KR 210 sets the module, held while two 2-head units rivet from below
par("module_take_s", 2.0, "ours: the cell's process_s module_take")
par(
    "module_set_s",
    3.0,
    "ours: the cell's process_s module_set; here it also brings the module "
    "within the rivet noses' capture (no separate locate)",
)
par(
    "rivet_s",
    3.0,
    "ours: the task's range 1.5-6 s for feed, engage, set, retract at four heads "
    "at once; nearest published, a fed blind fastener 2.1 s (US 5,400,942)",
)
par(
    "heads_clear_s",
    0.265,
    "derived: heads drop 0.14 m out of the rail's hat (web 0.08 + foot "
    "0.01 + C16 0.05, ours) on a Gudel FP-5 Z axis 1.67 m/s, 8 m/s^2 (published): 2 sqrt(0.14/8)",
)
par("module_approach_s", 0.316, "derived: v45 plan, mean of 27 module_set approaches (0.15 m)")
par("module_retreat_s", 0.251, "derived: v45 plan, mean of 27 module_set retreats (0.15 m)")
par("module_take_approach_s", 0.316, "derived: v45 plan, mean of 27 module_take approaches")
par("module_take_retreat_s", 0.890, "derived: v45 plan, mean of 27 module_take retreats (0.40 m)")
par(
    "module_move_to_set_s",
    4.596,
    "derived: v45 plan, 27 KR 210 moves pallet -> module_set with "
    "the module (stock to bay 3.70 m): mean 4.596, min 3.431 (floor)",
    floor=3.431,
)
par(
    "module_move_to_take_s",
    4.349,
    "derived: v45 plan, 18 moves module_set -> pallet: mean 4.349, min 3.585 (floor)",
    floor=3.585,
)
# Rovers away from the line (R5; reported, not scored)
par("field_speed", 1.0, "derived: run 099, laden in the field, a 50 mm step (rover-speed.md)")
par("field_accel", 1.0, "derived: run 099 (rover-speed.md)")
par("return_speed", 1.0, "ours: empty back at the laden field speed (the step binds the wheels)")
par(
    "field_place_s",
    12.501,
    "derived: Program 3's placed_s since 253-r2, entry included (placement.md)",
)
par("field_exit_s", 7.16, "derived: runs 161/162, exit at 30 deg/s steering (rover.md)")
par("feeder_s", 20.0, "ours: a bare tube onto the cradles, clamp and check at the feeder")


def v(name, mode):
    return P[name]["floor" if mode == "floor" else "value"]


def drive_s(d, vmax, a):
    """Rest to rest, bang-bang or trapezoid."""
    return 2.0 * math.sqrt(d / a) if d <= vmax * vmax / a else d / vmax + vmax / a


def index_s(k, mode):
    return drive_s(k * v("pitch_m", mode), v("rover_speed", mode), v("rover_accel", mode)) + v(
        "index_settle_sense_s", mode
    )


# ---------------------------------------------------------------------------------------------
# Arrangements. k: pitches an index (rails and modules a stop). rail: 'full' (place, hold and
# strap at one position) or 'split' (placed at U one stop, held and strapped at D the next).
# Pools: (positions served, arms). Positions: rail j at offset -j pitches from the rail
# station, module j at +1.5 + j (the first place whose rails were strapped at an earlier stop).
ARR = [
    {
        "id": "A",
        "k": 1,
        "rail": "full",
        "rail_pools": [((0,), 1)],
        "mod_pools": [((0,), 1)],
        "what": "one fixed module arm; one rail a stop; index one pitch",
    },
    {
        "id": "B",
        "k": 1,
        "rail": "full",
        "rail_pools": [((0,), 1)],
        "mod_pools": [((0,), 2)],
        "what": "two module arms alternating at one place; one rail a stop; one pitch",
    },
    {
        "id": "C",
        "k": 1,
        "rail": "full",
        "rail_pools": [((0,), 2)],
        "mod_pools": [((0,), 2)],
        "what": "as B with two rail arms alternating at one rail place",
    },
    {
        "id": "D",
        "k": 1,
        "rail": "split",
        "rail_pools": [((0,), 2)],
        "mod_pools": [((0,), 2)],
        "what": "as C, rail set at one stop, held and strapped at the next (two rail places)",
    },
    {
        "id": "E",
        "k": 2,
        "rail": "full",
        "rail_pools": [((0,), 1), ((1,), 1)],
        "mod_pools": [((0, 1), 1)],
        "what": "two rails a stop, one module arm for two module places; index two pitches",
    },
    {
        "id": "F",
        "k": 2,
        "rail": "full",
        "rail_pools": [((0,), 1), ((1,), 1)],
        "mod_pools": [((0,), 1), ((1,), 1)],
        "what": "two rails and two modules a stop, one arm a module place; two pitches",
    },
    {
        "id": "H",
        "k": 2,
        "rail": "full",
        "rail_pools": [((0,), 1), ((1,), 1)],
        "mod_pools": [((0, 1), 2)],
        "what": "as F, each of the two module arms reaching both module places",
    },
    {
        "id": "G",
        "k": 2,
        "rail": "full",
        "rail_pools": [((0,), 1), ((1,), 1)],
        "mod_pools": [((0,), 2), ((1,), 2)],
        "what": "as F with two module arms alternating at each place (four KR 210)",
    },
]
RECOMMENDED = "F"


def stops_of(arr, modules):
    """[(stop, offset in pitches, [(kind, position, part)])] for one bay."""
    k, rails = arr["k"], modules + 1
    out = []
    s = -1 if arr["rail"] == "split" else 0
    while True:
        tasks = []
        if arr["rail"] == "split":
            if s + 1 < rails:
                tasks.append(("rail_place", 0, s + 1))
            if 0 <= s < rails:
                tasks.append(("rail_strap", 0, s))
        else:
            for j in range(k):
                if k * s + j < rails:
                    tasks.append(("rail", j, k * s + j))
        for j in range(k):  # module m's centre at (k s - m - 0.5) pitches = 1.5 + j
            m = k * s - 2 - j
            if 0 <= m < modules:
                tasks.append(("module", j, m))
        if not tasks and s > 0:
            return out
        out.append((s, k * s, tasks))
        s += 1


def task_times(kind, mode, over):
    """(position occupied, arm occupied, arm off-tube before its next task, arm first fetch)."""

    def g(n):
        return over.get(n, v(n, mode))

    if kind == "rail":
        set_ = g("rail_approach_s") + g("rail_set_s") + g("holder_s")
        pos = (
            set_
            + max(g("rail_retreat_s"), g("bolt_approach_s"))
            + g("strap_bolt_s")
            + g("bolt_retreat_s")
            + g("holder_s")
        )
        arm = set_ + g("rail_retreat_s")
    elif kind == "rail_place":
        pos = arm = g("rail_approach_s") + g("rail_set_s") + g("rail_retreat_s")
    elif kind == "rail_strap":
        return (
            g("holder_s")
            + g("bolt_approach_s")
            + g("strap_bolt_s")
            + g("bolt_retreat_s")
            + g("holder_s"),
            0.0,
            0.0,
            0.0,
        )
    else:
        work = g("module_approach_s") + g("module_set_s") + g("rivet_s")
        pos = work + max(g("module_retreat_s"), g("heads_clear_s"))
        arm = work + g("module_retreat_s")
    if kind == "module":
        fetch = (
            g("module_take_approach_s")
            + g("module_take_s")
            + g("module_take_retreat_s")
            + g("module_move_to_set_s")
        )
        back = g("module_move_to_take_s")
    else:
        fetch = (
            g("rail_take_approach_s")
            + g("rail_take_s")
            + g("rail_take_retreat_s")
            + g("rail_move_to_set_s")
        )
        back = g("rail_move_to_take_s")
    return (pos, arm, back + fetch, fetch)


def simulate(arr, sizes, mode="expected", over=None, trace=None):
    """Bays of the given sizes on back-to-back rovers. Returns a dict of times."""
    over = over or {}
    p, end, gap = v("pitch_m", mode), v("rail_end_m", mode), v("tube_gap_m", mode)
    idx = over.get("index_k", None)
    ind = idx(arr["k"]) if idx else index_s(arr["k"], mode)
    pos_free, busy = {}, {}
    pools = {}
    for station, key in (("rail", "rail_pools"), ("module", "mod_pools")):
        for positions, n in arr[key]:
            fetch = task_times(
                "module"
                if station == "module"
                else ("rail_place" if arr["rail"] == "split" else "rail"),
                mode,
                over,
            )[3]
            pools[(station, positions)] = [fetch] * n
    leader = None  # (modules, [(offset, move start, stop end)], exit start)
    bays = []
    for b, modules in enumerate(sizes):
        stops = stops_of(arr, modules)
        prev_end, rec = None, []
        for si, (s, off, tasks) in enumerate(stops):
            start = prev_end if prev_end is not None else 0.0
            if leader is not None:  # move only once the leader's tube stays gap ahead
                lm, lstops, lexit = leader
                lead_end = off * p + end
                t_ok = lexit
                for loff, lstart, _ in lstops:
                    if (loff - lm) * p - end - lead_end >= gap - 1e-9:
                        t_ok = lstart
                        break
                start = max(start, t_ok)
            if b == 0 and si == 0:
                arrive = v("tube_in_s", mode) + v("align_s", mode)
                start = 0.0
            else:
                arrive = start + ind
            stop_end = arrive
            for kind, j, part in tasks:
                station = "module" if kind == "module" else "rail"
                pos_key = (kind if kind.startswith("rail_") else station, j)
                pos, arm, offt, _ = task_times(kind, mode, over)
                t0 = max(arrive, pos_free.get(pos_key, 0.0))
                pool = None
                if arm > 0:
                    for (st, positions), free in pools.items():
                        if st == station and j in positions:
                            pool = free
                    a = min(range(len(pool)), key=lambda i: pool[i])
                    t0 = max(t0, pool[a])
                    pool[a] = t0 + arm + offt
                    busy.setdefault(("arm", station, id(pool), a), []).append((t0, t0 + arm + offt))
                pos_free[pos_key] = t0 + pos
                busy.setdefault(("pos",) + pos_key, []).append((arrive - ind, t0 + pos))
                stop_end = max(stop_end, t0 + pos)
                if trace is not None:
                    trace.append(
                        (b, s, kind, j, part, round(arrive, 3), round(t0, 3), round(t0 + pos, 3))
                    )
            rec.append((off, start, stop_end))
            prev_end = stop_end
        out_end = prev_end + v("bay_out_s", mode)
        bays.append(
            {"modules": modules, "first_move": rec[0][1], "last_end": prev_end, "out_end": out_end}
        )
        leader = (modules, rec, prev_end)
    return {"span": bays[-1]["out_end"], "bays": bays, "busy": busy}


def utilisation(res):
    """Share of the steady bay (bay 1's bay_out end to bay 2's) each resource is busy."""
    b = res["bays"]
    w0, w1 = b[1]["out_end"], b[2]["out_end"]
    out = []
    for key, iv in res["busy"].items():
        t = sum(max(0.0, min(e, w1) - max(s, w0)) for s, e in iv)
        out.append((t / (w1 - w0), key))
    return sorted(out, reverse=True)


def name_of(key, arr):
    if key[0] == "pos":
        what = {
            "rail": "rail place",
            "module": "module place",
            "rail_place": "rail set place",
            "rail_strap": "rail strap place",
        }[key[1]]
        return what + (" %d" % key[2] if arr["k"] == 2 else "")
    return "module arm" if key[1] == "module" else "rail arm"


def figure(arr, mode="expected", over=None):
    c9 = simulate(arr, [9, 9, 9], mode, over)
    c8 = simulate(arr, [8, 8, 8], mode, over)
    cyc9, cyc8 = c9["span"] / 3, c8["span"] / 3
    return {"spm": (cyc9 + cyc8) / 17, "cyc9": cyc9, "cyc8": cyc8, "r9": c9, "r8": c8}


def binds(arr, mode="expected", over=None):
    u = utilisation(simulate(arr, [9, 9, 9], mode, over))
    seen, out = set(), []
    for share, key in u:
        n = name_of(key, arr)
        if n in seen:
            continue
        seen.add(n)
        out.append("%s %.0f%%" % (n, 100 * share))
        if len(out) == 2:
            break
    return ", ".join(out)


def find_ab(arr, field, lo, hi, target):
    """The value of a parameter (or index) at which the figure reaches target."""
    for _ in range(60):
        mid = (lo + hi) / 2
        if figure(arr, over=field(mid))["spm"] < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def index_over(x):
    """Index at x s a pitch: settling and sensing x - drive(1 pitch); k pitches add the drive."""
    d1 = drive_s(v("pitch_m", ""), v("rover_speed", ""), v("rover_accel", ""))
    return {
        "index_k": lambda k: (
            x + drive_s(k * v("pitch_m", ""), v("rover_speed", ""), v("rover_accel", "")) - d1
        )
    }


def rovers(arr, d):
    r = simulate(arr, [9, 9, 9])
    b = r["bays"]
    interval = b[2]["out_end"] - b[1]["out_end"]
    in_line = b[1]["out_end"] - b[1]["first_move"]
    away = (
        drive_s(d, v("field_speed", ""), v("field_accel", ""))
        + v("field_place_s", "")
        + v("field_exit_s", "")
        + drive_s(d, v("return_speed", ""), v("field_accel", ""))
        + v("feeder_s", "")
        + v("tube_in_s", "")
        + v("align_s", "")
    )
    return interval, in_line, away, math.ceil((in_line + away) / interval)


# ---------------------------------------------------------------------------------------------
def tables():
    ref = v("cell_reference_s", "")
    print("## R2: arrangements (s a module over the mix; 3 bays of 8 and 3 of 9)\n")
    print(
        "| id | arrangement | floor | expected | at 9 / at 8 (cycle_s) | x faster than v45 "
        "| binds (share of the steady bay at 9 busy; a place counts its index) |"
    )
    print("|---|---|---|---|---|---|---|")
    for a in ARR:
        f, e = figure(a, "floor"), figure(a)
        print(
            "| %s%s | %s | %.2f | **%.2f** | %.1f / %.1f | %.2f | %s |"
            % (
                a["id"],
                " (rec.)" if a["id"] == RECOMMENDED else "",
                a["what"],
                f["spm"],
                e["spm"],
                e["cyc9"],
                e["cyc8"],
                ref / e["spm"],
                binds(a),
            )
        )
    rec = [a for a in ARR if a["id"] == RECOMMENDED][0]
    base = figure(rec)["spm"]
    six = simulate(rec, [9, 9, 9, 8, 8, 8])["span"] / 51
    print(
        "\n%s's six bays back to back (9, 9, 9, 8, 8, 8; as s_per_module_six): %.2f s a module."
        % (RECOMMENDED, six)
    )
    print(
        "\nIndex a stop (expected): one pitch %.3f s, two pitches %.3f s; floors %.3f / %.3f s."
        % (index_s(1, ""), index_s(2, ""), index_s(1, "floor"), index_s(2, "floor"))
    )
    print(
        "\n## R3: sensitivities of %s (expected %.2f s a module; one value changed at a time)\n"
        % (RECOMMENDED, base)
    )
    print("| parameter | value | s a module | change | cycle_s at 9 / at 8 |")
    print("|---|---|---|---|---|")
    rows = (
        [("rivet_s", x, {"rivet_s": x}) for x in (1.5, 3.0, 6.0)]
        + [("index (s a one-pitch stop)", x, index_over(x)) for x in (2.0, 3.0, 4.5)]
        + [("strap_bolt_s", x, {"strap_bolt_s": x}) for x in (1.3, 6.0)]
    )
    for name, x, over in rows:
        e = figure(rec, over=over)
        print(
            "| %s | %.1f | %.2f | %+.2f | %.1f / %.1f |"
            % (name, x, e["spm"], e["spm"] - base, e["cyc9"], e["cyc8"])
        )
    print("\nThe same for every arrangement (expected, s a module):\n")
    print(
        "| id | rivet 1.5 | rivet 3 | rivet 6 | index 2 | index 3 | index 4.5 | strap 1.3 | strap 6 |"
    )
    print("|---|---|---|---|---|---|---|---|---|")
    for a in ARR:
        cells = ["%.2f" % figure(a, over=o)["spm"] for _, _, o in rows]
        print("| %s | %s |" % (a["id"], " | ".join(cells)))
    print("\n## R7: where %s stops beating v45's %.2f s a module\n" % (RECOMMENDED, ref))
    rv = find_ab(rec, lambda x: {"rivet_s": x}, 0.0, 400.0, ref)
    iv = find_ab(rec, index_over, 0.0, 400.0, ref)
    print("- rivet set (four heads at once): **%.1f s** (index 3 s, strap 6 s)" % rv)
    print("- index (a one-pitch stop, drive + settle + sense): **%.1f s** (rivet 3 s)" % iv)
    print("\n## R5: rovers back to back (%s at 9; reported, not scored)\n" % RECOMMENDED)
    print(
        "| field distance | bay interval | in the line | away (field, back, feeder, in) | rovers |"
    )
    print("|---|---|---|---|---|")
    for d in (0.0, 50.0, 200.0):
        interval, in_line, away, n = rovers(rec, d)
        print("| %.0f m | %.1f s | %.1f s | %.1f s | %d |" % (d, interval, in_line, away, n))


def params():
    print("| parameter | value | floor | source |")
    print("|---|---|---|---|")
    for n, q in P.items():
        fl = "" if q["floor"] == q["value"] else "%g" % q["floor"]
        print("| `%s` | %g | %s | %s |" % (n, q["value"], fl, q["source"]))


def trace(arr_id):
    arr = [a for a in ARR if a["id"] == arr_id][0]
    t = []
    simulate(arr, [9, 9, 9], trace=t)
    print("bay stop kind position part arrive start end")
    for row in t:
        print(*row)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--params"]:
        params()
    elif args[:1] == ["--svg"] and len(args) == 2:
        import os

        sys.dont_write_bytecode = True
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sketch

        sketch.write(args[1], P)
    elif args[:1] == ["--trace"] and len(args) == 2:
        trace(args[1])
    elif not args:
        tables()
    else:
        sys.exit(__doc__)
