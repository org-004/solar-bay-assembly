r"""witness_gen.py: the witness generator, which answers each anchor set with its witness.

    python3 layout_gen/bench/witness_gen.py --set SET.json --out DIR [--root ROOT]

Copies layouts/<witness>.json of ROOT (default: this repository) to
DIR/layout.json, name and all, with one repair: a tool's last box that ends
short of its working point (the gripper's cups, 1 mm short in every committed
two-rack and rover layout) is extended to end there, as the harness requires (R8, run
103; run 101 made the same repair). It writes the sidecar
DIR/generator.json with 0 dollars and 0 checker calls. A set with no witness in
witnesses.json (constraint-set/0) or witnesses_1.json (/1) gets no layout and
exit 1: it proves the harness, not a method.
"""

import argparse
import json
import os
import sys

import conform

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=os.path.normpath(os.path.join(HERE, "..", "..")))
    a = ap.parse_args(argv)
    with open(a.set, encoding="utf-8") as f:
        set_id = json.load(f)["id"]
    witness = None
    for name in ("witnesses.json", "witnesses_1.json"):  # constraint-set/0 and /1
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            witness = witness or json.load(f)["sets"].get(set_id)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "generator.json"), "w", encoding="utf-8") as f:
        json.dump({"generator": "witness_gen", "dollars": 0.0, "checker_calls": 0}, f)
        f.write("\n")
    if witness is None:
        print("witness_gen.py: %s has no witness" % set_id, file=sys.stderr)
        return 1
    with open(os.path.join(a.root, "layouts", witness["layout"] + ".json"), encoding="utf-8") as f:
        lay = json.load(f)
    conform.reach_working_points(lay)
    with open(os.path.join(a.out, "layout.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(lay, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
