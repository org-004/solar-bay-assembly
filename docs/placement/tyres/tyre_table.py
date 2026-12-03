"""Run 128: the vertical stiffness per wheel that makers' tables imply for
tyres that carry the portal, and the ZV damping figures, from the rows
copied below (each with its source). python3 -I tyre_table.py; stdlib, < 1 s.

Secant stiffness of a row = its reference load / (overall diameter / 2 -
static loaded radius): the deflection the maker lists at that load and
pressure. At our load with the pressure set to it, the deflection stays about
the reference one (load-inflation tables keep deflection roughly constant,
ours), so k = our load / that deflection. At the row's own pressure the tyre
is about linear, so k = its reference load / deflection.
"""

G = 9.81
IN = 0.0254
PORTAL_KG, BAY_KG = 2500.0, 410.3   # interfaces/rover_envelope.json, library parts.md
WHEEL_N = (PORTAL_KG + BAY_KG) / 4 * G

# (source, tyre, ply, pressure bar, reference load kg, overall diameter m, static loaded radius m)
ROWS = [
    ("Titan/Goodyear Ag Databook vol. 19", "7.50-16SL Triple Rib F-2", 8, 56 * 0.0689476, 1710 * 0.45359, 32.7 * IN, 15.3 * IN),
    ("Titan/Goodyear Ag Databook vol. 19", "11L-15SL Farm Utility I-1", 8, 36 * 0.0689476, 2540 * 0.45359, 31.0 * IN, 13.7 * IN),
    ("Titan/Goodyear Ag Databook vol. 19", "11L-15SL Farm Utility I-1", 10, 44 * 0.0689476, 2910 * 0.45359, 31.1 * IN, 13.9 * IN),
    ("Titan/Goodyear Ag Databook vol. 19", "26x12.00-12NHS R4T", 6, 30 * 0.0689476, 2150 * 0.45359, 25.7 * IN, 11.4 * IN),
    ("Titan/Goodyear Ag Databook vol. 19", "31x13.50-15NHS Terra-Rib", 8, 45 * 0.0689476, 2600 * 0.45359, 32.1 * IN, 14.8 * IN),
    ("Alliance Technical Catalogue 2025", "7.50-16 tractor front", 8, 3.7, 875, 0.805, 0.3858),
    ("Alliance Technical Catalogue 2025", "7.50-16 free rolling", 10, 4.7, 1030, 0.815, 0.382),
    ("Alliance Technical Catalogue 2025", "10.0/75-15.3 IMP", 12, 4.7, 1700, 0.760, 0.335),
    ("Alliance Technical Catalogue 2025", "10.0/75-15.3 IMP", 14, 5.5, 1900, 0.760, 0.350),
    ("Alliance Technical Catalogue 2025", "10.0/75-15.3 IMP", 18, 7.1, 2180, 0.760, 0.353),
]


def main():
    print(f"load per wheel at rest: {WHEEL_N / G:.1f} kg, {WHEEL_N / 1e3:.2f} kN "
          f"(portal {PORTAL_KG:.0f} kg + bay {BAY_KG:.1f} kg on four wheels)")
    print(f"deflection at 100 kN/m (run 108's guess): {WHEEL_N / 1e5 * 1e3:.1f} mm")
    print(f"{'tyre':<28} {'PR':>3} {'bar':>5} {'ref_kg':>7} {'defl_mm':>8} "
          f"{'k_at_own_p':>10} {'k_p_to_our_load':>15}  source")
    for src, tyre, ply, bar, kg, od, slr in ROWS:
        d = od / 2 - slr
        print(f"{tyre:<28} {ply:>3} {bar:>5.2f} {kg:>7.0f} {d * 1e3:>8.1f} "
              f"{kg * G / d / 1e3:>10.0f} {WHEEL_N / d / 1e3:>15.0f}  {src}")
    # Damping: a coefficient c per wheel (N s/m) as a ratio on this wheel's mass.
    m = WHEEL_N / G
    print("damping ratio of a tractor tyre's coefficient on this wheel (1.5-3.5 kN s/m, the review quoted in IJABE 2021, article 5799):")
    for k in (150e3, 300e3, 500e3):
        lo, hi = (c / (2 * (k * m) ** 0.5) for c in (1.5e3, 3.5e3))
        print(f"  k {k / 1e3:.0f} kN/m: zeta {lo:.3f} to {hi:.3f}")


if __name__ == "__main__":
    main()
