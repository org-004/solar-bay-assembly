#!/usr/bin/env python3
"""Task 413: which short tilt-bed truck carries one 20 ft platform, and what a platform may weigh on it.

Every input below is a (value, basis, source) triple: basis is "pub" (a maker's, regulator's or
dealer's published figure, source key in SOURCES), "der" (derived here from published figures by
the stated rule) or "ours" (assumed, with the reason). The arithmetic is plain statics: each
vehicle is a beam on its axles, every mass at its stated position; an axle group's load comes from
moments about the other support. Limits are the federal ones without a permit (23 CFR 658.17: 20,000
lb a single axle, 34,000 lb a tandem, the bridge formula, 80,000 lb gross) and the maker's ratings.

  python3 docs/transport/two-trucks/two_trucks.py            # the tables of README.md
  python3 docs/transport/two-trucks/two_trucks.py --check    # exit 1 if README.md's tables differ
"""

import math
import os
import sys

LB = 0.45359237  # kg a lb
IN = 0.0254  # m an inch
G_STOWED = {
    "a": 2.8736,
    "b": 1.7449,
}  # der: stowed top above the skid underside, docs/transport/transport.json (v55, line N)
HEIGHT_LIMIT_M = 4.1148  # pub FHWA: 13 ft 6 in (no federal limit; most states)
RECOMMENDED_GATE_KG = (
    10700.0  # R3: RB26's 10,768 kg rounded down; holds on every 26-30 ft tandem LCG rollback
)
GATE_KG = 13608.0  # the directive's gate, 30,000 lb (bay/flat_rack.h kTransitMassLimitKg)
SKID_L_IN = 6.058 / IN  # der: the 20 ft skid (vehicles.json skid.length_m), 238.5 in
SKID_W_IN = 2.438 / IN  # der: 96.0 in

# ---------------------------------------------------------------- shared inputs
CHASSIS_LB = (
    18700,
    "pub",
    "CTOS-T880",
)  # 6x4 day cab bare weight, dealer listing (Kenworth T880, 46k rear)
CHASSIS_FRONT_SHARE = (
    0.60,
    "ours",
    "",
)  # a day-cab 6x4 bobtail weighs ~60 % on its steer axle; swept +-0.05
CAB_BACK_IN = (
    86.0,
    "der",
    "KW-T880S",
)  # front axle to back of cab: BBC 114 in less the 28 in bumper setting (T880S, pub)
HEADBOARD_GAP_IN = (6.0, "ours", "")  # back of cab to the deck's front
TANDEM_SPREAD_IN = (52.0, "ours", "")  # drive tandem axle spacing, common 52-54 in
FLUIDS_LB = (910, "ours", "")  # 100 gal diesel 710 lb under the cab + driver 200 lb
FLUIDS_X_IN = 40.0  # ours: just behind the front axle
PLATFORM_CG = (0.0, "ours", "")  # platform centre of mass at the skid's middle; swept +-0.5 m
STEER_LIMIT_LB = 20000  # pub CFR: single axle (and the 20k front GAWR, LISTING-567)
TANDEM_LIMIT_LB = 34000  # pub CFR
GROSS_CAP_LB = 80000  # pub CFR


def bridge(n, l_ft):
    """FHWA bridge formula W = 500 (L N / (N-1) + 12 N + 36), rounded down to 500 lb as the tables print."""
    w = 500.0 * (l_ft * n / (n - 1) + 12 * n + 36)
    return min(GROSS_CAP_LB, math.floor(w / 500.0) * 500.0)


def v(x):
    return x[0] if isinstance(x, tuple) else x


