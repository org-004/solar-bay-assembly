"""Run 176, R3: round tubes that carry the 8-module bay's 9.472 m span at the
reference wind. Reference (run 174): 9.198 m span on 124 x 4.0 at u 1.0; the
bending moment goes as span^2, so 9.472 m needs S >= (9.472/9.198)^2 S(124x4.0).
The task gives the need as S >= 46,300 mm^3. Elastic section modulus of the
nominal section; A500 HSS are designed on 0.93 x nominal wall (AISC), shown too.
python3 -I docs/r176/tubes176.py   (stdlib, < 1 s)."""
import math

RHO = 7864.0
REF_S = None


def S(od, t):  # mm^3, elastic
    d = od - 2 * t
    return math.pi / 32 * (od ** 4 - d ** 4) / od


def kg_m(od, t):
    return math.pi * (od - t) * t * 1e-6 * RHO


def bay_kg(od, t):  # 8-module bay: tube 9.472 m + 9 rails 2.35 + 8 modules 32.4
    return kg_m(od, t) * 9.472 + 9 * 2.35 + 8 * 32.4


ref = S(124, 4.0)
need = ref * (9.472 / 9.198) ** 2
print(f"S(124 x 4.0) = {ref:,.0f} mm^3; 9.472 m needs {need:,.0f} (by span^2; the task's figure 46,300)")
for t in (4.0, 4.28, 4.3, 4.5):
    print(f"  124 x {t}: S {S(124, t):,.0f}  u {need / S(124, t):.3f}  bay {bay_kg(124, t):.1f} kg")
IN = 25.4
CANDS = [
    # label, OD mm, wall mm, source
    ("Atlas (Zekelman) HSS 5.000 x 0.125", 5 * IN, 0.125 * IN, "Atlas Tube capability chart, rounds (rev Jan 2020)"),
    ("Atlas (Zekelman) HSS 5.000 x 0.134", 5 * IN, 0.134 * IN, "as above"),
    ("Atlas (Zekelman) HSS 5.000 x 0.188", 5 * IN, 0.188 * IN, "as above"),
    ("Atlas (Zekelman) HSS 5.000 x 0.250", 5 * IN, 0.250 * IN, "as above"),
    ("Wheatland galv. 5.000 x 0.165 (in its 0.035-0.220 range)", 5 * IN, 0.165 * IN, "Wheatland Solar Applications brochure"),
    ("Wheatland galv. 5.000 x 0.188 (in its range)", 5 * IN, 0.188 * IN, "as above"),
    ("Wheatland galv. 5.000 x 0.220 (top of its range)", 5 * IN, 0.220 * IN, "as above"),
    ("Tianjin Rainbow torque tube 127 x 3.0", 127.0, 3.0, "tjrainbowsteel.com, solar tracking system"),
    ("JM Steel (Jennmar) 5 in torque tube, 4.0 (thickest; OD read as 127, the model reads 5 in as 124)", 5 * IN, 4.0, "jennmar.com steel tubing (2.2-4.0 mm)"),
]
print("\ncandidate | OD x wall mm | S mm^3 (0.93 t) | u at ref wind (0.93 t) | carries? | kg/m | 8-module bay kg | vs 450")
for lab, od, t, src in CANDS:
    s, s93 = S(od, t), S(od, 0.93 * t)
    u, u93 = need / s, need / s93
    ok = "yes" if u93 <= 1.0 else ("nominal wall only" if u <= 1.0 else "no")
    print(f"{lab} | {od:.1f} x {t:.2f} | {s:,.0f} ({s93:,.0f}) | {u:.3f} ({u93:.3f}) | {ok} | {kg_m(od, t):.2f} |"
          f" {bay_kg(od, t):.1f} | {450 - bay_kg(od, t):+.1f}   [{src}]")
