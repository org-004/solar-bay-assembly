#!/usr/bin/env python3
"""Task 515: the kick a tack rivet's mandrel break gives the module (R2).

Run: python3 -I docs/rover-cell-tack-break/kick.py
Standard library only. Prints the impulse and duration ranges with their bases,
the strain-energy split, the bound the tools' declared hand-arm vibration
gives, and the tacked stage's tightest margin at the break. Sources are in
README.md beside this file; every figure here is marked published (P),
derived (D) or ours (O).
"""
import math
import os
import re

# ---- Published inputs ------------------------------------------------------
F_BREAK_MAX = 16.0e3      # N, P: GESIPA G-Bulb 6.4 mandrel breakload max 16 kN (gesipa.com 1433928)
SLEEVE_TENSILE = 8.8e3    # N, P: G-Bulb A2 6.4x23 tensile 8,800 N (SFS listing 1433941)
TOOL_MAX = 20.0e3         # N, P: Huck BV4500-118 pulling force up to 20 kN (Howmet/Boellhoff sheet)
M_TOOL = 2.5              # kg, P: BV4500-118 with 5 Ah battery (Huck/Boellhoff data sheet p. 1)
M_FLOAT = 0.78            # kg, P: SCHUNK AGE-F-XY-063-1
M_DRV250 = 2.4            # kg, P: Makita DRV250 (same 20 kN, 30 mm platform), 2.1-2.4 kg (manual p. 2)
AH_DECLARED = 2.5         # m/s2, P: DRV250 "2.5 m/s2 or less", EN 62841-1, work mode installing blind rivet
AH_K = 1.5                # m/s2, P: its uncertainty K
D_MANDREL = 4.25e-3       # m, P: G-Bulb 6.4 mandrel diameter (gesipa.com 1433928)
E_STEEL = 200e9           # Pa, P: steel's modulus (handbook)
STRAP_PRELOAD = 11.0e3    # N, D: captures.csv strap_preload (the rail's strap)
# ---- Ours / earlier tasks ---------------------------------------------------
L_MANDREL = 40e-3         # m, O (443): the mandrel's loaded length
L_RETAINED = 12e-3        # m, O: the part left in the sleeve above the break (grip 8.8-10.8 + bulb)
J_443 = 5.0               # N s, D (443): sqrt(2 m U), U doubled for the tool frame, m 3.28 kg
T_443 = (0.5e-3, 2.0e-3)  # s, O (443)


def strain_energy(force, length):
    area = math.pi * D_MANDREL ** 2 / 4.0
    return force ** 2 * length / (2.0 * E_STEEL * area)


def wh(f):
    """ISO 5349-1 / ISO 8041 hand-arm weighting Wh with band limiting, |H| at f Hz."""
    s = 2j * math.pi * f
    w1, w2, w3, w4 = (2 * math.pi * x for x in (6.310, 1258.9, 15.915, 15.915))
    q4 = 0.64
    q = 1.0 / math.sqrt(2.0)
    hb = (s * s * w2 * w2) / ((s * s + w1 * s / q + w1 * w1) * (s * s + w2 * s / q + w2 * w2))
    hw = ((s + w3) * w4 * w4) / ((s * s + w4 * s / q4 + w4 * w4) * w3)
    return abs(hb * hw)


def weighted_energy(tau, dv=1.0):
    """Integral of a_w(t)^2 for a tool kicked to dv that the hand stops as exp(-t/tau)."""
    total, f, k = 0.0, 0.01, 1.02
    while f < 2.0e5:
        w = 2 * math.pi * f
        a = abs(1j * w * dv * tau / (1 + 1j * w * tau))  # |A(w)| of v = dv exp(-t/tau)
        df = f * (k - 1.0)
        total += 2.0 * (wh(f) * a) ** 2 * df  # one-sided spectrum, Parseval
        f *= k
    return total


