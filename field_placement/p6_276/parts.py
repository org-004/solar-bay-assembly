"""Task 276, R1: P6's trace (P6_TRACE) grouped into the slide's parts; prints each part's seconds and the sum."""
import sys
N = ["approach","accel","v_free","v_entry","v_junction","v_cruise","v_preseat","v_seat","brake_entry","brake_preseat","brake_seat","brake_cam","force_scaled","touched","stall_confirm"]
for path in sys.argv[1:]:
    rows = [l.split() for l in open(path)][1:]
    rows = [(float(r[0]), int(r[1]), float(r[2]), float(r[3])) for r in rows]
    g = {k: 0.0 for k in ["1 ramp 0 -> entry speed", "2 lead-in at entry speed", "3 ramp entry -> cruise",
                          "4 cruise", "5 brake cruise -> seat speed", "6 seat creep to camera band", "7 stall confirm / force"]}
    seen_entry = seen_cruise = seen_brake = False
    for i in range(1, len(rows)):
        dt = rows[i][0] - rows[i - 1][0]
        p = N[rows[i][1]]
        if p in ("v_entry", "v_junction", "brake_entry"): seen_entry = True
        if p == "v_cruise": seen_cruise = True
        if p.startswith("brake_seat") or p.startswith("brake_preseat") or p == "v_preseat": seen_brake = True
        if p in ("stall_confirm",) or (p == "force_scaled" and seen_brake): k = "7 stall confirm / force"
        elif p in ("v_seat", "touched", "brake_cam"): k = "6 seat creep to camera band"
        elif seen_brake: k = "5 brake cruise -> seat speed"
        elif p == "v_cruise": k = "4 cruise"
        elif p == "accel" and not seen_entry: k = "1 ramp 0 -> entry speed"
        elif p == "accel" and rows[i][2] > 0.0085 and not seen_cruise: k = "3 ramp entry -> cruise"
        elif p == "accel" and seen_cruise: k = "4 cruise"
        else: k = "2 lead-in at entry speed"
        g[k] += dt
    # the first step of P6 (from P6's start to the first logged step)
    tot = sum(g.values())
    print(path.split("/")[-1], " ".join("%s=%.3f" % (k[2:], v) for k, v in g.items()), "sum %.4f (trace %.4f-%.4f)" % (tot, rows[0][0], rows[-1][0]))
