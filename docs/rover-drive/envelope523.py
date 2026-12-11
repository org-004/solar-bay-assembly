"""Task 523: the owner withdrew task 486's sun structures J (38.8 kg) and F (18.8 kg) on 2026-12-11 (the joint is
assumed readable; directives/objectives.md, Program 3). They come off the rover and out of
interfaces/rover_envelope.json; the drive and battery stay as task 486 sized them for the rover with J and F
(envelope486.py), so they keep a margin, printed here. Nothing is re-sized.

python3 -I docs/rover-drive/envelope523.py           # prints the before / after table and the fields it sets (~3 s)
python3 -I docs/rover-drive/envelope523.py --check   # exit 0 only if the envelope holds every field (486's, less
                                                     # J and F, with this task's) and the margins hold

Run from the repository's root, as envelope486.py (numpy, scipy; the same fetched commits). The margins are
run 360's own functions (drive360.py's energy, envelope362.py's shortfall and 327's start on 15 %) at the lighter
rover with 486's drive bill and 486's battery string held. Output in envelope523_output.txt.
"""
import importlib.util
import json
import math
import os
import sys

ROOT = os.getcwd()
HERE = os.path.join(ROOT, "docs", "rover-drive")
G = 9.81


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


B = _load(os.path.join(HERE, "envelope486.py"), "envelope486")     # task 486: the before, and the drive kept
N, D = B.N, B.N.D

OFF = B.SHROUD_J + B.SHROUD_F                       # 57.6 kg, task 441's figures (ours), withdrawn
M_EMPTY = B.M_EMPTY - OFF                           # on 362's converge (the battery in whole modules)
M_LADEN = B.M_LADEN - OFF                           # with the 9-module bay
GATE = 2600.0                                       # kg, one rover without its bay (the manager's, program 3)

# The drive kept: 486's start force on the lighter laden rover, up 15 % (327's start: hold + rolling 0.08 N + m a).
F_START = N.S_NEW["start"]
S_NOW = N.start327(M_LADEN)
A_START = (F_START - S_NOW["hold"] - 0.08 * S_NOW["n"]) / M_LADEN
# The battery kept (486's 21s17p string, its charge power): run 360's cycle energy at the lighter rover with 486's
# drive bill, and 362's shortfall over the shift (every cycle's shortfall summed plus a cycle's reserve).
EN = D.energy(M_EMPTY, D.V, N.BILL)
CH = N.CHOSEN
SHORT = math.ceil(EN["n"]) * max(0.0, EN["cycle"] - CH["p"] * N.T_CH / 3600) + EN["cycle"]
DEFL_RATIO = M_LADEN * G / 4 / B.E.K_DESIGN / B.E.SECTION_H


def fields():
    """The envelope's fields after this task: 486's, less J's and F's, with mass_counted and the tyre's deflection
    at the lighter rover (the drive's and battery's sizing fields stay 486's)."""
    f = B.fields()
    for k in ("shroud_joint_mass", "shroud_far_mass", "shroud_added_mass", "shroud_close_time"):
        del f[k]
    f["mass_counted"] = round(B.COUNTED_FIXED + f["drive_added_mass_max"] + f["sensors_mass"] + f["battery_added_mass"], 1)
    f["tyre_deflection_ratio"] = round(DEFL_RATIO, 3)
    return f


def table():
    f0 = B.fields()
    f = fields()
    rows = [
        ("on the rover for the sun", f"J {B.SHROUD_J} + F {B.SHROUD_F} = {OFF:.1f} kg", "nothing"),
        ("mass_counted (the envelope's fields summed)", f"{f0['mass_counted']:,.1f} kg", f"**{f['mass_counted']:,.1f} kg**"),
        ("gate: one rover <= 2,600 kg without its bay", f"margin {GATE - f0['mass_counted']:.1f} kg",
         f"**margin {GATE - f['mass_counted']:.1f} kg** ({GATE - M_EMPTY:.1f} on 362's converged {M_EMPTY:,.1f})"),
        ("laden with the 9 (as the drive is sized / now)", f"{B.M_LADEN:,.1f} kg", f"{M_LADEN:,.1f} kg"),
        ("start up 15 %: force kept, acceleration (accel_travel 1.0)", f"{F_START:,.1f} N, 1.000 m/s^2",
         f"{F_START:,.1f} N, **{A_START:.3f} m/s^2** (margin {A_START - 1.0:+.3f}; {S_NOW['start']:,.1f} N needed for 1.0)"),
        ("hold on 15 %, laden", f"{N.S_NEW['hold']:,.1f} N", f"{S_NOW['hold']:,.1f} N"),
        ("battery: cycle energy, shift need of usable (21s17p kept)",
         f"{N.EN['cycle']:.3f} kWh, {CH['short']:.2f} of {CH['usable']:.2f} kWh (margin {CH['usable'] - CH['short']:.2f})",
         f"{EN['cycle']:.3f} kWh, **{SHORT:.2f} of {CH['usable']:.2f} kWh (margin {CH['usable'] - SHORT:.2f} kWh, "
         f"{100 * (CH['usable'] - SHORT) / CH['usable']:.1f} %)**"),
        ("tyre deflection, laden (of 160.8 mm)", f"{f0['tyre_deflection_ratio']:.3f}", f"{f['tyre_deflection_ratio']:.3f}"),
    ]
    out = ["| R2 | before (486, with J and F) | after (523, without) |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    return "\n".join(out)


def main():
    print("<!-- table:r2 -->\n" + table() + "\n<!-- /table:r2 -->")
    f = fields()
    print("\nfields:")
    for k, v in f.items():
        print(f"  {k} = {v:g}")
    if "--check" in sys.argv:
        with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as fh:
            doc = json.load(fh)
        env = {x["name"]: x["value"] for x in doc["fields"]}
        bad = [f"{k} {env.get(k)} != {v:g}" for k, v in f.items()
               if env.get(k) is None or abs(env[k] - v) > 1e-6 * max(1.0, abs(env[k]))]
        bad += [f"{k} is still in the envelope" for k in env if k.startswith("shroud")]
        if f["mass_counted"] > GATE:
            bad.append("the rover is over the gate")
        if A_START < 1.0:
            bad.append("the kept drive does not start the rover at 1.0 m/s^2")
        if SHORT > CH["usable"]:
            bad.append("the kept battery does not hold the shift")
        print("\ncheck:", "the envelope holds every figure" if not bad else "DIFFER: " + "; ".join(bad))
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