# ---------------------------------------------------------------- the units of R1
UNITS = [
    {
        "id": "RB26",
        "kind": "industrial rollback (tilt-and-slide carrier), tandem 6x4",
        "name": "Miller Industries Century/Vulcan 30 Series LCG (super single), 26 ft, on a 6x4 Class 8 chassis",
        "deck_ft": (26, "pub", "MILLER-LCG"),
        "ca_in": (174, "pub", "MILLER-LCG"),
        "rating_lb": (30000, "pub", "MILLER-LCG"),
        "gvwr_lb": (60000, "pub", "MILLER-LCG"),
        "body_lb": (7360, "pub", "LANDOLL-HDI"),
        "deck_h_in": (41 + 6.25, "pub", "MILLER-LCG"),
        "angle_deg": (11.0, "pub", "MILLER-LCG"),
        "winch_lb": (30000, "pub", "MILLER-LCG"),
        "width_in": (102, "pub", "MILLER-LCG"),
        "axles": "tandem",
        "rent": "with driver from heavy-haul towers; bare: COUNTBRICKS",
    },
    {
        "id": "RB30",
        "kind": "industrial rollback, tandem 6x4, longest deck",
        "name": "Miller Industries 30 Series LCG (super single), 30 ft, on a 6x4 Class 8 chassis",
        "deck_ft": (30, "pub", "MILLER-LCG"),
        "ca_in": (206, "pub", "MILLER-LCG"),
        "rating_lb": (30000, "pub", "MILLER-LCG"),
        "gvwr_lb": (60000, "pub", "MILLER-LCG"),
        "body_lb": (7700, "ours", "LANDOLL-HDI"),
        "deck_h_in": (41 + 6.25, "pub", "MILLER-LCG"),
        "angle_deg": (11.0, "pub", "MILLER-LCG"),
        "winch_lb": (30000, "pub", "MILLER-LCG"),
        "width_in": (102, "pub", "MILLER-LCG"),
        "axles": "tandem",
        "rent": "as RB26",
    },
    {
        "id": "JD28",
        "kind": "industrial rollback, tandem 6x4, conventional subframe",
        "name": "Jerr-Dan 15-Ton LP industrial carrier, 28 ft, on a Peterbilt 567 6x4 (60,000 GVWR, 20k/40k)",
        "deck_ft": (28, "pub", "JD-15T"),
        "ca_in": (190, "der", "JD-15T"),
        "rating_lb": (30000, "pub", "JD-15T"),
        "gvwr_lb": (60000, "pub", "LISTING-567"),
        "body_lb": (7520, "pub", "LANDOLL-HDI"),
        "deck_h_in": (41 + 6.25 + 7.0, "der", "MILLER-LCG"),
        "angle_deg": (None, "n/p", "JD-15T"),
        "winch_lb": (20000, "pub", "JD-15T"),
        "width_in": (102, "pub", "JD-15T"),
        "axles": "tandem",
        "rent": "as RB26",
    },
    {
        "id": "LD26",
        "kind": "industrial rollback, tandem 6x4, conventional subframe",
        "name": "Landoll Loadoll III HDI30-26, 26 ft, on a 6x4 Class 8 chassis",
        "deck_ft": (26, "pub", "LANDOLL-HDI"),
        "ca_in": (172, "pub", "LANDOLL-HDI"),
        "rating_lb": (30000, "pub", "LANDOLL-HDI"),
        "gvwr_lb": (60000, "ours", ""),
        "body_lb": (7360, "pub", "LANDOLL-HDI"),
        "deck_h_in": (41 + 6.25 + 7.0, "der", "MILLER-LCG"),
        "angle_deg": (None, "n/p", "LANDOLL-HDI"),
        "winch_lb": (None, "n/p", "LANDOLL-HDI"),
        "width_in": (102, "pub", "LANDOLL-HDI"),
        "axles": "tandem",
        "rent": "as RB26",
    },
    {
        "id": "RBP30",
        "kind": "industrial rollback, 6x4 + lift (pusher) axle",
        "name": "Miller Industries 40 Series LCG, 30 ft, 40,000 lb deck, on a 6x4 chassis with a 13,500 lb pusher",
        "deck_ft": (30, "pub", "MILLER-LCG"),
        "ca_in": (206, "pub", "MILLER-LCG"),
        "rating_lb": (40000, "pub", "MILLER-LCG"),
        "gvwr_lb": (80000, "pub", "MILLER-LCG"),
        "body_lb": (8800, "ours", "LANDOLL-HDI"),
        "deck_h_in": (41 + 6.25, "pub", "MILLER-LCG"),
        "angle_deg": (11.0, "pub", "MILLER-LCG"),
        "winch_lb": (30000, "pub", "MILLER-LCG"),
        "width_in": (102, "pub", "MILLER-LCG"),
        "axles": "pusher",
        "rent": "rare; dealer stock (ZIPS-IND)",
    },
    {
        "id": "HL22",
        "kind": "hooklift, tandem 6x4",
        "name": "Hiab Multilift Ultima 21S-6100 hooklift (50,000 lb), 20-22 ft body, on a 6x4 Class 8 chassis",
        "deck_ft": (22, "pub", "HIAB-ULT"),
        "ca_in": (160, "ours", "HIAB-ULT"),
        "rating_lb": (50000, "pub", "HIAB-ULT"),
        "gvwr_lb": (60000, "pub", "HIAB-ULT"),
        "body_lb": (5620, "pub", "HIAB-ULT"),
        "deck_h_in": (41 + 9.8, "der", "HIAB-ULT"),
        "angle_deg": (None, "n/a", "HIAB-ULT"),
        "winch_lb": (None, "n/a", "HIAB-ULT"),
        "width_in": (102, "ours", ""),
        "axles": "tandem",
        "rent": "CTOS-HOOK (quote)",
        "subframe_lb": (1500, "ours", ""),
        "deck_front_in": 30.0,
    },
    {
        "id": "TT24",
        "kind": "tag-and-tilt trailer behind a tandem straight truck (pintle)",
        "name": "Load King LK-20TT 20-ton tag-and-tilt trailer, 24 ft deck, behind a 6x4 truck",
        "deck_ft": (24, "pub", "LK-20TT"),
        "ca_in": (None, "", ""),
        "rating_lb": (40000, "pub", "LK-20TT"),
        "gvwr_lb": (47350, "pub", "LK-20T"),
        "body_lb": (8850, "der", "LK-20T"),
        "deck_h_in": (37, "pub", "LK-20TT"),
        "angle_deg": (None, "n/p", "LK-20TT"),
        "winch_lb": (None, "none listed", "LK-20TT"),
        "width_in": (102, "pub", "LK-20TT"),
        "axles": "trailer",
        "rent": "CTOS-TRL (Load King is CTOS's brand)",
    },
    {
        "id": "L440",
        "kind": "reference: 53 ft traveling-axle tilt trailer + tractor (what the owner ruled out)",
        "name": "Landoll 440B-53 behind a 6x4 day cab",
        "deck_ft": (518 / 12.0, "pub", "LAND440"),
        "ca_in": (None, "", ""),
        "rating_lb": (80000, "pub", "LAND440"),
        "gvwr_lb": (80000, "pub", "CFR"),
        "body_lb": (19610, "pub", "LAND440"),
        "deck_h_in": (37, "pub", "LAND440"),
        "angle_deg": (6.5, "pub", "LAND440"),
        "winch_lb": (20000, "pub", "LAND440"),
        "width_in": (102, "pub", "LAND440"),
        "axles": "semi",
        "rent": "trailer: HALE/LTC (quote); tractor: PENSKE",
    },
]