def main():
    print("Task 515: a tack rivet's mandrel break, the kick at the module (R2)\n")
    u_m = strain_energy(F_BREAK_MAX, L_MANDREL)
    u_ret = strain_energy(F_BREAK_MAX, L_RETAINED)
    u_tail = u_m - u_ret
    print("1. Strain energy at the break (16 kN, P; 4.25 mm mandrel, P; lengths O)")
    print(f"   mandrel over {L_MANDREL*1e3:.0f} mm: {u_m:.2f} J (D); 443 took twice it for the tool's frame: {2*u_m:.2f} J")
    print(f"   pintail (below the break, in the jaws): {u_tail:.2f} J -> the tool: jaws, pintail, chuck (D)")
    print(f"   retained pin ({L_RETAINED*1e3:.0f} mm): {u_ret:.2f} J -> the rivet and stack, inside the module: "
          "no net momentum (D)")
    print("   the tool's frame and drive: unknown, no maker publishes a stiffness (O: 443's equal share)")
    for j in (0.5, 1.0, 2.5, 5.0):
        ke_tool = j * j / (2 * (M_TOOL + M_FLOAT))
        ke_rail = j * j / (2 * 5.12)
        print(f"   at J {j:.1f} N s: tool+float recoil {ke_tool:.2f} J; a free 5.12 kg rail would take {ke_rail:.2f} J "
              "(held by its strap's preload, it takes ~0) (D)")
    print()
    print("2. Momentum: before the break the module carries the nose's push up and the mandrel's pull down,")
    print("   equal. The pull goes in microseconds; the nose's push decays only as the tool's frame relaxes.")
    print(f"   So the kick's peak is the break load F_b (D): at most {F_BREAK_MAX/1e3:.1f} kN (P), and at least the")
    print(f"   sleeve's tensile {SLEEVE_TENSILE/1e3:.1f} kN the bulb is formed under (D from P). Its impulse is the")
    print("   tool's recoil momentum, J = F_b / omega, omega the tool's axial mode against the work (no source).")
    for jv in (1.0, 2.5, 5.0):
        print(f"   J {jv:.1f} N s at 16 kN needs a mode of {F_BREAK_MAX/(2*math.pi*jv):.0f} Hz "
              f"(at 8.8 kN {SLEEVE_TENSILE/(2*math.pi*jv):.0f} Hz)")
    print("   The float is compliant across (XY) only; along the rivet it is rigid. The KR 10 arm's own mode")
    print("   (tens of Hz) is slower than the break (< 2 ms): neither decouples the module (D). More mass")
    print("   rigid behind the nose (the twin head) lowers omega and can only raise J (D).\n")

    print("3. The bound from declared hand-arm vibration (P: DRV250 a_h <= 2.5 m/s2, K 1.5, EN 62841-1;")
    print("   Avdel nG2, Atlas Copco R1005/R1006 < 2.5 m/s2). A hand-held tool kicked to dv = J / m, stopped")
    print("   by the hand over tau (O), one break each cycle T (O), weighted Wh (ISO 5349-1):")
    a_lim = AH_DECLARED + AH_K
    print(f"   J <= m dv_max, m {M_DRV250} kg, a_h at its uncertainty {a_lim:.1f} m/s2")
    taus = (0.005, 0.010, 0.025, 0.050)
    cycles = (2.0, 5.0, 10.0)
    print("   tau ms |" + "".join(f"  T {c:4.0f} s" for c in cycles))
    bounds = {}
    for tau in taus:
        e1 = weighted_energy(tau)
        row = []
        for c in cycles:
            dv = a_lim / math.sqrt(e1 / c)
            bounds[(tau, c)] = M_DRV250 * dv
            row.append(f"  {M_DRV250*dv:6.2f} Ns")
        print(f"   {tau*1e3:6.0f} |" + "".join(row))
    lo, hi = min(bounds.values()), max(bounds.values())
    print(f"   From {lo:.2f} to {hi:.2f} N s on our two assumptions: below 443's {J_443:.1f} only where the hand")
    print("   stops the tool slowly and the test's cycle is short; the declared values do not say either.\n")

    print("4. R2's ranges")
    t_lo = 0.0
    t_hi = 2 * J_443 / SLEEVE_TENSILE
    t_up = 2 * J_443 / F_BREAK_MAX
    print(f"   tack_break_impulse: 0 to {J_443:.1f} N s, middle {J_443/2:.2f} -- basis ours (upper end derived, 443).")
    print("     The published record cannot narrow it: no maker, standard, patent or paper gives a figure for")
    print("     the kick, the break's duration, or a tool's recoil; the vibration bound rests on two of ours.")
    print(f"   tack_break_time: the triangle with the same impulse and peak F_b lasts 2 J / F_b (D):")
    print(f"     {t_lo*1e3:.2f} to {t_hi*1e3:.2f} ms over J 0-5.0 and F_b 8.8-16 kN; at the upper end (J 5.0,")
    print(f"     F_b 16 kN) {t_up*1e3:.3f} ms. Basis derived (peak P, impulse ours). 443's 0.5-2.0 ms is ours.")
    pk = (2 * J_443 / T_443[0], 2 * J_443 / T_443[1])
    print(f"     443's independent draws give peaks from 0 to {pk[0]/1e3:.1f} kN (J 5.0 over 0.5 ms), at the")
    print(f"     {TOOL_MAX/1e3:.0f} kN tool's limit and above the {F_BREAK_MAX/1e3:.0f} kN break; the physical peak is F_b, "
          f"{SLEEVE_TENSILE/1e3:.1f}-{F_BREAK_MAX/1e3:.1f} kN.")
    print(f"   The rail's strap preload {STRAP_PRELOAD/1e3:.1f} kN (D): a kick lifts a rail only while its peak is")
    excess = J_443 * (1 - STRAP_PRELOAD / F_BREAK_MAX) ** 2
    print(f"     above it; at the upper end the impulse above the preload is {excess:.2f} N s of {J_443:.1f} (D).")
    counts()


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(k, n, alpha=0.05):
    """Exact 95 % interval of k in n, by bisection on the binomial's tails."""
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(lambda p: 1 - binom_cdf(k - 1, n, p) < alpha / 2)
    high = 1.0 if k == n else solve(lambda p: binom_cdf(k, n, p) > alpha / 2)
    return low, high


