"""Write rover_cell_v15 into docs/rover-cell-small-tracks/layouts/ (task 264): task 255's layouts (docs/rover-cell-tracks/make_tracks.py) with
task 264's remedy for the small arms' tracks, or the separating variants of its R1.
Run from the repository's root; then make_m8.py rover_cell_v15 in a tree whose rover_cell/layouts is
that directory. Not into rover_cell/layouts: main's rover_cell_v15 is v43 (task 262), another layout.
Arguments: [name] [dir=OUT] VARIANT, VARIANT one of
  remedy   Guedel everywhere (TMF-3 under the KR 210s, TMF-1 under the KR 20s and the KR 10), and
           on the four small arms move_servo_inertia and on their tracks overtravel_m 0.01;
  small    the remedy without TMF-3: the KR 210s' tracks stay ours, as v42;
  a        255's (a): v42 with the small arms' tracks on TMF-1's carriage (78 kg) and force
           (4,350 N) at our 1.5 m/s and 2.0 m/s^2;
  b        255's (b): v42 with the small arms' tracks at ABB IRBT 2005's 2.0 m/s and 4.0 m/s^2 on
           our carriage and 6,000 N (no carriage_kg, no force_n)."""

import json
import subprocess
import sys

D = "rover_cell/layouts/"
OUT = "docs/rover-cell-small-tracks/layouts/"
SMALL = ("pin_arm_a", "pin_arm_b", "pin_arm_c", "bolt_arm")
OVERTRAVEL = 0.01
REMEDY = (
    " Task 264: on the KR 20s and the KR 10, move_servo_inertia (their moves and legs timed, "
    "and gated, with the physics servos' h kv qdd counted) and overtravel_m 0.01 on their "
    "tracks (the stops 10 mm beyond the stroke: they wait at a stroke's end)."
)


def main(argv):
    args = [a for a in argv[1:] if "=" not in a]
    variant = args[-1]
    name = args[0] if len(args) > 1 else "rover_cell_v15"
    out = [a.split("=", 1)[1] for a in argv[1:] if a.startswith("dir=")]
    d = out[0] + "/" if out else OUT
    base = {"remedy": [], "small": [], "a": None, "b": None}[variant]
    if base is not None:
        subprocess.run(
            [sys.executable, "-I", "docs/rover-cell-tracks/make_tracks.py", name, "dir=" + d],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        L = json.load(open(d + name + ".json"))
        if variant == "small":
            v14 = {a["name"]: a for a in json.load(open(D + "rover_cell_v14.json"))["arms"]}
            for a in L["arms"]:
                if a["name"] not in SMALL and a.get("track"):
                    a["track"] = v14[a["name"]]["track"]
            L["title"] = L["title"].replace(
                "every arm's track", "the KR 20s' and the KR 10's tracks"
            )
        for a in L["arms"]:
            if a["name"] in SMALL:
                a["move_servo_inertia"] = True
                a["track"]["overtravel_m"] = OVERTRAVEL
        L["summary"] = L["summary"].replace(" Beams, strokes", REMEDY + " Beams, strokes", 1)
    else:
        L = json.load(open(D + "rover_cell_v14.json"))
        L["name"] = name
        for a in L["arms"]:
            if a["name"] not in SMALL:
                continue
            t = a["track"]
            if variant == "a":
                t["carriage_kg"] = 78.0
                t["mass_kg"] = t["mass_kg"] / 2.0 + 78.0
                t["force_n"] = 4350.0
            else:
                t["speed"], t["accel"] = 2.0, 4.0
        L["title"] = "Task 264's separating variant (%s) of rover_cell_v14" % variant
        L["summary"] = (
            ("Task 264, R1 variant %s: rover_cell_v14 (v42) with the small arms' tracks " % variant)
            + (
                "on Guedel TMF-1's carriage (78 kg) and drive force (4,350 N) at our 1.5 m/s and 2.0 m/s^2. "
                if variant == "a"
                else "at ABB IRBT 2005's 2.0 m/s and 4.0 m/s^2 on our carriage and 6,000 N. "
            )
            + L["summary"]
        )
    with open(d + name + ".json", "w") as fh:
        json.dump(L, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("wrote", d + name + ".json", variant)


if __name__ == "__main__":
    main(sys.argv)