def rollback(u, cg_shift_in=0.0, front_share=None, extra_tare_lb=0.0, offset_in=0.0):
    """Masses and axles of a straight truck carrying the platform on its body; returns the most platform
    it carries legally and every constraint's own maximum."""
    fs = v(CHASSIS_FRONT_SHARE) if front_share is None else front_share
    c0 = v(CAB_BACK_IN)
    wb = c0 + v(u["ca_in"])  # front axle to the drive tandem's centre
    deck_front = c0 + v(HEADBOARD_GAP_IN) if "deck_front_in" not in u else c0 + u["deck_front_in"]
    deck_len = v(u["deck_ft"]) * 12.0
    tare = [
        (v(CHASSIS_LB) + extra_tare_lb, (1 - fs) * wb),
        (v(u["body_lb"]), deck_front + deck_len / 2.0),
        (v(FLUIDS_LB), FLUIDS_X_IN),
    ]
    x_p = (
        deck_front + offset_in + SKID_L_IN / 2.0 + cg_shift_in
    )  # skid front offset_in behind the headboard
    sub = v(u.get("subframe_lb", (0, "", "")))  # a hooklift body under the skid travels with it
    axles_n = 3
    last = wb + v(TANDEM_SPREAD_IN) / 2.0
    pusher = None
    if u["axles"] == "pusher":
        pusher = {
            "x": wb - v(TANDEM_SPREAD_IN) / 2.0 - 60.0,
            "gawr": 13500.0,
        }  # ours: 60 in ahead, 13.5k lift axle
        tare.append((1200.0, pusher["x"]))  # ours: a lift axle with its air suspension
        axles_n = 4
    tare_lb = sum(m for m, _ in tare)
    mom_tare = sum(m * x for m, x in tare)
    l_ft = last / 12.0
    gross_limit = min(bridge(axles_n, l_ft), v(u["gvwr_lb"]))
    lims = {}

    # each constraint is linear in the platform's weight P (platform + subframe at x_p)
    def solve(fn):
        lo, hi = 0.0, 100000.0
        for _ in range(60):
            mid = (lo + hi) / 2.0
            (lo, hi) = (mid, hi) if fn(mid) else (lo, mid)
        return lo

    def loads(p):
        w = tare_lb + p + sub
        m = mom_tare + (p + sub) * x_p
        if pusher is None:
            rear = m / wb
            return {"front": w - rear, "tandem": rear, "pusher": 0.0, "gross": w}
        # pusher set (by its air pressure) to whatever load keeps every axle legal, if any does
        best = None
        for k in range(0, 136):
            pu = k * 100.0
            rear = (m - pu * pusher["x"]) / wb
            front = w - rear - pu
            cand = {"front": front, "tandem": rear, "pusher": pu, "gross": w}
            if best is None or max(front - STEER_LIMIT_LB, rear - TANDEM_LIMIT_LB) < max(
                best["front"] - STEER_LIMIT_LB, best["tandem"] - TANDEM_LIMIT_LB
            ):
                best = cand
        return best

    lims["steer axle 20,000 lb"] = solve(lambda p: loads(p)["front"] <= STEER_LIMIT_LB)
    lims["drive tandem 34,000 lb"] = solve(lambda p: loads(p)["tandem"] <= TANDEM_LIMIT_LB)
    if pusher is not None:
        grp_ft = (v(TANDEM_SPREAD_IN) / 2.0 + wb - pusher["x"]) / 12.0
        glim = bridge(3, grp_ft)
        lims["pusher + tandem bridge %d lb" % glim] = solve(
            lambda p: loads(p)["tandem"] + loads(p)["pusher"] <= glim
        )
    lims[
        "gross %s %d lb"
        % ("bridge" if bridge(axles_n, l_ft) <= v(u["gvwr_lb"]) else "GVWR", gross_limit)
    ] = gross_limit - tare_lb - sub
    lims["deck rating %d lb" % v(u["rating_lb"])] = v(u["rating_lb"]) - sub
    return {
        "lims": lims,
        "tare_lb": tare_lb,
        "wb_in": wb,
        "l_ft": l_ft,
        "loads_at_gate": loads(GATE_KG / LB - sub),
        "overall_ft": (24.0 + deck_front + deck_len) / 12.0,
        "sub_lb": sub,
        "room_in": deck_len - SKID_L_IN,
    }


