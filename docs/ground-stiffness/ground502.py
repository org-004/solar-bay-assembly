#!/usr/bin/env python3
"""Task 502: the ground's vertical stiffness under one laden rover wheel, from published relations.
Every figure is tagged pub (a source's), der (arithmetic on pub) or ours. Run: python3 ground502.py"""
import math
G0 = 9.81
# --- the wheel (library/rover-speed.md, task 379; der) ---
W = 717 * G0                 # N, one wheel laden (2,867.8 kg / 4)
P_INFL = 2.2e5               # Pa, 2.2 bar
A = W / P_INFL               # m^2, footprint at inflation pressure (the scene's assumption, 414)
a = math.sqrt(A / math.pi)   # m, equivalent circle radius
b = 0.192                    # m, tyre width in service (Bekker's b for a tyre: its width)
l = A / b                    # m, footprint length
dW = 410 * G0 / 4            # N, the bay's weight a wheel, the load that changes while placing
print(f"wheel W={W:.0f} N  footprint A={A*1e4:.1f} cm2  a={a*1e3:.1f} mm  b={b*1e3:.0f} x l={l*1e3:.0f} mm  p={W/A/1e3:.0f} kPa  bay a wheel dW={dW:.0f} N")

def k_circle(E, nu, r=a):    # rigid circle on an elastic half-space (Gazetas 1991, NIST GCR 12-917-21 Tab 2-2a for B=L limit)
    return 2 * E * r / (1 - nu**2)

def k_rect(E, nu, w=b, ln=l):  # Gazetas (1991) via NIST GCR 12-917-21 Table 2-2a; B, L half-dims, L >= B
    G = E / (2 * (1 + nu)); L, B = max(w, ln) / 2, min(w, ln) / 2
    kz = 2 * G * L / (1 - nu) * (0.73 + 1.54 * (B / L) ** 0.75)
    ky = 2 * G * L / (2 - nu) * (2 + 2.5 * (B / L) ** 0.85)
    kx = ky - 0.2 / (0.75 - nu) * G * L * (1 - B / L)
    return kz, ky, kx

# --- 1. the scene (task 414, ours): E = 3 CI, nu 0.35, a 0.101 ---
def k_scene(ci_mpa, mult=3.0): return 2 * mult * ci_mpa * 1e6 * 0.101 / (1 - 0.35**2)
print("\n1. scene (ours): k = 2(3 CI)a/(1-nu^2):", ", ".join(f"CI {c} MPa -> {k_scene(c)/1e3:.0f} kN/m" for c in (0.5, 1.0, 1.5, 3.0)))
kz, ky, kx = k_rect(1e6, 0.35)
print(f"   footprint shape: Gazetas rectangle {b*1e3:.0f}x{l*1e3:.0f} mm / rigid circle a={a*1e3:.0f} mm = {kz/k_circle(1e6,0.35):.3f} (vertical)")

# --- 2. elastic half-space x AASHTO LRFD moduli (SCDOT GDM 2022 Table 7-19, p. 7-59; ksi) ---
KSI = 6.894757e6
aashto = [("clay soft sensitive", 0.347, 2.08, 0.45), ("clay medium stiff-stiff", 2.08, 6.94, 0.45),
          ("clay very stiff", 6.94, 13.89, 0.45), ("silt", 0.278, 2.78, 0.325),
          ("fine sand loose", 1.11, 1.67, 0.25), ("fine sand medium dense", 1.67, 2.78, 0.25),
          ("sand loose", 1.39, 4.17, 0.28), ("sand medium dense", 4.17, 6.94, 0.33),
          ("gravel loose", 4.17, 11.11, 0.28)]
print("\n2. elastic: k = 2Ea/(1-nu^2), E by AASHTO class (nu mid of the table's range)")
for name, lo, hi, nu in aashto:
    print(f"   {name:24s} E {lo*KSI/1e6:5.1f}-{hi*KSI/1e6:5.1f} MPa  k {k_circle(lo*KSI,nu)/1e3:6.0f}-{k_circle(hi*KSI,nu)/1e3:6.0f} kN/m")

# --- 3. CPT correlation (Robertson & Cabal 2015 via SCDOT Eq. 7-79/7-80): E = alpha_E (qt - sv0) ---
def alpha_E(Ic): return 0.015 * 10 ** (0.55 * Ic + 1.68)
print("\n3. CPT: alpha_E = E/(qt-sv0) at Ic:", ", ".join(f"{ic} -> {alpha_E(ic):.1f}" for ic in (1.31, 1.5, 2.05, 2.6, 2.95)))
print("   Schmertmann et al. (1978) sands, axisymmetric: E = 2.5 qc; the scene's E = 3 CI")

