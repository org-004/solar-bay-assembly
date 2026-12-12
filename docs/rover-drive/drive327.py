"""Task 327: the rover's drive for the field's 15 % grade, laden, and its traction.

python3 -I docs/rover-drive/drive327.py   (stdlib, < 1 s; run from the repository's root)

Sizes the drive interfaces/rover_envelope.json records (drive_*), from the envelope's own
accel_travel and speed_travel, and checks the committed values against it. Masses: the scene's
(field_placement/placement_model.cc ServoOf(0): mass 1,500 + mast tops 60 + carriages 130 + wheels
100 + the 9-module bay 410.3 kg) plus what it does not carry: the steering units (run 162, 91 kg
at most), the reeved masts (run 179, ~20 kg), this drive (120 kg, ours from makers' data) and the
sensors (3.6 kg). Traction: Brixius (1987, ASAE 87-1622), published, for a 6.50-10 pneumatic tyre
(b 0.165 m, d 0.58 m, deflection 0.2: ours) at three cone indices (firm, medium, soft; ours).
Rolling resistance 0.08: J. Y. Wong, Theory of Ground Vehicles (car-size tyres, medium-hard soil).
"""

import json
import math
import os

G = 9.81
GRADE = 0.15
ROLL_R = 0.28  # m, 6.50-10 rolling radius (ours)
ETA = 0.85  # motor, inverter and gear (ours)
RUN140_DRIVE = 2500.0  # N, run 140's traction, the scene's kDriveForce
CRR = 0.08

with open(os.path.join("interfaces", "rover_envelope.json")) as f:
    DOC = json.load(f)
ENV = {x["name"]: x["value"] for x in DOC["fields"]}
SENS = sum(
    s["count"] * {f["name"]: f["value"] for f in s["fields"]}["mass"] for s in DOC["sensors"]
)

scene = 1500 + 60 + 130 + 100 + 410.3
drive_mass = 4 * 30.0
needed = scene + ENV["steering_added_mass_max"] + 20 + drive_mass + SENS
M = math.ceil(needed / 10) * 10
th = math.atan(GRADE)
W = M * G
N = W * math.cos(th)
hold = W * math.sin(th)
rr = CRR * N
acc = M * ENV["accel_travel"]
start = hold + rr + acc
p_peak = start * ENV["speed_travel"] / ETA
p140 = RUN140_DRIVE * ENV["speed_travel"] / ETA
out = {
    "drive_force_hold": hold,
    "drive_force_start": start,
    "drive_rolling_resistance": CRR,
    "drive_driven_wheel_load": N,
    "drive_traction_ratio_start": start / N,
    "drive_wheel_torque_peak": start * ROLL_R / 4,
    "drive_mass": drive_mass,
    "drive_added_mass_min": drive_mass * (1 - RUN140_DRIVE / start),
    "drive_added_mass_max": drive_mass,
    "drive_power_peak": p_peak,
    "drive_added_power_peak": p_peak - p140,
}
print(
    "sizing mass: scene %.1f + steering %.0f + reeving 20 + drive %.0f + sensors %.3f = %.1f -> %d kg"
    % (scene, ENV["steering_added_mass_max"], drive_mass, SENS, needed, M)
)
print(
    "15 %% grade: theta %.3f deg; hold %.0f N + rolling %.0f N + accel %.0f N = start %.0f N (%.2f x 2,500 N)"
    % (math.degrees(th), hold, rr, acc, start, start / RUN140_DRIVE)
)
print(
    "scene's DriveGradeForce (no carriages) %.0f N; with them %.0f N"
    % ((1500 + 60 + 410.3 + 100) * G * math.sin(th), scene * G * math.sin(th))
)
print(
    "traction: weight on 4 driven wheels %.0f N; ratio hold %.3f, start %.3f"
    % (N, hold / N, start / N)
)
print(
    "wheel: %.0f N m peak, %.0f N m climbing, %.1f rpm at %.1f m/s"
    % (
        start * ROLL_R / 4,
        (hold + rr) * ROLL_R / 4,
        ENV["speed_travel"] / ROLL_R * 60 / 2 / math.pi,
        ENV["speed_travel"],
    )
)
print(
    "power: peak %.0f W electrical (run 140's %.0f W; adds %.0f W); climbing steadily %.0f W"
    % (p_peak, p140, p_peak - p140, (hold + rr) * ENV["speed_travel"] / ETA)
)
b, d, defl, slip = 0.165, 0.58, 0.2, 0.2
for name, ci in (("firm", 1500e3), ("medium", 700e3), ("soft", 300e3)):
    bn = ci * b * d / (N / 4) * (1 + 5 * defl) / (1 + 3 * b / d)
    gtr = 0.88 * (1 - math.exp(-0.1 * bn)) * (1 - math.exp(-7.5 * slip)) + 0.04
    mrr = 1 / bn + 0.04
    need = (hold + mrr * N + acc) / N
    print(
        "Brixius %-6s CI %4.0f kPa: Bn %5.1f, rolling %.3f, gross traction at 20%% slip %.3f, start needs %.3f (%.2fx), "
        "steady climb needs %.3f" % (name, ci / 1e3, bn, mrr, gtr, need, gtr / need, hold / N + mrr)
    )
bad = []
for k, v in out.items():
    tol = 0.001 if k in ("drive_rolling_resistance", "drive_traction_ratio_start") else 0.5
    if abs(ENV[k] - v) > tol:
        bad.append("%s %.3f != %.3f" % (k, ENV[k], v))
print("envelope's drive fields:", "match" if not bad else "DIFFER: " + "; ".join(bad))
