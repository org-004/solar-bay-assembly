#!/bin/bash
# Each gated arm's worst motor torque ratio over every bay of a plan, as the
# gate reads it (layout:torque_steps, no --smooth-legs): "<arm> <model> <ratio>"
# lines into PLAN_DIR/<layout>_s<seed>.torque, for table.py.
#   bazel build --config=agent //layout:torque_steps
#   docs/rover-cell-transfer-rules/torque.sh LAYOUT_DIR PLAN_DIR <layout>_s<seed>...
set -e
ld=$(realpath "$1"); pd=$(realpath "$2"); shift 2
cd "${TORQUE_BIN:-$(dirname "$0")/../../bazel-bin/layout}/torque_steps.runfiles/_main"
for p in "$@"; do
  n=${p%_s*}; tmp=$(mktemp -d)
  ln -s "$pd/$p.json" "$tmp/$n.json"
  LAYOUT_DIR=$ld PLAN_DIR=$tmp ../../torque_steps "$n" | python3 -I -c '
import json, sys
lay = json.load(open(sys.argv[1]))
model = {a["name"]: a["model"] for a in lay["arms"]}
worst = {}
for line in sys.stdin:
    s = json.loads(line)
    worst[s["arm"]] = max(worst.get(s["arm"], 0.0), max(s["ratio"]))
for a, r in worst.items():
    print(a, model[a], f"{r:.6f}")' "$ld/$n.json" > "$pd/$p.torque"
  rm -r "$tmp"
done
