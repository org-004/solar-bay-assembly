import json, sys

r = json.load(open(sys.argv[1]))
k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
steps = [s for t in r["takes"] for s in t["steps"]] + r["arm_steps"]
cnt = [s for s in steps if s.get("counted")]
print(
    "steps",
    len(steps),
    "counted",
    len(cnt),
    "not counted",
    [
        (s["arm"], s["number"], s["what"][:30], round(s["least_clearance_m"], 6))
        for s in steps
        if not s.get("counted")
    ][:8],
)
print("counted_s", r.get("counted_s"))
cl = sorted(steps, key=lambda s: s["least_clearance_m"])[:3]
for s in cl:
    print(
        "clear %.6f plan %.6f %s %d %s"
        % (
            s["least_clearance_m"],
            s["plan_least_clearance_m"],
            s["arm"],
            s["number"],
            s["what"][:40],
        )
    )
pk = sorted(
    steps,
    key=lambda s: -max(x * (k if j < 6 else 1) for j, x in enumerate(s["torque_ratio"] or [0])),
)[:3]
for s in pk:
    print(
        "peak %.4f %s %d"
        % (
            max(x * (k if j < 6 else 1) for j, x in enumerate(s["torque_ratio"])),
            s["arm"],
            s["number"],
        )
    )
