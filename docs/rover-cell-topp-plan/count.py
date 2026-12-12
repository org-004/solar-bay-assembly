import json, sys

p = json.load(open(sys.argv[1]))
n = 0
opt = 0
fb = []
for a in p["arms"]:
    for s in a["segments"]:
        if s["kind"] != "move" or len(s["path"]) < 2 or s["planned_s"] <= 0:
            continue
        n += 1
        if s.get("path_speed"):
            opt += 1
        else:
            fb.append((a["name"], s["step"], s["planned_s"], s.get("speed_scale", 1)))
print(sys.argv[1].split("/")[-1], "moves", n, "time-optimal", opt, "other", fb[:5])
