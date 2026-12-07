"""Write rover_cell/layouts/rover_cell_v15.json (task 255): rover_cell_v14 (v42) with every
arm's track at its maker's published figures (Guedel TMF-3 for the KR 210s, TMF-1 for the
KR 20s and the KR 10; run 249): speed, acceleration, carriage mass and the drive's force
(track.force_n, track.carriage_kg; layout/layout_parts.h). The beams keep our masses.
Run from the repository's root; then make_m8.py rover_cell_v15.
Arguments: [name] [dir=OUT] [abb|hybrid|big|heavy] (abb: ABB's figures, IRBT 6004 / IRBT 2005, the
fallback; hybrid: Guedel's under the KR 210s, ABB's IRBT 2005 under the small arms; big:
Guedel's under the KR 210s, the small arms' tracks as they are, ours; heavy: Guedel's under
the KR 210s, TMF-1's figures for a robot of 12,000 N, 2.0 m/s and 3 m/s^2, under the small arms)."""
import json
import sys

D = "rover_cell/layouts/"
SRC = ("gudel.com, 'Linear tracks for robots / TMF', 'Stroke and drive data Typ {typ}' "
       "(run 249, 2026-12-06): {v} m/s, {a} m/s^2 for an articulated robot up to {load}; "
       "carriage {c} kg; drive force {f} ({why}). Beam {b} kg is still ours (mass_kg less the "
       "carriage). Stroke and beam box unchanged (task 255).")
# arm -> (typ, speed, accel, carriage kg, force N, load, force text)
GUDEL = {
    "big": ("TMF-3", 2.5, 3.0, 380.0, 10545.0, "20,000 N (ours 11.24 kN with tool and module)",
            "10,545 N", "71.6 Nm on a pinion of 42.66 mm a revolution: 71.6 x 2 pi / 0.04266"),
    "small": ("TMF-1", 3.0, 8.0, 78.0, 4350.0, "3,000 N (KR 20 with tool 2.60 kN)",
              "4,350 N", "Guedel's TMF-1 drive data as run 249 read it"),
}
ABB = {
    "big": ("IRBT 6004", 1.6, 2.0),
    "small": ("IRBT 2005", 2.0, 4.0),
}
TITLE = {
    "gudel": ("The rover cell, version 15: rover_cell_v14 (v42) with every arm's track at its "
              "maker's published speed, acceleration, carriage mass and drive force (Guedel "
              "TMF-3 under the KR 210s, TMF-1 under the KR 20s and the KR 10) (task 255)"),
    "hybrid": ("The rover cell, version 15: rover_cell_v14 (v42) with every arm's track at a "
               "maker's published figures: Guedel TMF-3 under the KR 210s (speed, acceleration, "
               "carriage, drive force), ABB IRBT 2005's speed and acceleration under the KR 20s "
               "and the KR 10 on Guedel TMF-1's carriage and drive force (task 255)"),
    "abb": ("The rover cell, version 15: rover_cell_v14 (v42) with every arm's track at ABB's "
            "published speed and acceleration (IRBT 6004 under the KR 210s, IRBT 2005 under the "
            "KR 20s and the KR 10) on Guedel's carriage masses and drive forces (task 255)"),
}
TITLE["big"] = ("The rover cell, version 15: rover_cell_v14 (v42) with the KR 210s' tracks at "
                "their maker's published speed, acceleration, carriage mass and drive force (Guedel "
                "TMF-3) (task 255)")
TITLE["heavy"] = ("The rover cell, version 15: rover_cell_v14 (v42) with every arm's track at its "
                  "maker's published figures, carriage mass and drive force: Guedel TMF-3 under "
                  "the KR 210s, TMF-1 at its figures for a 12,000 N robot under the KR 20s and the "
                  "KR 10 (task 255)")
