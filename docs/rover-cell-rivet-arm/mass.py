#!/usr/bin/env python3
"""Mass in transit of line K's four rivet arms by candidate (task 332), on the rows of runs 321
and 326 (library: cell-mass-and-transport). One arm's rows: arm, controller, teach pendant,
arm-to-controller cabling, pedestal and the skid steel under its mount; the tool (8 kg), its
GAV HF supply unit (270 kg), the hose package (12 kg) and the camera (3 kg) are the same for
every candidate and left out of the difference.

  python3 -I docs/rover-cell-rivet-arm/mass.py

Pedestals: 321's rule (docs/rover-cell-mass/pedestal.py on org/321-find-what-the-whole-cell,
358765c): a square hollow section from the deck to the base, sized to 0.1 mrad, foundation loads
scaled from the KR 210 R3300-2 K's published ones (ours); the UR10e entered in its table as 326
entered the GP88 (mass 33.3 kg, payload 12.5 kg, reach 1.300 m, footprint 0.19 m, plate 20 mm, ours).
Mount steel: 326's mount_steel (docs/rover-cell-light-stations/stations.py on
org/326-find-the-lightest-stations, f104601): 325's cross-member rule at the arm's |x|. Both
were run once for this task with the UR10e added; their results are the figures below.
"""

# (item, kg, basis, source) per arm.
ROWS = {
    "KR 20 R1810-2 (K, 1.40 m out, base 0.45 m)": [
        ("arm", 255.0, "published", "KUKA KR 20 R1810-2 data sheet, approx. 255 kg"),
        ("controller: KR C4 smallsize-2", 60.0, "published", "KUKA KR C4 brochure"),
        ("teach pendant: smartPAD", 1.1, "published", "KUKA KR C4 brochure"),
        ("cabling arm-to-cabinet", 15.0, "ours", "321: ~10 m motor and data cable"),
        ("pedestal at base 0.45 m", 125.0, "derived", "321's rule (main rows.csv: 125)"),
        ("skid steel under the mount, |x| 1.40", 110.5, "derived", "326's mount_steel: W12x19"),
    ],
    "KR 10 R1100-2 (1.08 m out, base 0.90 m)": [
        ("arm", 55.0, "published", "KUKA KR 10 R1100-2 data sheet, approx. 55 kg"),
        ("controller: KR C4 compact", 33.0, "published", "KUKA KR C4 brochure"),
        ("teach pendant: smartPAD", 1.1, "published", "KUKA KR C4 brochure"),
        ("cabling arm-to-cabinet", 8.0, "ours", "321 (as the nut arms)"),
        ("pedestal at base 0.90 m", 85.0, "derived", "321's rule (326: 85)"),
        ("skid steel under the mount, |x| 1.08", 41.9, "derived", "326's mount_steel: W8x10"),
    ],
    "UR10e (1.20 m out, base 0.90 m)": [
        ("arm, with its 6 m cable", 33.3, "published", "UR10e technical specification (2026): weight including cable 33.3 kg"),
        ("controller: UR control box", 12.0, "published", "UR10e technical specification: control box 12 kg"),
        ("teach pendant", 1.6, "published", "UR10e technical specification: 1.6 kg with 1 m cable"),
        ("cabling arm-to-controller", 0.0, "published", "the 6 m arm cable is in the arm's 33.3 kg"),
        ("pedestal at base 0.90 m", 75.0, "derived", "321's rule with the UR10e entered (SHS 180x6)"),
        ("skid steel under the mount, |x| 1.20", 41.9, "derived", "326's mount_steel: W8x10"),
    ],
}
REF = "KR 20 R1810-2 (K, 1.40 m out, base 0.45 m)"


def main():
    per = {k: sum(r[1] for r in v) for k, v in ROWS.items()}
    print("| Candidate | arm | controller + pendant | cabling | pedestal | mount steel | one arm | four arms | saved vs K |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k, v in ROWS.items():
        kg = [r[1] for r in v]
        print("| %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f |" % (
            k, kg[0], kg[1] + kg[2], kg[3], kg[4], kg[5], per[k], 4 * per[k], 4 * (per[REF] - per[k])))
    print()
    for k, v in ROWS.items():
        # What main's scorecard rows (329) would change: they carry no per-arm mount steel.
        rows_kg = sum(r[1] for r in v[:5])
        print("%s: on main's rows (no mount steel) four arms %.1f kg, saved %.1f" % (
            k, 4 * rows_kg, 4 * (sum(r[1] for r in ROWS[REF][:5]) - rows_kg)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
