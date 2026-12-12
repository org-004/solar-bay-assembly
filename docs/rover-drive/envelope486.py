"""Task 486: the sun shrouds (task 441: J 38.8 kg, F 18.8 kg), the Mech-Eye PRO S for P1 (task 439's F2: 1.6 kg in place of
the Zivid's 1.0) and task 434's lashing eyes (12.5 kg, not sized for) on the rover, the drive and battery re-sized for them,
and the AF302's width in service, into interfaces/rover_envelope.json.

python3 -I docs/rover-drive/envelope486.py           # prints the before / after table and every field (~3 s)
python3 -I docs/rover-drive/envelope486.py --check   # exit 0 only if the envelope holds every field printed

Run from the repository's root, as envelope379.py (numpy, scipy; the same fetched commits). The drive and battery are task
362's envelope362.py re-converged as envelope379.py does it (`drive_at`), on 379's rover plus the eyes, the shrouds and the
PRO S's extra 0.6 kg: the drive starts the laden rover up 15 % at the envelope's 1.0 m/s^2 again (R2: re-sized, not a
lower start accepted). The suspension's ride figures stay 379's (simulated at 2,445 kg; not re-run). Output in
envelope486_output.txt. Basis marks as in the envelope: pub, der, ours.
"""

import importlib.util
import json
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


E = _load(os.path.join(HERE, "envelope379.py"), "envelope379")  # task 379: the before

# ---------------------------------------------------------------- what this task adds (kg)
EYES = 12.5  # task 434: 4 lashing eyes and doublers (in mass_counted, never in the drive's sizing)
SHROUD_J, SHROUD_F = (
    38.8,
    18.8,
)  # task 441 R4 (ours): J frame 6.1, skin 3.9, brushes 2.2, cap blinds 5.0, posts 4.0, skirts
# 4.0, tray 4.0, boom 6.0, +10 %; F frame 3.1, skin 1.2, brushes 1.6, boom and rail 8.3, slide 3.0, +10 %
PRO_S, ZIVID = 1.6, 1.0  # pub: Mech-Eye PRO S 1.6 kg (439 F2; 421), Zivid 2+ M60 1.0 kg (327)
ADDED = EYES + SHROUD_J + SHROUD_F + (PRO_S - ZIVID)
SHROUD_CLOSE = 0.45  # s, ours (441 R3): 0.225 m of skirt at 0.5 m/s; the tray's 0.30 m alongside
CAPTURE = 0.6  # s, pub (439 F2): the PRO S captures in 0.3-0.6 s; the upper end taken
LUX = 80000.0  # lux, pub: the maker's field test at 1 m (sensing.md; 439)
SENSORS_MASS = 0.042 + 2 * 1.3 + PRO_S
W_SERVICE = E.W_SERVICE  # m, pub: the AF302's section width, maximum in service (379)

N = E.drive_at(E.R_ROLL, E.DM + ADDED, "envelope362_at_486")
M_EMPTY, M_LADEN = N.M_ROVER, N.M_LADEN
B0, B1, S0, S1 = E.N.BILL, N.BILL, E.N.S_NEW, N.S_NEW
A_OLD = S0["start"] / M_LADEN - (
    S1["start"] / M_LADEN - 1.0
)  # the old force on the new laden rover (m/s^2)
DEFL_RATIO = M_LADEN * G / 4 / E.K_DESIGN / E.SECTION_H


# mass + steering_added_mass_max + suspension_added_mass + frame_added_mass + tie_down_added_mass, unchanged
COUNTED_FIXED = 1500.0 + 91.0 + 109.5 + 310.0 + EYES


def fields():
    f = {k: N.rounded(k, v) for k, v in N.FIELDS.items()}
    f.update(
        {
            "tyre_deflection_ratio": round(DEFL_RATIO, 3),
            "tyre_section_width_max": W_SERVICE,
            "sensors_mass": round(SENSORS_MASS, 3),
            "shroud_joint_mass": SHROUD_J,
            "shroud_far_mass": SHROUD_F,
            "shroud_added_mass": round(SHROUD_J + SHROUD_F, 1),
            "shroud_close_time": SHROUD_CLOSE,
        }
    )
    # mass_counted is the sum of the envelope's fields (its definition); 362's converge counts M_EMPTY.
    f["mass_counted"] = round(
        COUNTED_FIXED
        + f["drive_added_mass_max"]
        + f["sensors_mass"]
        + f["battery_added_mass"]
        + f["shroud_added_mass"],
        1,
    )
    return f