# --- 4. Bekker first loading (plate sinkage), converted to the wheel: p = (kc/b + kphi) z^n ---
#  tangent k = dF/dz = n W / z at the wheel's load; secant W / z.
wong = [  # Wong, Theory of Ground Vehicles (3rd ed. 2001, Table 2.3) as printed in NASA/TM-20250006958 Table 1, p. 8
    ("dry sand (LLL)", "0", 1.1, 0.99, 1528.43), ("sandy loam (LLL)", "15", 0.7, 5.27, 1515.04),
    ("sandy loam (LLL)", "22", 0.2, 2.56, 43.12), ("sandy loam (Michigan)", "11", 0.9, 52.53, 11127.97),
    ("  same, kphi 1127.97 (typo?)", "11", 0.9, 52.53, 1127.97),
    ("sandy loam (Michigan)", "23", 0.4, 11.42, 808.96), ("sandy loam (Hanamoto)", "26", 0.3, 2.79, 141.11),
    ("sandy loam (Hanamoto)", "32", 0.5, 0.77, 51.91), ("clayey soil (Thailand)", "38", 0.5, 13.19, 692.15),
    ("clayey soil (Thailand)", "55", 0.7, 16.03, 1262.53), ("heavy clay (WES)", "25", 0.13, 12.70, 1555.95),
    ("heavy clay (WES)", "40", 0.11, 1.84, 103.27), ("lean clay (WES)", "22", 0.2, 16.43, 1724.69),
    ("lean clay (WES)", "32", 0.15, 1.52, 119.61), ("LETE sand", "-", 0.79, 102, 5301),
    ("Upland sandy loam", "51", 1.10, 74.6, 2080), ("Rubicon sandy loam", "43", 0.66, 6.9, 752),
    ("North Gower clayey loam", "46", 0.73, 41.6, 2471), ("Grenville loam", "24", 1.01, 0.06, 5880)]
batt = [  # Battiato 2014, Univ. Padova PhD thesis, Table 5 p. 46: field topsoils 0-0.10 m, plates 0.2 and 0.3 m, front-wheel set
    ("clay (C)", "27.0 vol", 1.01, 2354.1, -4130.0), ("clay loam (CL)", "28.4 vol", 0.90, 4554.8, -3036.5),
    ("silty loam (SL)", "40.2 vol", 0.77, 298.2, 479.0), ("loamy sand (LS)", "15.2 vol", 0.81, 1208.2, -805.5)]
Z_MIN = 0.005  # m, ours: below 5 mm a plate fit is extrapolated past its first points
N_MIN = 0.3    # ours: n < 0.3 is a near-step curve (bearing-limited clays): no tangent stiffness follows
Z_WORK = 0.05  # m, ours: static sinkage beyond ~50 mm is past field.md's 29-49 mm first-pass rut, ground the rover does not work
p = W / A
def bekker(n, kc, kphi, bb=b):
    m = (kc / bb + kphi) * 1e3            # Pa / m^n
    if m <= 0: return None
    z = (p / m) ** (1 / n)
    return z, n * W / z, W / z
print(f"\n4. Bekker first loading at p={p/1e3:.0f} kPa, b={b} m: z = (p/(kc/b+kphi))^(1/n), k_tan = nW/z (workable: z <= {Z_WORK*1e3:.0f} mm, ours)")
work = []
for src, rows in (("Wong", wong), ("Battiato", batt)):
    for name, mc, n, kc, kphi in rows:
        r = bekker(n, kc, kphi)
        r2 = bekker(n, kc, kphi, l)  # b = footprint length (the smaller side) for sensitivity
        z, kt, ks = r
        tag = "step (n<0.3)" if n < N_MIN else ("beyond" if z > Z_WORK else ("extrap" if z < Z_MIN else "workable"))
        if tag == "workable" and "typo" not in name: work.append((src, name, mc, kt))
        zs = f"{z*1e3:9.1f}" if z < 10 else "   >10 m "
        print(f"   {src:8s} {name:28s} {mc:>8s}%  n {n:4.2f}  z {zs} mm  k_tan {kt/1e3:7.0f} kN/m  (b=l: {r2[1]/1e3:5.0f})  {tag}")
kts = sorted(k for *_, k in work)
gm = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs))
print(f"   workable soils: {len(kts)}; k_tan {kts[0]/1e3:.0f}-{kts[-1]/1e3:.0f} kN/m, geometric mean {gm(kts)/1e3:.0f}")