def tag_trailer(u, cg_shift_in=0.0, extra_tare_lb=0.0):
    """A 6x4 straight truck (ours: 200 in wheelbase, 4,000 lb flat/dump body) towing the tag trailer by a
    pintle 60 in behind its tandem's centre; trailer pintle-to-tandem 312 in (ours), deck front 123 in
    (der: 34 ft 3 in overall less the 24 ft deck)."""
    wb_t, pin_t = 200.0, 260.0
    truck = [(v(CHASSIS_LB), 0.4 * wb_t), (4000.0, 160.0), (v(FLUIDS_LB), FLUIDS_X_IN)]
    t_tare = sum(m for m, _ in truck)
    t_mom = sum(m * x for m, x in truck)
    ax_tr, deck_front = 312.0, 123.0
    x_p = deck_front + SKID_L_IN / 2.0 + cg_shift_in
    tr_tare = v(u["body_lb"]) + extra_tare_lb
    tr_x = 240.0  # ours: trailer's own centre of mass

    def loads(p):
        w_tr = tr_tare + p
        m_tr = tr_tare * tr_x + p * x_p
        tr_axle = m_tr / ax_tr
        tongue = w_tr - tr_axle
        rear = (t_mom + tongue * pin_t) / wb_t
        front = t_tare + tongue - rear
        return {
            "front": front,
            "tandem": rear,
            "trailer": tr_axle,
            "tongue": tongue,
            "gross": t_tare + w_tr,
        }

    def solve(fn):
        lo, hi = 0.0, 100000.0
        for _ in range(60):
            mid = (lo + hi) / 2.0
            (lo, hi) = (mid, hi) if fn(mid) else (lo, mid)
        return lo

    l_ft = (pin_t + ax_tr + v(TANDEM_SPREAD_IN) / 2.0) / 12.0
    gl = bridge(5, l_ft)
    lims = {
        "truck steer 20,000 lb": solve(lambda p: loads(p)["front"] <= STEER_LIMIT_LB),
        "truck tandem 34,000 lb": solve(lambda p: loads(p)["tandem"] <= TANDEM_LIMIT_LB),
        "trailer tandem 34,000 lb": solve(lambda p: loads(p)["trailer"] <= TANDEM_LIMIT_LB),
        "trailer GVWR %d lb" % v(u["gvwr_lb"]): v(u["gvwr_lb"]) - tr_tare,
        "gross bridge %d lb" % gl: gl - t_tare - tr_tare,
        "deck rating %d lb" % v(u["rating_lb"]): v(u["rating_lb"]),
    }
    return {
        "lims": lims,
        "tare_lb": t_tare + tr_tare,
        "wb_in": wb_t,
        "l_ft": l_ft,
        "loads_at_gate": loads(GATE_KG / LB),
        "overall_ft": (24.0 + pin_t + 411.0) / 12.0,
        "sub_lb": 0.0,
    }