def table():
    rows = [
        (
            "added on 379's rover",
            "-",
            f"eyes {EYES} + J {SHROUD_J} + F {SHROUD_F} + PRO S over Zivid {PRO_S - ZIVID:.1f} = {ADDED:.1f} kg",
        ),
        (
            "rover everything counted / laden with the 9",
            f"{E.M_EMPTY:,.1f} / {E.M_LADEN:,.1f} kg (eyes: 2,457.5 / 2,867.8)",
            f"**{M_EMPTY:,.1f} / {M_LADEN:,.1f} kg**",
        ),
        (
            "start up 15 % at 1.0 m/s^2 (drive_force_start)",
            f"{S0['start']:,.1f} N",
            f"**{S1['start']:,.1f} N** (the old force gives {A_OLD:.3f} m/s^2 on the new rover)",
        ),
        ("wheel torque peak", f"{S0['torque']:,.1f} N m", f"{S1['torque']:,.1f} N m"),
        (
            "motor torque cont. / peak (S1 18.5, 1.5x 27.75)",
            f"{B0['t_m_cont']:.1f} / {B0['t_m_peak']:.1f} N m",
            f"{B1['t_m_cont']:.1f} / {B1['t_m_peak']:.1f} N m: "
            + ("fits" if B1["ok"] else "DOES NOT FIT"),
        ),
        (
            "power peak / continuous",
            f"{B0['p_peak']:,.0f} / {B0['p_cont']:,.0f} W",
            f"{B1['p_peak']:,.0f} / {B1['p_cont']:,.0f} W",
        ),
        ("drive mass", f"{B0['mass']:.1f} kg", f"{B1['mass']:.1f} kg"),
        (
            "battery: strings, mass, shift need of usable",
            f"{E.N.CHOSEN['par']}, {E.N.CHOSEN['kg']:.1f} kg",
            f"{N.CHOSEN['par']}, {N.CHOSEN['kg']:.1f} kg, {N.CHOSEN['short']:.2f} of {N.CHOSEN['usable']:.2f} kWh",
        ),
        (
            "mass_counted (the envelope's fields summed)",
            "2,457.5 kg",
            f"**{fields()['mass_counted']:,.1f} kg**",
        ),
        (
            "gate: one rover <= 2,600 kg without its bay",
            "margin 142.5 kg",
            f"**margin {2600 - fields()['mass_counted']:.1f} kg** ({2600 - M_EMPTY:.1f} on 362's converged {M_EMPTY:,.1f})",
        ),
    ]
    out = ["| R2 | before (379 + 434's eyes) | after (486) |", "|---|---|---|"]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    return "\n".join(out)


def main():
    print("<!-- table:r2 -->\n" + table() + "\n<!-- /table:r2 -->")
    f = fields()
    print("\nfields:")
    for k, v in f.items():
        print(f"  {k} = {v:g}")
    print(
        f"  snapshot_camera.mass = {PRO_S:g}\n  snapshot_camera.capture_time = {CAPTURE:g}\n  snapshot_camera.light_rating = {LUX:g}"
    )
    if "--check" in sys.argv:
        with open(os.path.join(ROOT, "interfaces", "rover_envelope.json")) as fh:
            doc = json.load(fh)
        env = {x["name"]: x["value"] for x in doc["fields"]}
        cam = {
            x["name"]: x["value"]
            for s in doc["sensors"]
            if s["name"] == "snapshot_camera"
            for x in s["fields"]
        }
        f.update(
            {
                "snapshot_camera.mass": PRO_S,
                "snapshot_camera.capture_time": CAPTURE,
                "snapshot_camera.light_rating": LUX,
            }
        )
        env.update({"snapshot_camera." + k: v for k, v in cam.items()})
        bad = [
            f"{k} {env.get(k)} != {v:g}"
            for k, v in f.items()
            if env.get(k) is None or abs(env[k] - v) > 1e-6 * max(1.0, abs(env[k]))
        ]
        if not B1["ok"]:
            bad.append("the motor does not fit")
        if max(M_EMPTY, f["mass_counted"]) > 2600:
            bad.append("the rover is over the gate")
        print(
            "\ncheck:",
            "the envelope holds every figure" if not bad else "DIFFER: " + "; ".join(bad),
        )
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