# --- 5. unloading / reloading (R4): Eur/E50 2-6, PLAXIS default 3, measured 2.8-4.3 (Kowalska 2026, ICSMGE paper 496) ---
UR = (2.0, 3.0, 6.0)
print(f"\n5. unload-reload: x{UR} on the first-loading tangent ->", ", ".join(f"{kts[0]*f/1e3:.0f}-{kts[-1]*f/1e3:.0f}" for f in UR), "kN/m")

# --- 6. the spread (R3; der from 4 and 5, choice of bounds ours) ---
lo, hi, c = kts[0] * UR[0], kts[-1] * UR[2], gm(kts) * UR[1]
ln_c = math.exp((math.log(lo) + math.log(hi)) / 2)
print(f"\n6. R3: unload-reload stiffness a wheel, log-uniform {lo/1e3:.0f}-{hi/1e3:.0f} kN/m (geometric middle {ln_c/1e3:.0f}); "
      f"soils' centre {c/1e3:.0f} kN/m; ratio hi/lo {hi/lo:.0f}")
def e_equiv(k): return k * (1 - 0.35**2) / (2 * 0.101)          # the scene's E for a k (its a, nu)
for name, k, ci in (("low  (at CI 0.5)", lo, 0.5), ("high (at CI 3.0)", hi, 3.0), ("centre (at CI 1.22, the scene's geometric)", c, math.sqrt(0.5*3.0))):
    print(f"   {name:42s} k {k/1e3:6.0f} kN/m  E_equiv {e_equiv(k)/1e6:5.2f} MPa  E/CI {e_equiv(k)/(ci*1e6):4.1f}")
sc_lo, sc_hi = k_scene(0.5), k_scene(3.0); sc_c = math.sqrt(sc_lo * sc_hi)
print(f"   scene {sc_lo/1e3:.0f}-{sc_hi/1e3:.0f} kN/m (geo centre {sc_c/1e3:.0f}); sourced centre / scene centre = {c/sc_c:.2f}; "
      f"first-loading centre / scene centre = {gm(kts)/sc_c:.2f}")
for k in (lo, c, hi):
    print(f"   in series with the 215 kN/m tyre: k_g {k/1e3:5.0f} -> wheel {1/(1/215e3+1/k)/1e3:5.0f} kN/m")
print(f"   scene in series: {1/(1/215e3+1/sc_lo)/1e3:.0f}-{1/(1/215e3+1/sc_hi)/1e3:.0f} kN/m")
# share of the log-spread softer than the scene's softest
print(f"   share of the sourced log-spread below the scene's 345 kN/m: {(math.log(sc_lo)-math.log(lo))/(math.log(hi)-math.log(lo)):.2f}; above 2,072: {(math.log(hi)-math.log(sc_hi))/(math.log(hi)-math.log(lo)):.2f}")

# --- 7. lateral (R5): Gazetas K_y, K_x for the footprint; Janosi-Hanamoto initial shear stiffness A tau_max / K ---
for E in (e_equiv(lo), e_equiv(c), e_equiv(hi)):
    kz, ky, kx = k_rect(E, 0.35)
    print(f"\n7. Gazetas, E {E/1e6:5.2f} MPa: K_z {kz/1e3:6.0f}  K_y(across) {ky/1e3:6.0f}  K_x(along) {kx/1e3:6.0f} kN/m  K_x/K_z {kx/kz:.2f}", end="")
print()
for name, c_kpa, phi, K in (("clay (C)", 24.4, 18.0, 0.014), ("clay loam (CL)", 5.0, 30.0, 0.010), ("loamy sand (LS)", 29.2, 6.4, 0.012)):
    tmax = c_kpa * 1e3 + p * math.tan(math.radians(phi))
    print(f"   Janosi (Battiato Tab 5) {name:16s} tau_max {tmax/1e3:5.0f} kPa  K {K*1e3:.0f} mm -> initial shear stiffness A tau_max/K {A*tmax/K/1e3:5.0f} kN/m")

# --- 8. damping (R4): radiation damping ratio, Pais & Kausel (NIST GCR 12-917-21 Table 2-3a) ---
nu = 0.35; psi = min(2.5, math.sqrt(2 * (1 - nu) / (1 - 2 * nu)))
L, B = b / 2, l / 2
for k_g in (lo, c, hi):
    E = e_equiv(k_g); G = E / (2 * (1 + nu)); Vs = math.sqrt(G / 1800)
    kz = k_rect(E, nu)[0]
    for f in (1.0, 5.0):
        a0 = 2 * math.pi * f * B / Vs
        beta = 4 * psi * (L / B) / (kz / (G * B)) * a0 / 2
        print(f"8. k_g {k_g/1e3:5.0f} kN/m Vs {Vs:5.1f} m/s f {f} Hz: a0 {a0:.3f} beta_z {beta:.3f}")
