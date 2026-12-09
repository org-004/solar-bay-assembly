#!/usr/bin/env python3
"""Task 328: rovers per truck load, the thresholds that raise it, fleet size against distance,
fleet mass and trucks to move the reference fleet of 10.

Standard library only. Run from anywhere:
    python3 -I docs/rover-fleet-transport/fleet328.py            # prints every table
    python3 -I docs/rover-fleet-transport/fleet328.py --check    # also checks README.md holds them

Basis of every figure: pub (published, source in SOURCES), der (derived here from others),
ours (assumed here). The rover's dimensions are read from interfaces/rover_envelope.json.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
IN, FT, LB = 0.0254, 0.3048, 0.45359237
G = 9.81

SOURCES = {
    "FHWA": "https://ops.fhwa.dot.gov/freight/sw/overview/ (23 CFR 658.15/658.17: 102 in width on the "
            "National Network; 80,000 lb gross, 20,000 single axle, 34,000 tandem; no federal height, "
            "states 13 ft 6 in to 14 ft)",
    "CHR": "https://www.chrobinson.com/en-us/resources/resource-center/guides/flatbed-equipment-guide/ "
           "(flatbed 48-53 ft x 102 in, deck ~60 in, ~48,000 lb; step deck)",
    "OTR": "https://otrucking.com/resources/guides/step-deck-dimensions/ (53 ft step deck: lower deck "
           "40-42 ft at 34-42 in, upper 11-13 ft; ~10 ft legal freight height on the lower deck)",
    "OTRF": "https://otrucking.com/resources/guides/flatbed-trailer-dimensions/ (flatbed payload "
            "~46,000-48,000 lb, deck ~58-62 in)",
    "STEP": "https://ryantrans.com/page/single-drop-dimensions (step deck 60 in top / 42 in bottom deck; "
            "43,000 lb)",
    "LAND": "https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-"
            "Trailers-1025.pdf (440B traveling-axle tilt deck, 6.5 deg load angle); "
            "https://zips.com/document-finder/attachment/3154/landoll-455b-ngl-traveling-axle-trailer.pdf "
            "(80,000 lb, 53 ft base weight 19,610 lb); lower deck 518 in and 37 in loaded deck height "
            "from library cell-mass-and-transport.md (run 325)",
    "HL": "https://www.hapag-lloyd.com/en/services-information/cargo-fleet/container/40-standard-high-cube.html "
          "(40 ft HC inside 12,032 x 2,350 x 2,700 mm, door 2,340 x 2,597 mm)",
    "ZIM": "https://www.zim.com/help/zim-shipping-containers/high-cube (40 ft HC tare 3,900 kg, "
           "payload 26,580 kg)",
    "RAMP": "https://handiramp.com/yardramps/selecting-yard-ramp-dimensions (mobile yard ramps 30 or "
            "36 ft, the 36 ft with a 6 ft level-off, 84 in wide, rise 48-52 in typical, 16,000-30,000 lb)",
    "CFR393": "https://www.law.cornell.edu/cfr/text/49/393.110 (tiedowns: 2 for the first 10 ft, one "
              "more per 10 ft or part); https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/"
              "subchapter-B/part-393/subpart-I/section-393.106 (aggregate WLL >= 1/2 the cargo weight)",
    "JLG": "https://www.jlg.com/en/equipment/telehandlers/jlg/1055 (10,000 lb at a 24 in load centre, "
           "55 ft lift height, 5,000 lb at full height)",
    "LBNL": "https://emp.lbl.gov/sites/default/files/emp-files/land_requirements_for_utility-scale_pv.pdf "
            "(Bolinger & Bolinger 2022: 736 US plants; tracking 0.24 MWdc/acre in 2019, fixed 0.35)",
    "GEM": "https://www.blm.gov/press-release/interior-approves-plan-largest-solar-project-us-history "
           "(Gemini, NV: 690 MWac on about 7,100 acres)",
}

# ---------------------------------------------------------------- the rover (interfaces/)
def envelope():
    with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as f:
        d = json.load(f)
    v = {x["name"]: x["value"] for x in d["fields"]}
    return v

ENV = envelope()
L, W, H = ENV["length"], ENV["width"], ENV["height"]           # 5.20, 1.40, 0.85 (cradles down)
TRACK, WB, CLEAR = ENV["track"], ENV["wheelbase"], ENV["ground_clearance"]
A_FIELD = ENV["accel_travel"]                                  # 1.0 m/s^2
TYRE_W = 6.5 * IN                                              # 6.50-10 section width, pub (size code)

# Rover mass, everything counted (kg). (value, basis, what)
MASS_TODAY = [
    (ENV["mass"], "ours", "body, run 140 (the mass tip was derived at)"),
    (60.0, "ours", "mast tops (field-placement scene, placement_model.cc, as run 327 counts them)"),
    (130.0, "ours", "cradle carriages (scene, as run 327)"),
    (100.0, "ours", "wheels (scene, as run 327)"),
    (ENV["steering_added_mass_max"], "der", "four steering units, run 162 (72-91)"),
    (20.0, "der", "masts reeved 2:1, run 179 (~10 a mast)"),
    (ENV["drive_mass"], "ours", "15 % grade drive, run 327 (makers' data scaled)"),
    (ENV["sensors_mass"], "pub", "placement sensors, run 327"),
    (100.0, "ours", "battery ~12 kWh at ~0.12 kWh/kg (derived below; may already lie in the 1,500)"),
    (0.0, "open", "roll drive +-14.5 deg (roll_added_mass: not known)"),
]
MASS_2MS = [
    (150.0, "ours", "suspension 1.5 Hz, zeta 0.3, four corners with lock-out for placing (120-180)"),
    (25.0, "ours", "drive motors for 2 m/s up 15 % (12.8 kW steady, 18.6 kW peak; +~6 kg a wheel)"),
]
M_TODAY = sum(m for m, _, _ in MASS_TODAY)
M_2MS = M_TODAY + sum(m for m, _, _ in MASS_2MS)

# ---------------------------------------------------------------- limits and carriers
W_LEGAL = 102 * IN                  # pub FHWA, 2.591 m
H_LEGAL = 13.5 * FT                 # pub FHWA: 13 ft 6 in, the common state limit (4.115 m)
GROSS = 80000 * LB                  # pub FHWA
TRACTOR = 8000.0                    # ours (library cell-mass-and-transport.md)
GAP_L = 0.15                        # ours: between rovers in file, for chains
GAP_W = 0.01                        # ours: between rovers abreast (tied separately)
BEAM = 0.15                         # ours: a stacking frame's deck (beams) under each upper tier
CLR = 0.05                          # ours: free height over each rover in a frame
FRAME_KG = 350.0                    # ours: frame steel for one upper position (5.5 m deck, posts)

CARRIERS = {
    # name: deck length m, deck height m, inside width m, inside height m (None: open), payload kg, sources
    "flatbed 48 ft": dict(deck=48 * FT, h=60 * IN, w=W_LEGAL, top=None, pay=48000 * LB, src="CHR"),
    "flatbed 53 ft": dict(deck=53 * FT, h=60 * IN, w=W_LEGAL, top=None, pay=46000 * LB, src="CHR, OTRF"),
    "step deck 53 ft (lower deck)": dict(deck=40 * FT, h=42 * IN, w=W_LEGAL, top=None, pay=43000 * LB,
                                         src="OTR, STEP"),
    "tilt deck Landoll 440B-53 (lower deck)": dict(deck=518 * IN, h=37 * IN, w=W_LEGAL, top=None,
                                                   pay=GROSS - 19610 * LB - TRACTOR, src="LAND"),
    "40 ft high-cube container": dict(deck=12.032, h=None, w=2.340, top=2.597, pay=26580.0, src="HL, ZIM"),
}
# The container on the road: 80,000 lb less tractor (ours), container tare 3,900 (pub), chassis
# ~2,950 kg (ours): 21,437 kg, below the box's own 26,580.
M10 = math.floor((46000 * LB - 5 * 350.0) / 10)   # 10 on one 53 ft flatbed, two abreast x 2 tiers
CONTAINER_ROAD_PAY = GROSS - TRACTOR - 3900.0 - 2950.0


def tiers_fit(avail, h, n):
    return n * h + (n - 1) * BEAM + n * CLR <= avail + 1e-9


def max_tiers(avail, h):
    n = 0
    while tiers_fit(avail, h, n + 1):
        n += 1
    return n


def h_for_tiers(avail, n):
    """Largest stowed rover height that fits n tiers."""
    return (avail - (n - 1) * BEAM - n * CLR) / n


def in_file(deck, length):
    return int((deck + GAP_L) / (length + GAP_L) + 1e-9)


def abreast(width, w):
    return int((width + GAP_W) / (w + GAP_W) + 1e-9)


def per_load(carrier, stack, m, length=L, width=W, h=H):
    """(positions, rovers by mass, binding term) for one carrier."""
    c = CARRIERS[carrier]
    pay = CONTAINER_ROAD_PAY if c["top"] else c["pay"]
    n_long = in_file(c["deck"], length)
    n_w = abreast(c["w"], width)
    avail = (c["top"] if c["top"] else H_LEGAL - c["h"])
    tiers = max_tiers(avail, h) if stack else (1 if h + CLR <= avail else 0)
    lower = n_long * n_w
    pos = lower * tiers
    k = 0
    while k < pos and (k + 1) * m + max(0, k + 1 - lower) * FRAME_KG <= pay:
        k += 1
    bind = "mass" if k < pos else ("height" if stack else "length/width")
    return pos, k, bind


# ---------------------------------------------------------------- R1: forms for today's rover
FORMS = [
    # id, form, carrier, stack, loading without a crane, rover needs, minutes a rover (ours)
    ("F1", "single file, lifted on from the side", "flatbed 48 ft", False,
     "rough-terrain forklift >= 6,000 lb or telehandler, forks across the body", "fork pockets across, 4 tie points", 12),
    ("F2", "single file, lifted on from the side", "flatbed 53 ft", False,
     "as F1", "fork pockets across, 4 tie points", 12),
    ("F3", "single file, drives itself up a 36 ft yard ramp", "flatbed 53 ft", False,
     "mobile yard ramp (pub 30-36 ft, 84 in wide), the rover's own drive", "4 tie points; breakover >= 9.5 deg", 11),
    ("F4", "single file, drives itself onto a tilt deck", "tilt deck Landoll 440B-53 (lower deck)", False,
     "none: deck tilts to 6.5 deg, the rover drives on", "4 tie points", 11),
    ("F5", "stacked in a frame, lifted in from the side", "flatbed 53 ft", True,
     "telehandler (JLG 1055 class) to ~2.6 m; frame set first", "fork pockets, 4 tie points, masts down", 15),
    ("F6", "stacked in a frame, lifted in from the side", "step deck 53 ft (lower deck)", True,
     "telehandler to ~3.1 m", "fork pockets, 4 tie points, masts down", 16),
    ("F7", "container, drives itself in over a yard ramp", "40 ft high-cube container", False,
     "yard ramp to the box on its chassis, or a dock", "4 tie points; steer to 0.47 m a side in the door", 15),
]


def two_abreast_threshold():
    return math.floor((W_LEGAL - GAP_W) / 2.0 * 1000) / 1000   # to the mm below


def breakover_deg():
    return math.degrees(2 * math.atan(2 * CLEAR / WB))


def ramp_deg(rise, run):
    return math.degrees(math.atan(rise / run))


# ---------------------------------------------------------------- R3: fleet against distance
CYCLE_J = 136.17      # pub (spec, line J cycle_s, bay of 9, three bays back to back)
IN_CELL_J = 147.40    # pub (spec, J's one bay alone: a rover's time in the cell)
GATE = 18.0 * 9       # pub (spec): the gate's 18.0 s a module, a bay of 9
IN_CELL_GATE = IN_CELL_J * GATE / CYCLE_J   # ours: in-cell time scales with the cycle
PLACE = 12.370        # pub (placed_s on main, with the entry)
EXIT = 12.370 - 6.094 # der: the entry mirrored (site model's exit_s rule), 6.276 s
UPTIME = 0.85         # ours (site model reference)
SPEEDS = (1.0, 2.0, 3.0)
DISTS = (0, 100, 200, 300, 500, 750, 1000, 1500, 2000)


def drive_s(d, v, a=A_FIELD):
    if d <= 0:
        return 0.0
    if d >= v * v / a:
        return d / v + v / a
    return 2 * math.sqrt(d / a)


def round_trip(d, v, in_cell):
    return in_cell + drive_s(d, v) + PLACE + EXIT + drive_s(d, v)


def fleet(d, v, interval, in_cell, uptime=1.0):
    return math.ceil(round_trip(d, v, in_cell) / (interval * uptime) - 1e-9)


def reach(n, v, interval, in_cell, uptime=1.0):
    """Farthest distance n rovers keep the cell fed (bisection on d)."""
    lo, hi = 0.0, 1e5
    if round_trip(0, v, in_cell) > n * interval * uptime:
        return 0.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if round_trip(mid, v, in_cell) <= n * interval * uptime:
            lo = mid
        else:
            hi = mid
    return lo


# ---------------------------------------------------------------- tables
def md(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def t_limits():
    rows = [
        ("legal width", f"{W_LEGAL:.3f} m (102 in)", "pub", "FHWA"),
        ("legal height (most states)", f"{H_LEGAL:.3f} m (13 ft 6 in; some 14 ft)", "pub", "FHWA"),
        ("gross", f"{GROSS:,.0f} kg (80,000 lb); axles 20,000 / 34,000 lb", "pub", "FHWA"),
        ("tractor tare", f"{TRACTOR:,.0f} kg", "ours", "library"),
    ]
    for name, c in CARRIERS.items():
        pay = CONTAINER_ROAD_PAY if c["top"] else c["pay"]
        above = (f"inside {c['top']:.3f} m (door)" if c["top"] else
                 f"deck {c['h']:.3f} m, {H_LEGAL - c['h']:.3f} m to 13 ft 6 in")
        basis = "pub" if name.startswith(("flatbed", "step")) else "pub/der"
        rows.append((name, f"{c['deck']:.2f} x {c['w']:.3f} m; {above}; payload {pay:,.0f} kg", basis, c["src"]))
    return md(("limit / carrier", "figure", "basis", "source"), rows)


def t_per_load(m=None):
    m = M_TODAY if m is None else m
    rows = []
    for fid, form, car, stack, load, needs, mins in FORMS:
        pos, k, bind = per_load(car, stack, m)
        trucks = math.ceil(10 / k) if k else "-"
        rows.append((fid, form, car, pos, k, bind, trucks, f"{k * mins} ({mins}/rover)", load, needs))
    return md(("id", "form", "carrier", "places", "rovers a load", "binds", "trucks for 10",
               "load min (ours)", "without a crane", "rover needs"), rows)


def t_thresholds():
    t2 = two_abreast_threshold()
    fb = H_LEGAL - CARRIERS["flatbed 53 ft"]["h"]
    sd = H_LEGAL - CARRIERS["step deck 53 ft (lower deck)"]["h"]
    h3 = h_for_tiers(fb, 3)
    h4 = h_for_tiers(sd, 4)
    pay53 = CARRIERS["flatbed 53 ft"]["pay"]
    m10 = M10
    m9 = (pay53 - 6 * FRAME_KG) / 9          # 9 on one 53 ft flatbed, 3 tiers single file
    l3_48 = (48 * FT + GAP_L) / 3 - GAP_L
    l3_t = (518 * IN + GAP_L) / 3 - GAP_L
    tip_track = 1.33 / 1.62 * TRACK
    lane = lambda w: w * math.cos(math.radians(1)) + L * math.sin(math.radians(1)) + 2 * (0.10 + 0.075)
    ramp = ramp_deg(60 * IN, 30 * FT)
    rows = [
        ("width two abreast", f"<= {t2:.3f} m (today {W:.2f})", "der",
         "F2/F3 3->6, F4 2->4, F5 6->12 places",
         f"track {TRACK:.2f} + tyre {TYRE_W:.3f} = {TRACK + TYRE_W:.3f} m fits ({(t2 - TRACK - TYRE_W) / 2 * 1000:.0f} mm a side): "
         f"tip 1.62 kept; lane {lane(W):.3f} -> {lane(t2):.3f} m (gain); body volume -{(1 - t2 / W) * 100:.0f} %, "
         "no fender room, side-shift +-0.245 and masts inside 1.29 m: open"),
        ("narrower track instead", f">= {tip_track:.2f} m for tip 1.33", "der (tip ~ track)",
         "none (1.10 already fits 1.29)", "run 140: 0.90 fails tip; not needed"),
        ("stowed height, 3rd tier on a flatbed", f"<= {h3:.3f} m (today {H:.2f})", "der",
         "F5 6->9 places", f"cradles 0.14 m below today's lowest (0.85); placing needs >= 0.906; "
                           f"a 5-stage mast (option A 0.80-2.52) or demountable cradles; k at height of a 5-stage: open"),
        ("stowed height, 4th tier on a step deck", f"<= {h4:.3f} m", "der", "F6 6->8 places",
         "below the 0.70 m body: body and masts redesigned; not proposed"),
        ("mass, 9 a load (3 tiers)", f"<= {m9:,.0f} kg a rover (today {M_TODAY:,.0f})", "der",
         "F5 at 0.71 m: 9", "drive, steering and the 15 % drive already counted; -{:.0f} kg".format(M_TODAY - m9)),
        ("mass, 10 on one truck (two abreast x 2 tiers)", f"<= {m10:,.0f} kg a rover", "der",
         "the whole fleet on one 53 ft flatbed", f"-{M_TODAY - m10:.0f} kg today, -{M_2MS - m10:.0f} kg with 2 m/s; open"),
        ("length, 3 on a 48 ft flatbed", f"<= {l3_48:.2f} m (today {L:.2f})", "der", "F1 2->3",
         "the masts' 4.576 m spacing at hold_3/hold_7 (owner) + mast depth: not reachable; "
         "hold_4/hold_6 halves the bay's first mode (run 144)"),
        ("length, 3 on the tilt deck", f"<= {l3_t:.2f} m", "der", "F4 2->3", "as above: not reachable"),
        ("breakover for a 60 in deck ramp", f">= {ramp:.1f} deg (today {breakover_deg():.2f})", "der",
         "F3 holds", f"margin {breakover_deg() - ramp:.2f} deg: clearance 0.20->0.25 m gives "
                     f"{math.degrees(2 * math.atan(2 * 0.25 / WB)):.1f} deg, CoG +0.05 m (tip: open, small)"),
    ]
    return md(("lever", "threshold", "basis", "gain", "cost or risk to placement and stability"), rows)


def t_fleet():
    rows = []
    for d in DISTS:
        r = [f"{d}"]
        for v in SPEEDS:
            r.append(f"{fleet(d, v, CYCLE_J, IN_CELL_J)} / {fleet(d, v, CYCLE_J, IN_CELL_J, UPTIME)}")
        for v in SPEEDS:
            r.append(f"{fleet(d, v, GATE, IN_CELL_GATE)} / {fleet(d, v, GATE, IN_CELL_GATE, UPTIME)}")
        rows.append(r)
    hdr = ["distance m"] + [f"J {v:.0f} m/s" for v in SPEEDS] + [f"gate {v:.0f} m/s" for v in SPEEDS]
    return md(hdr, rows)


def t_reach():
    rows = []
    for name, iv, ic in (("J (136.17 s a bay)", CYCLE_J, IN_CELL_J), ("gate (162.0 s a bay)", GATE, IN_CELL_GATE)):
        for v in SPEEDS:
            rows.append((name, f"{v:.0f}", f"{reach(10, v, iv, ic):,.0f}", f"{reach(10, v, iv, ic, UPTIME):,.0f}",
                         f"{round_trip(0, v, ic):.1f}"))
    return md(("interval", "speed m/s", "10 rovers reach m", "at uptime 0.85 m", "round trip at 0 m s"), rows)


def t_mass():
    rows = [(f"{m:,.1f}", b, w) for m, b, w in MASS_TODAY]
    rows.append((f"**{M_TODAY:,.1f}**", "", "**one rover today, everything counted**"))
    rows += [(f"+{m:,.1f}", b, w) for m, b, w in MASS_2MS]
    rows.append((f"**{M_2MS:,.1f}**", "", "**one rover at 2 m/s**"))
    rows.append((f"**{10 * M_TODAY:,.0f}**", "der", "**fleet of 10 today**"))
    rows.append((f"**{10 * M_2MS:,.0f}**", "der", "**fleet of 10 at 2 m/s**"))
    return md(("kg", "basis", "item"), rows)


def t_trucks():
    rows = []
    cases = [
        ("today", M_TODAY, W, H),
        ("2 m/s (R3 adds)", M_2MS, W, H),
        (f"2 m/s, width <= {two_abreast_threshold():.2f}", M_2MS, two_abreast_threshold(), H),
        (f"2 m/s, width <= {two_abreast_threshold():.2f}, mass <= {M10:,.0f}", M10, two_abreast_threshold(), H),
    ]
    for label, m, w, h in cases:
        r = [label, f"{m:,.0f}"]
        for fid, car, stack in (("F5", "flatbed 53 ft", True), ("F3", "flatbed 53 ft", False),
                                ("F4", "tilt deck Landoll 440B-53 (lower deck)", False)):
            _, k, bind = per_load(car, stack, m, width=w, h=h)
            r.append(f"{k} a load, {math.ceil(10 / k)} truck{"s" if math.ceil(10 / k) > 1 else ""} ({bind})")
        rows.append(r)
    return md(("rover", "kg", "F5 stacked 2 tiers, 53 ft flatbed", "F3 drive-on ramp, 53 ft flatbed",
               "F4 drive-on tilt deck"), rows)


def t_site():
    """R5: reach against site size. A square site of side s, the cell at a block's centre: the
    farthest path (rows and corridors, Manhattan) from it is the block's side, so a reach r
    covers a block r x r (ours)."""
    sites = [
        ("Bomen (library site.md, 120 MWdc)", 250.0e4, "pub"),
        ("US tracker 100 MWdc at 0.24 MWdc/acre (LBNL)", 100 / 0.24 * 4046.86, "pub/der"),
        ("US tracker 300 MWdc (LBNL density)", 300 / 0.24 * 4046.86, "pub/der"),
        ("Gemini NV, 690 MWac on 7,100 acres", 7100 * 4046.86, "pub"),
    ]
    rows = []
    for name, area, basis in sites:
        s = math.sqrt(area)
        r = [name, f"{area / 1e4:,.0f}", f"{s:,.0f}"]
        for v in SPEEDS:
            rr = reach(10, v, CYCLE_J, IN_CELL_J, UPTIME)
            r.append(f"{math.ceil(s / rr - 1e-9) ** 2}")
        rows.append(r)
    return md(("site", "ha", "side if square m", "cell positions at 1 m/s", "at 2 m/s", "at 3 m/s"), rows)


def energy_note():
    """Battery: a 10 h shift (ours) on firm soil, rolling resistance 0.08 (run 327)."""
    f_l = 0.08 * 2440 * G
    f_u = 0.08 * (2440 - 410.3) * G
    p_drive = (f_l + f_u) / 2 * 1.0 / 0.85     # W at 1 m/s
    share = 0.268                              # pub (library site.md: rovers drive 26.8 % of the time)
    hotel = 71.3 + 150 + 200                   # sensors (pub) + controls 150 + masts/steering avg 200 (ours)
    kwh = (p_drive * share + hotel) * 10 / 1000
    return (f"battery (ours): drive {p_drive / 1000:.2f} kW at 1 m/s x {share:.1%} driving + hotel "
            f"{hotel:.0f} W over a 10 h shift = {kwh:.1f} kWh; at 80 % usable {kwh / 0.8:.1f} kWh, "
            f"~{kwh / 0.8 / 0.12:.0f} kg at 0.12 kWh/kg; energy a km does not change with speed")


def drive_note():
    m = 2440.0
    roll = 0.08 * m * G
    p_flat2 = roll * 2 / 0.85
    climb2 = (ENV["drive_force_hold"] + roll) * 2 / 0.85
    start2 = ENV["drive_force_start"] * 2 / 0.85
    grade_kept = (ENV["drive_power_peak"] * 0.85 / 2 - roll) / (m * G)
    return (f"drive at 2 m/s (der from run 327, 2,440 kg laden): flat {p_flat2 / 1000:.1f} kW, 15 % steady "
            f"{climb2 / 1000:.1f} kW, start up 15 % at 1 m/s^2 {start2 / 1000:.1f} kW; today's "
            f"{ENV['drive_power_peak'] / 1000:.1f} kW holds 2 m/s up to a {math.tan(math.asin(grade_kept)) * 100:.1f} % grade; "
            f"wheel torque unchanged (552 N m), 68 rpm")


def susp_note():
    m_corner = 2440.0 / 4
    f = 1.5
    k = m_corner * (2 * math.pi * f) ** 2
    c = 2 * 0.3 * math.sqrt(k * m_corner)
    stat = G / (2 * math.pi * f) ** 2
    return (f"suspension 1.5 Hz, zeta 0.3 (run 099's case; der): {k / 1000:.0f} kN/m and {c / 1000:.2f} kN s/m a corner "
            f"laden, static sag {stat * 1000:.0f} mm, travel >= +-100 mm for 100 mm steps; must lock for placing "
            f"(the 1.27 Hz across mode on tyres would fall below ~1 Hz: settle time open)")


def all_tables():
    parts = [
        ("limits", t_limits()),
        ("per_load", t_per_load()),
        ("thresholds", t_thresholds()),
        ("fleet", t_fleet()),
        ("reach", t_reach()),
        ("mass", t_mass()),
        ("trucks", t_trucks()),
        ("site", t_site()),
        ("notes", "\n".join("- " + n for n in (
            f"rover today {L:.2f} x {W:.2f} x {H:.2f} m, track {TRACK:.2f}, wheelbase {WB:.2f}, clearance "
            f"{CLEAR:.2f}: breakover {breakover_deg():.2f} deg; ramps: tilt deck 6.5 deg, 36 ft yard ramp "
            f"to a 60 in deck {ramp_deg(60 * IN, 30 * FT):.1f} deg, to a 52 in rise {ramp_deg(52 * IN, 30 * FT):.1f} deg",
            f"tie-down (49 CFR 393.110/106): a {L / FT:.1f} ft article needs >= 3 tiedowns, aggregate WLL >= "
            f"{M_TODAY / 2:,.0f} kg; 4 chains at 4 rated points (ours)",
            f"lifting from the side: load centre {W / 2:.2f} m ({W / 2 / IN:.1f} in); a 10,000 lb at 24 in "
            f"telehandler keeps ~{10000 * 24 / (W / 2 / IN):,.0f} lb (moment, der) against {M_TODAY / LB:,.0f} lb; "
            f"a 5,000 lb at 24 in forklift {5000 * 24 / (W / 2 / IN):,.0f} lb: too small",
            drive_note(), susp_note(), energy_note(),
            f"fleet model: N = ceil((t_cell + 2 drive(d) + place {PLACE} + exit {EXIT:.3f}) / interval); "
            f"drive(d) = d/v + v/a, a = {A_FIELD} m/s^2; t_cell J {IN_CELL_J}, at the gate {IN_CELL_GATE:.2f} "
            f"(ours: scaled with the cycle); unladen at the laden speed (site model)",
        ))),
    ]
    return parts


def main():
    parts = all_tables()
    text = "\n\n".join(f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" for k, v in parts)
    print(text)
    if "--check" in sys.argv:
        with open(os.path.join(HERE, "README.md")) as f:
            readme = f.read()
        bad = [k for k, v in parts if f"<!-- table:{k} -->\n{v}\n<!-- /table:{k} -->" not in readme]
        print("\nCHECK:", "README.md holds every table" if not bad else f"README.md differs: {bad}")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