def counts():
    """R3 and R4: the counts' text in counts/ beside this file (count_faults' own output)."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "counts")
    names = [("reference", "ref.txt"), ("R2's range, drawn apart", "range.txt"),
             ("R2's range, time = 2 J / F_b", "coupled.txt"), ("R2's upper end", "upper.txt")]
    if not os.path.isdir(here):
        return
    print("\n5. R3: v62 at look-miss 0, 153 modules (counts/; 95 % interval exact, Clopper-Pearson)")
    tight = {}
    for label, name in names:
        path = os.path.join(here, name)
        if not os.path.exists(path):
            print(f"   {label}: not counted")
            continue
        text = open(path).read()
        n = int(re.search(r"modules run (\d+)", text).group(1))
        row = re.search(r"^  0\.000 %\s+(\d+)\s+([\d.]+)", text, re.M)
        k = int(row.group(1))
        lo, hi = clopper_pearson(k, n)
        kinds = re.search(r"by look kind at 0\.000 %.*\n\s+faults by kind: (.*)", text).group(1).strip()
        causes = re.findall(r"^\s+(\d+)\s+(.+)$", text.split("causes (the largest term")[1].split("\n\n")[0], re.M)
        causes = [f"{c} {w}" for c, w in causes if not w.startswith("look_miss")]
        print(f"   {label}: {k} in {n} = {1000*k/n:.1f} per 1,000 (95 % {1000*lo:.1f} to {1000*hi:.1f})")
        print(f"     by kind: {kinds}")
        print(f"     by cause: {'; '.join(causes)}")
        for m in re.finditer(r"^  (tack [a-z ]+?)\s{2,}([-\d.]+) against\s+([\d.]+) (\S+)\s+room\s+([-\d.]+)\s+(\d+) checks\s+(.*)$",
                             text, re.M):
            tight.setdefault(label, []).append(m.groups())
    print("\n6. The tacked stage's margins (least room over each count; below 0 a fault)")
    for label, rows in tight.items():
        print(f"   {label}:")
        for what, value, limit, unit, room, checks, where in rows:
            print(f"     {what:20s} {float(value):9.4f} against {float(limit):9.4f} {unit:3s} room {float(room):9.4f}  {where}")
    if "reference" in tight:
        ok = [r for r in tight["reference"] if r[0] in ("tack hole at the tip", "tack joint along", "tack float")]
        best = min(ok, key=lambda r: float(r[4]) / float(r[2]))
        print(f"   Tightest at the break (the hole's move against the rivet's capture), reference: {best[0]} "
              f"{float(best[1]):.4f} of {float(best[2]):.4f} {best[3]}, room {float(best[4]):.4f} ({best[6]})")


if __name__ == "__main__":
    main()