def semi(u, cg_shift_in=0.0, extra_tare_lb=0.0):
    """Reference: tractor (8,000 kg, ours, run 321) + Landoll 440B-53; only the gross is checked, as in run 338."""
    tare = 8000.0 / LB + v(u["body_lb"]) + extra_tare_lb
    lims = {"gross 80,000 lb": GROSS_CAP_LB - tare, "10 ft concentrated 50,000 lb": 50000.0}
    return {
        "lims": lims,
        "tare_lb": tare,
        "wb_in": 0,
        "l_ft": 0,
        "loads_at_gate": {},
        "overall_ft": 53 + 18,
        "sub_lb": 0.0,
    }


def analyse(u, offset_in=None, **kw):
    """offset_in None: the skid set where it carries most (scanned in 2 in steps from the headboard back)."""
    if u["axles"] not in ("tandem", "pusher"):
        r = {"trailer": tag_trailer, "semi": semi}[u["axles"]](u, **kw)
        r["offset_in"] = 0.0
    else:
        if offset_in is None:
            room = rollback(u, **kw)["room_in"]
            cands = [k * 2.0 for k in range(int(room // 2) + 1)]
            offset_in = max(
                cands,
                key=lambda o: (round(min(rollback(u, offset_in=o, **kw)["lims"].values()), 6), -o),
            )
        r = rollback(u, offset_in=offset_in, **kw)
        r["offset_in"] = offset_in
    tight = min(r["lims"], key=r["lims"].get)
    r["max_lb"] = r["lims"][tight]
    r["tight"] = tight
    return r


def fmt(x, nd=0):
    return "n/p" if x is None else f"{x:,.{nd}f}"


def turning_ft(wb_in, cut_deg=45.0):
    """Outer front wheel's turning radius, Ackermann: WB / sin(cut) + half the 80 in track (ours, 45 deg cut,
    inside Meritor MFS's published 'up to 55 deg')."""
    return (wb_in / math.sin(math.radians(cut_deg)) + 40.0) / 12.0 if wb_in else None


def winch_lb(mass_kg, angle_deg, mu):
    """Line pull to drag the platform up the tilted deck: W (sin a + mu cos a), single line."""
    if angle_deg is None:
        return None
    w = mass_kg / LB
    a = math.radians(angle_deg)
    return w * (math.sin(a) + mu * math.cos(a))


def tables():
    out = []
    out.append("### R1: the units\n")
    out.append(
        "| id | unit | deck ft | deck rating lb | deck height in | load angle deg | winch lb | GVWR lb | "
        "overall ft | turning radius ft | rent in the US |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    res = {}
    for u in UNITS:
        r = analyse(u)
        res[u["id"]] = r

        def s(t):
            val, basis, src = t
            if val is None:
                return f"{basis}" + (f" [{src}]" if src else "")
            return f"{fmt(val, 1 if isinstance(val, float) and val != int(val) else 0)} ({basis}{', ' + src if src else ''})"

        out.append(
            f"| {u['id']} | {u['name']} | {s(u['deck_ft'])} | {s(u['rating_lb'])} | {s(u['deck_h_in'])} | "
            f"{s(u['angle_deg'])} | {s(u['winch_lb'])} | {s(u['gvwr_lb'])} | {fmt(r['overall_ft'], 1)} (der) | "
            f"{fmt(turning_ft(r['wb_in']), 1)} (der) | {u['rent']} |"
        )
    out.append(
        "\n### R2: the heaviest platform each carries without a permit, and its stowed height\n"
    )
    out.append(
        "| id | tare lb | wheelbase in | bridge L ft | skid front behind headboard in | heaviest platform kg | binds | next limit kg | "
        "at 13,608 kg: steer / tandem lb | top of a m (margin) | top of b m (margin) |"
    )
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for u in UNITS:
        r = res[u["id"]]
        lims = sorted(r["lims"].items(), key=lambda kv: kv[1])
        nxt = lims[1]
        dh = v(u["deck_h_in"]) * IN
        top = {k: dh + G_STOWED[k] for k in G_STOWED}
        lg = r["loads_at_gate"]
        at = f"{fmt(lg.get('front'))} / {fmt(lg.get('tandem'))}" if lg else "-"
        if u["axles"] == "trailer":
            at += f" (trailer {fmt(lg['trailer'])})"
        if u["axles"] == "pusher":
            at += f" (pusher {fmt(lg['pusher'])})"
        out.append(
            f"| {u['id']} | {fmt(r['tare_lb'])} | {fmt(r['wb_in'])} | {fmt(r['l_ft'], 1)} | {fmt(r['offset_in'])} | "
            f"**{fmt(r['max_lb'] * LB, 0)}** | {r['tight']} | {fmt(nxt[1] * LB)} ({nxt[0]}) | {at} | "
            f"{top['a']:.3f} ({HEIGHT_LIMIT_M - top['a']:+.3f}) | {top['b']:.3f} ({HEIGHT_LIMIT_M - top['b']:+.3f}) |"
        )
    out.append("\n### R2: sensitivity of the heaviest platform, kg (the inputs that are ours)\n")
    out.append(
        "| id | as above (skid where it carries most) | platform CG 0.5 m forward | 0.5 m rearward | tare +1,000 lb | tare -1,000 lb | "
        "chassis 55 % on steer | 65 % |"
    )
    out.append("|---|---|---|---|---|---|---|---|")
    for u in UNITS:
        if u["axles"] == "semi":
            continue
        o = {"offset_in": res[u["id"]]["offset_in"]} if u["axles"] in ("tandem", "pusher") else {}
        row = [
            analyse(u, **o)["max_lb"],
            analyse(u, cg_shift_in=-0.5 / IN, **o)["max_lb"],
            analyse(u, cg_shift_in=0.5 / IN, **o)["max_lb"],
            analyse(u, extra_tare_lb=1000, **o)["max_lb"],
            analyse(u, extra_tare_lb=-1000, **o)["max_lb"],
        ]
        if u["axles"] in ("tandem", "pusher"):
            row += [
                analyse(u, front_share=0.55, **o)["max_lb"],
                analyse(u, front_share=0.65, **o)["max_lb"],
            ]
        else:
            row += [None, None]
        out.append(
            f"| {u['id']} | " + " | ".join("-" if x is None else fmt(x * LB) for x in row) + " |"
        )
    out.append("\n### R2: winch pull to drag a platform up the deck, single line, lb\n")
    out.append(
        "| platform | kg | at 11 deg, steel runner on steel deck (mu 0.42 sliding / 0.8 static, ETB) | "
        "at 11 deg, polyethylene shoes on steel (mu 0.20, ETB) | at 6.5 deg on Landoll kicker rollers (mu 0.05, ours) |"
    )
    out.append("|---|---|---|---|---|")
    for name, kg in (
        ("N a (today)", 5500.2),
        ("gate", GATE_KG),
        ("recommended gate", RECOMMENDED_GATE_KG),
    ):
        out.append(
            f"| {name} | {kg:,.0f} | {fmt(winch_lb(kg, 11, 0.42))} / {fmt(winch_lb(kg, 11, 0.80))} | "
            f"{fmt(winch_lb(kg, 11, 0.20))} | {fmt(winch_lb(kg, 6.5, 0.05))} |"
        )
    out.append(
        "\n### R2: tandem rollback, deck length swept (Miller's CA for each length, body +85 lb a ft)\n"
    )
    out.append("| deck ft | CA in | heaviest platform kg | binds |")
    out.append("|---|---|---|---|")
    for ft, ca in ((26, 174), (27, 182), (28, 190), (29, 198), (30, 206)):
        u = dict(
            UNITS[0],
            deck_ft=(ft, "pub", ""),
            ca_in=(ca, "pub", ""),
            body_lb=(7360 + 85 * (ft - 26), "ours", ""),
        )
        r = analyse(u)
        out.append(f"| {ft} | {ca} | {r['max_lb'] * LB:,.0f} | {r['tight']} |")
    out.append(
        "\n### R3: the recommended gate on the recommended kind (RB26, any 26-30 ft tandem LCG rollback)\n"
    )
    wb0 = v(CAB_BACK_IN) + v(UNITS[0]["ca_in"])
    gl0 = bridge(3, (wb0 + v(TANDEM_SPREAD_IN) / 2.0) / 12.0)
    out.append(
        f"| platform kg | steer lb (of 20,000) | drive tandem lb (of 34,000) | gross lb (of bridge {gl0:,.0f}) |"
    )
    out.append("|---|---|---|---|")
    for kg in (RECOMMENDED_GATE_KG, GATE_KG):
        u = UNITS[0]
        # loads at this platform mass, skid at the headboard
        p = kg / LB
        c0 = v(CAB_BACK_IN)
        wb = c0 + v(u["ca_in"])
        x_p = c0 + v(HEADBOARD_GAP_IN) + SKID_L_IN / 2.0
        tare = [
            (v(CHASSIS_LB), (1 - v(CHASSIS_FRONT_SHARE)) * wb),
            (v(u["body_lb"]), c0 + v(HEADBOARD_GAP_IN) + v(u["deck_ft"]) * 6.0),
            (v(FLUIDS_LB), FLUIDS_X_IN),
        ]
        w = sum(m for m, _ in tare) + p
        rear = (sum(m * x for m, x in tare) + p * x_p) / wb
        out.append(
            f"| {kg:,.0f} | {w - rear:,.0f} | {rear:,.0f} ({34000 - rear:+,.0f}) | {w:,.0f} ({gl0 - w:+,.0f}) |"
        )
    out.append(
        "\n### R4: rovers on the same kind (rover 5.328 m over its wheels, 1.29 m body, 2,445.1 kg, 0.85 m high)\n"
    )
    out.append(
        "| id | in file | abreast | rovers a truck | rover load kg | top m | trucks for 2 platforms + 10 rovers |"
    )
    out.append("|---|---|---|---|---|---|---|")
    for u in UNITS:
        if u["id"] not in ("RB26", "RB30", "TT24", "L440"):
            continue
        deck_m = v(u["deck_ft"]) * 12 * IN
        files = int((deck_m + 0.15) // (5.328 + 0.15))
        abreast = int((v(u["width_in"]) * IN + 0.01) // (1.29 + 0.01))
        n = files * abreast
        out.append(
            f"| {u['id']} | {files} | {abreast} | {n} | {n * 2445.1:,.0f} | {v(u['deck_h_in']) * IN + 0.85:.3f} | "
            f"{2 + math.ceil(10 / n)} |"
        )
    return "\n".join(out) + "\n", res


def main():
    text, res = tables()
    if "--check" in sys.argv:
        readme = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")).read()
        a = readme.split("<!-- tables begin -->\n", 1)[1].split("<!-- tables end -->", 1)[0]
        if a != text:
            print("README.md's tables differ from the script's; re-run and paste")
            sys.exit(1)
        print("README.md's tables match")
        return
    print(text)


if __name__ == "__main__":
    main()
