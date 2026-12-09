"""Derived figures for docs/rover-cell-fault-causes/README.md (task 411).

Run: python3 -I docs/rover-cell-fault-causes/derive.py
Every input is printed with its basis; the README quotes the outputs.
"""
import math

RHO = 1.20            # air, kg/m3 (standard)
G = 9.81
A_MOD = 2.382 * 1.134 # module face, m2 (parts.md)
M_MOD = 32.4          # kg (parts.md, Jinko)
W = M_MOD * G         # module weight, N
M_CARRIED = 68.4      # module + 36 kg gripper (mechanisms-and-fastening.md, run 237)
CN = 1.2              # normal-force coefficient, flat plate broadside (as docs/site-weather)
Z0, Z_ARM, Z_REF = 0.03, 2.0, 10.0   # log law, as docs/site-weather
K_HEIGHT = math.log(Z_ARM / Z0) / math.log(Z_REF / Z0)


def force(v, cn=CN, area=A_MOD):
    return 0.5 * RHO * v * v * cn * area


def speed_for(f, cn=CN, area=A_MOD):
    return math.sqrt(2 * f / (RHO * cn * area))


def gust10(v2):
    return v2 / K_HEIGHT


print(f"module weight W = {W:.1f} N; face {A_MOD:.3f} m2; wind at 2 m = {K_HEIGHT:.3f} x wind at 10 m")

print("\n# 1. Wind on a module held by suction (broadside, Cn 1.2)")
for g10 in (8, 10, 12, 15):
    f = force(g10 * K_HEIGHT)
    print(f"  gust {g10:>2} m/s at 10 m -> {g10*K_HEIGHT:4.1f} at 2 m: {f:5.0f} N = {f/W:.2f} W, "
          f"{f/(M_CARRIED*G):.2f} of module+gripper weight")
v = speed_for(W)
print(f"  wind load = W (an S = 2 dry-glass grip, load case I, left at S = 1): {v:.1f} m/s at 2 m, "
      f"{gust10(v):.1f} m/s gust at 10 m")
# Schmalz load case III (cups vertical, force along the face): F = m/mu (g + a) S.
for mu in (0.5, 0.25, 0.2):
    print(f"  picking a module standing on its edge, mu {mu}: suction needed per S = {M_MOD/mu*G:.0f} N "
          f"(a grip sized for mu 0.5 at S 2 is left at S {2*mu/0.5:.2f})")

print("\n# 2. Modules left standing on a pallet, leaning at angle th from vertical")
for th in (2, 5, 10):
    f1 = W * math.tan(math.radians(th))
    v1 = speed_for(f1)
    print(f"  lean {th:>2} deg: one module tips at {f1:5.1f} N = {v1:4.1f} m/s at 2 m ({gust10(v1):4.1f} at 10 m)")
for g10 in (8.0, 10.7):  # Beaufort 5 = 8.0-10.7 m/s
    f = force(g10 * K_HEIGHT)
    n = f / (W * math.tan(math.radians(5)))
    print(f"  Beaufort 5 at {g10} m/s at 10 m: {f:.0f} N tips a stack of up to {n:.1f} modules at 5 deg")
# Box clearance (LONGi LR5-72HBD: box 2300 x 1120 for 31 modules 2256 x 1133 x 35)
lat = (2300 - 2256) / 2
gap = 1120 - 31 * 35
print(f"  LONGi box clearance: +/-{lat:.0f} mm along the long edge; {gap} mm free across 31 modules "
      f"-> lean up to {math.degrees(math.atan(gap/1133)):.1f} deg")

print("\n# 3. A released module lying on its rails before its rivets (lift-off when wind = W)")
for cn in (1.2, 1.0, 0.5, 0.3):
    v = speed_for(W, cn)
    print(f"  Cn {cn}: {v:4.1f} m/s at 2 m, {gust10(v):4.1f} m/s gust at 10 m")

print("\n# 4. Torque tube: straightness (ASTM A500) and heat")
L = 10.616   # m (parts.md)
P = 1.144    # rail pitch, m
D = 0.124
delta = 0.125 * 25.4 * (L / 0.3048) / 5     # mm, 1/8 in x feet / 5
print(f"  A500 straightness over {L} m: {delta:.1f} mm")
for frac in (1.0, 0.5, 0.25):
    d = delta * frac
    off_end = 4 * d / (L * 1000) * P * 1000   # parabola slope at the end x pitch
    mean = off_end / 2
    print(f"  bow {d:4.1f} mm sideways: neighbouring rails offset across the tube by {off_end:.1f} mm at the ends, "
          f"{mean:.1f} mm on average (module across the tube: +/-2.20)")
ALPHA = 12e-6
for dT in (20, 25, 40):
    print(f"  growth over {L} m at +{dT} K: {ALPHA*L*1000*dT:.1f} mm; per rail pitch {ALPHA*P*1000*dT:.2f} mm")
for dT in (2, 5, 10):
    k = ALPHA * dT / D
    print(f"  sun on one side, {dT} K across the tube: bow {k*L*L/8*1000:.1f} mm mid-length; "
          f"rails' offset at the ends {4*k*L*L/8/L*P*1000:.2f} mm")
AL = 23.1e-6
for dT in (20, 45):
    print(f"  module hole rows 1,096 at +{dT} K (Al): +{AL*1096*dT:.2f} mm; tube pitch 1,144 at +{dT} K: "
          f"+{ALPHA*1144*dT:.2f} mm")

print("\n# 5. Depth camera in sun")
print(f"  Zivid tested ambient 1,500-3,000 lux; direct sun 32,000-100,000+: {32000/3000:.0f}-{100000/1500:.0f}x over")