SUMMARY = {
    "heavy": ("Task 255: rover_cell_v14 (v42) with each track's figures from its maker (basis "
              "vendor, run 249): the KR 210s' tracks a Guedel TMF-3, 2.5 m/s, 3.0 m/s^2, carriage "
              "380 kg, drive force 10,545 N (was ours: 1.5 m/s, 1.5 m/s^2, carriage 800 kg, 6,000 "
              "N); the KR 20s' and the KR 10's a TMF-1 at its figures for a robot of 12,000 N, "
              "2.0 m/s and 3 m/s^2, carriage 78 kg, drive force 4,350 N (was ours: 1.5 m/s, "
              "2.0 m/s^2, 30-55 kg, 6,000 N): at TMF-1's 8 m/s^2 (robot up to 3,000 N) and at "
              "ABB IRBT 2005's 4 m/s^2 physics found pin_arm_b's joint 1 and bolt_arm's joint 2 "
              "at their limits on bay 0 (task 255). Beams, strokes and stations unchanged. "),
    "big": ("Task 255: rover_cell_v14 (v42) with the KR 210s' tracks at their maker's figures "
            "(basis vendor, run 249): a Guedel TMF-3, 2.5 m/s, 3.0 m/s^2, carriage 380 kg, drive "
            "force 10,545 N (was ours: 1.5 m/s, 1.5 m/s^2, carriage 800 kg, 6,000 N). The KR 20s' "
            "and the KR 10's tracks stay ours (1.5 m/s, 2.0 m/s^2, 6,000 N): at Guedel TMF-1's "
            "8.0 m/s^2 and at ABB IRBT 2005's 4.0 m/s^2 physics found pin_arm_b's joint 1 and "
            "bolt_arm's joint 2 at their limits on bay 0 (task 255). Beams, strokes and stations "
            "unchanged. "),
    "gudel": ("Task 255: rover_cell_v14 (v42) with each track's figures from its maker (basis "
              "vendor, run 249): the KR 210s' tracks a Guedel TMF-3, 2.5 m/s, 3.0 m/s^2, carriage "
              "380 kg, drive force 10,545 N (was ours: 1.5 m/s, 1.5 m/s^2, carriage 800 kg, 6,000 "
              "N); the KR 20s' and the KR 10's a TMF-1, 3.0 m/s, 8.0 m/s^2, carriage 78 kg, drive "
              "force 4,350 N (was ours: 1.5 m/s, 2.0 m/s^2, 30-55 kg, 6,000 N). Beams, strokes "
              "and stations unchanged. "),
    "hybrid": ("Task 255: rover_cell_v14 (v42) with each track's figures from a maker (basis "
               "vendor, run 249): the KR 210s' tracks a Guedel TMF-3, 2.5 m/s, 3.0 m/s^2, carriage "
               "380 kg, drive force 10,545 N (was ours: 1.5 m/s, 1.5 m/s^2, carriage 800 kg, 6,000 "
               "N); the KR 20s' and the KR 10's at ABB IRBT 2005's 2.0 m/s and 4.0 m/s^2 (payload "
               "under 600 kg) on a Guedel TMF-1's carriage, 78 kg, and drive force, 4,350 N (was "
               "ours: 1.5 m/s, 2.0 m/s^2, 30-55 kg, 6,000 N): with TMF-1's 8.0 m/s^2 physics found "
               "10 of 177 steps of bay 0 over a motor's limit (task 255). Beams, strokes and "
               "stations unchanged. "),
    "abb": ("Task 255: rover_cell_v14 (v42) with each track at ABB's published figures (basis "
            "vendor, run 249): IRBT 6004 under the KR 210s, 1.6 m/s, 2.0 m/s^2; IRBT 2005 under "
            "the KR 20s and the KR 10, 2.0 m/s, 4.0 m/s^2 (payload under 600 kg); carriages and "
            "drive forces Guedel's (TMF-3 380 kg, 10,545 N; TMF-1 78 kg, 4,350 N). Beams, strokes "
            "and stations unchanged. "),
}
BIG = ("module_arm", "module_arm_a")
SMALL = ("pin_arm_a", "pin_arm_b", "pin_arm_c", "bolt_arm")


def main(argv):
    args = [a for a in argv[1:] if "=" not in a and a not in ("abb", "hybrid", "big", "heavy")]
    name = args[0] if args else "rover_cell_v15"
    out = [a.split("=", 1)[1] for a in argv[1:] if a.startswith("dir=")]
    d = out[0] + "/" if out else D
    which = next((w for w in ("abb", "hybrid", "big", "heavy") if w in argv), "gudel")
    L = json.load(open(D + "rover_cell_v14.json"))
    L["name"] = name
    L["title"] = TITLE[which]
    L["summary"] = SUMMARY[which] + L["summary"]
    seen = set()
    for a in L["arms"]:
        t = a.get("track")
        if not t:
            continue
        kind = "big" if a["name"] in BIG else "small"
        assert a["name"] in BIG + SMALL, a["name"]
        if which == "big" and kind == "small":
            seen.add(a["name"])
            continue
        beam = t["mass_kg"] / 2.0
        typ, v, acc, c, f, load, ftext, why = GUDEL[kind]
        abb = which == "abb" or (which == "hybrid" and kind == "small")
        if abb:
            typ, v, acc = ABB[kind]
        if which == "heavy" and kind == "small":
            v, acc = 2.0, 3.0
            load = "12,000 N static (TMF-1's derated figure; at 3,000 N it is 3.0 m/s, 8 m/s^2)"
        t["speed"] = v
        t["accel"] = acc
        t["mass_kg"] = beam + c
        t["carriage_kg"] = c
        t["force_n"] = f
        t["basis"] = "vendor"
        t["source"] = SRC.format(typ=typ, v=v, a=acc, load=load, c=c, f=ftext, why=why, b=beam)
        if abb:
            t["source"] = ("ABB {typ} (run 249: IRBT X004 Datasheet 01.2018; IRBT2005 product "
                           "presentation slide 24): {v} m/s, {a} m/s^2. Carriage and drive force "
                           "Guedel's: {s}").format(typ=typ, v=v, a=acc, s=t["source"])
        seen.add(a["name"])
    assert seen == set(BIG + SMALL), seen
    with open(d + name + ".json", "w") as fh:
        json.dump(L, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("wrote", d + name + ".json")


if __name__ == "__main__":
    main(sys.argv)
