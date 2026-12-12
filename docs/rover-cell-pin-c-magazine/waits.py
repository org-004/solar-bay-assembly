"""Per bay of a plan: stage 1's span, module_arm_a's wait for a pin magazine take and park before
module 0's set, when module 0's set ends (seconds after the bay's clamp ends), pin_arm_c's waits for
another arm to pass before its first magazine take, and module_arm's waits for pin_arm_c to pass in
stage 1 (task 267). python3 -I waits.py <plan.json>...
"""

import json
import sys

for f in sys.argv[1:]:
    p = json.load(open(f))
    arms = {a["name"]: a["segments"] for a in p["arms"]}
    clamps = [e for e in p["events"] if e["kind"] == "clamp"]
    for b, c in enumerate(clamps):
        t0 = c["t1"]
        end = min(e["t0"] for e in p["events"] if e["kind"] == "transfer" and e["bay"] == b)

        def waits(arm, word, lo=t0 - 10):
            return sum(
                s["t1"] - s["t0"]
                for s in arms[arm]
                if s["kind"] == "wait" and word in s.get("reason", "") and lo <= s["t0"] < end
            )

        mag = waits("module_arm_a", "pin magazine")
        works = [s for s in arms["module_arm_a"] if s["kind"] == "work" and s["t0"] >= t0 - 10]
        print(
            "%s bay %d: stage 1 %.2f s; module_arm_a waits %.2f s for a magazine; module 0's set ends "
            "%.2f s after the clamp; pin_arm_c waits %.2f s for an arm to pass; module_arm waits %.2f s "
            "for pin_arm_c to pass"
            % (
                f.split("/")[-1],
                b,
                end - t0,
                mag,
                works[1]["t1"] - t0,
                waits("pin_arm_c", "to pass"),
                waits("module_arm", "pin_arm_c to pass"),
            )
        )
