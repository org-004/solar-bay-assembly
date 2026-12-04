r"""map.py: run 157's map of constraint-set/1 sets: shown, refuted or open, and the deciding move.

    python3 layout_gen/rover/probes_157/map.py                       # the 30 public sets
    python3 layout_gen/rover/probes_157/map.py --held-out-seed 157157

Reads only the sets' figures. A set is
  shown    when generate.py (run 150) builds it from moves shown on b9927f6
           (restatements alone, or a combination the generator full-checks:
           ANSWERED_150 lists the public ones its harness run passed);
  refuted  when a figure lies past an extreme run 157 refuted (REFUTED);
  open     otherwise, with the moves it lacks; each is named with whose
           dimension it is (task 156: arm count, arm models, port sides;
           run 157: the lane, the margins, the tube's height).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "bench"))

import draw_1  # noqa: E402
import generate  # noqa: E402

# Public sets run 150's harness run answered (layout_gen/rover/README.md, "Score (run 150)").
ANSWERED_150 = {"rv_%03d" % i for i in range(11)} | {"rv_011", "rv_015", "rv_019"}
# Run 157 (README.md here): extremes refuted with today's parts and bay.
REFUTED = [
    (lambda cs: cs["margins"]["clearance_m"] > 0.0258 + 1e-9,
     "clearance above 25.8 mm: a nose that holds the 6.35 mm pin is 25.8 mm from the next "
     "module's flange at the tightest hole (26.4 mm for a round nose)"),
    (lambda cs: cs["base"]["lane_m"] > 4.3 + 1e-9,
     "lane above 4.3 m with the module arm on a platform: the KR 210 R2700-2 is 20 to 44 mm "
     "short at 4.5 m (open with a module arm inside the portal, untried)"),
]
OWNER_156 = ("fewer_arms", "no_kr20", "no_kr10", "no_ur10e", "tubes_port", "bays_port",
             "modules_port", "rails_port", "pins_port")


def classify(cs):
    lay, template, need, missing = generate.build(cs)
    for test, why in REFUTED:
        if test(cs):
            return "refuted", why
    if lay is not None:
        combo = generate.combination(need)
        if not combo or cs["id"] in ANSWERED_150:
            return "shown", "run 150's generator" + (" (restatements)" if not combo else "")
        return "shown?", "built from shown moves; needs its full check: " + ", ".join(combo)
    # Run 157 built lane 4.2 m with the tube at 1.75 m (r157_lane_4_2_tube_1_75).
    missing = [m for m in missing if not (m.startswith("lane_wider 4.2 (") and
                                          cs["tube"]["axis_z_m"][0] <= 1.75 + 1e-9)]
    owners = sorted({"156" if m.split()[0] in OWNER_156 else "157" for m in missing})
    return "open", "%s (task %s)" % ("; ".join(missing), "/".join(owners))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--held-out-seed", type=int, default=None)
    a = ap.parse_args(argv)
    if a.held_out_seed is None:
        sets = [json.load(open(os.path.join(draw_1.SETS_DIR, f), encoding="utf-8"))
                for f in sorted(os.listdir(draw_1.SETS_DIR)) if f.endswith(".json")]
    else:
        sets = draw_1.held_out_sets(a.held_out_seed)
    print("| Set | Answer | Deciding move |\n|---|---|---|")
    for cs in sets:
        verdict, why = classify(cs)
        print("| `%s` | %s | %s |" % (cs["id"], verdict, why))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
