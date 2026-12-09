#!/usr/bin/env python3
"""R1's rows of the field-placement fault-cause study (task 415), one place for the table and the CSV.

    python3 -I rows.py --write README.md   # rewrite causes.csv and README.md's R1 table
    python3 -I rows.py --check README.md   # both match these rows; every source is a link or "ours"

causes.csv follows the column form of the cell's fault count (task 410, branch
org/410-count-the-faults-the-cell, rover_cell/faults/disturbances.csv: id, what, per, unit,
distribution, spread, enters, basis, source) with this study's phase, failure and sim columns added;
task 414's table had not landed on 2026-12-09.
"""
import csv, io, os, re, sys

REPO = "https://github.com/org-004/solar-bay-assembly/blob"
SITE = f"{REPO}/main/docs/site-weather/report.md"
SCENE = f"{REPO}/main/field_placement/placement_run.cc"
NX = "http://web.archive.org/web/20260210025351/https://www.scribd.com/document/499460807/A-23-1-PDM-000176-NEXTracker-NX-Horizon-2-4-1-Short-Rail-Installation-Manual-Rev-B"
PVH = "http://web.archive.org/web/20261122002355/https://www.scribd.com/document/671463280/AXD-PVH-AS-MAN-0001-03-A9-Installation-Manual-EN-ES-6"
ARCTECH = "http://web.archive.org/web/20261122002350/https://www.scribd.com/document/536100177/2021021906-BR-Gera-PV-Nova-Cruz-2-587MW-Skyline-Installation-Manual-20210702-V1-compressed-1-31-60"
TRINA = "http://web.archive.org/web/20251113113558/https://static.trinasolar.com/sites/default/files/ASSEMBLY_MANUAL_AGILE_01_EN.pdf"
ARRAY = "https://www.solaris-shop.com/content/DuraTrack%20DA%20Installation%20Guide.pdf"
RUT = "https://www.formec.org/images/proceedings/2012/S_10_5.pdf"
SOIL = f"{REPO}/org/367-find-whether-the-laden/docs/rover-drive/soil367.md"
ROUGH = f"{REPO}/org/365-aisle-roughness/docs/rover-field-speed/README.md"
UNDUL = f"{REPO}/main/docs/rover-undulation"
TRIMBLE = "https://www.trimble.com/en/resources/construction/customer-story/colorado-based-solar-installers-technology-shift-delivers-full-site-benefits"
SITEMARK = "https://www.sitemark.com/blog/pile-height-deviation-in-solar-construction-why-it-happens-and-why-it-matters/"
DNV = "https://www.dnv.com/article/sinking-solar-230080/"
BUILT = "https://assets.builtrobotics.com/production/public/download/Technical-Specifications-Online.pdf"
TERRA = "https://www.terrasmart.com/about-terrasmart/company/neutralizing-foundation-risks-builds-solar-success/"
TATA = "https://products.tatasteelnederland.com/product-ranges/tubes/structural-tubes"
ATLAS = "https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf"
BOW = f"{REPO}/org/420-find-how-straight-real/docs/rover-cell-tube-bow/README.md"
ZIVID = "https://support.zivid.com/en/latest/camera/support/faq.html"
LMI = "https://ap.lmi3d.com/manuals/gopxl/gopxl-1.1/LMILaserLineProfiler/Content/SafetyMaint/EnvironmentAndLighting.htm"
ARENA_BUILT = "https://arena.gov.au/assets/2025/07/Built-Robotics-Australian-Robotic-Piling-Deployment-for-Large-Scale-Solar-Lesson-Learnt-Report-2.pdf"
LIDAR = "https://pmc.ncbi.nlm.nih.gov/articles/PMC10051412/"
EUSPA = "https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-enabling-infrastructure-development-harsh-environments"
RTKD = "https://rtkdata.com/rtk-multipath-fix-dropouts/"
SICK = "https://www.sick.com/dk/en/safe-productivity-faq-how-the-outdoorscan3-handles-rain-/w/outdoorScan3-handels-rain"
LEAP = "https://arena.gov.au/assets/2026/08/Leapting-Trial-Knowledge-Sharing-Report-Final-.pdf"

COLS = ["id", "cause", "fails", "phase", "what", "unit", "distribution", "spread", "basis", "source", "sim"]
# fails: what goes wrong. what: the quantity that varies. sim: whether today's scene could show it.
ROWS = [
 # Weather
 ["W1", "Wind on the carried bay", "gusts load the 25.3 m2 bay up or down and roll it: the cradles' Z force, the ends' sag and the masts' sway change while the end is aligned, inserted and set down; the hand-over (ends still within 2 mm) may never come", "entry, alignment, insertion, set-down", "3-s gust at 10 m; normal-force coefficient of the flat bay", "m/s", "site's hourly gust record (empirical); Cn uniform 0.3-1.0", "site hours over 8/10/12/15 m/s: 33.2/17.6/7.7/1.8 %; at 12 m/s: 326-1,085 N vertical (0.08-0.27 of the bay's weight), 163-543 N a cradle, roll 194-646 N m, the overhang's end 0.76-2.54 mm (bare joint captures +/-0.5)", "published (site record); derived (loads, derive.py); ours (Cn)", SITE, "with added: a gust force and roll moment on the bay (none in the scene)"],
 ["W2", "Wind on the laden rover", "a side gust tips the laden rover or lifts its windward wheels in travel and entry", "travel, entry", "gust at 10 m; cross slope; acceleration", "m/s", "site's hourly gust record", "tip ratio 1.33 holds to 26.6-32.9 m/s on the flat, 11.2-13.8 m/s on a 15 % cross slope at 2 m/s2 (356); windward wheels lift on the flat at 37.6-56.3 m/s", "derived (356; derive.py); ours (Cn)", SITE, "no (travel is not in the scene); with added: a side force in the driven entry"],
 ["W3", "Wind on the placed bay before its row is stowed", "the released bay sits flat and unlocked in roll on a row the makers would have stowed: a gust turns it on its saddles, lifts it or loads its one joint", "release, exit, until the row is stowed", "gust at 10 m", "m/s", "site's hourly gust record", "roll 194-646 N m at a 12 m/s gust; lift-off of a free bay at 23.1-42.2 m/s (Cn 1.0-0.3); NX: rotate the row to lockout stow once modules are on; PVH: construction stow does not ensure integrity in strong wind until energised; Arctech: modules only after dampers and springs, then stow at 30 deg", "published (makers' manuals); derived (loads)", f"{NX} ; {PVH} ; {ARCTECH}", "with added: wind on the placed bay after release (its support is a joint and a saddle)"],
 ["W4", "Rain, thunder and heat", "work stops, or the safety scanner stops the rover mid-placement in heavy rain; heat stops machines", "all", "rain rate; thunder; temperature", "mm/h; C", "site's hourly record", "site hours: rain > 1 mm/h 2.0 %, thunder 0.4 %, > 35 C 1.2 %; scanner: reliable < 10 mm/h, occasional safe stop 10-30, off > 30; Leapting: heat downtime at 43-48 C", "published", f"{SITE} ; {SICK} ; {LEAP}", "no (a stop rule); a mid-placement stop: see O1"],
 # Ground
 ["G1", "Ruts from the rovers' own traffic on wet ground", "every bay of an aisle is a pass in and out: ruts deepen until the body grounds on the crown, and a rut under one track rolls the rover at its stop", "travel, entry, the stop's pose", "first-pass rut; passes; multi-pass exponent a", "mm", "ours (first pass uniform 10-30 mm); a 1.83-2.51 (fitted)", "34 passes at an aisle's mouth (2 rows x 8.4 bays x in and out); ruts grow n^(1/a): 4.1-6.8x the first pass; the 0.20 m body grounds from a first-pass rut of 29-49 mm; one track in a 50 mm rut rolls the rover 2.6 deg", "published (multi-pass law and a); derived; ours (first pass, one path)", RUT, "with added: a roll draw at the stop (none today) and a rutted profile in 365's travel model"],
 ["G2", "Soft ground under the stopped rover", "the rover sinks or rises as the bay's 4 kN moves to the piles; its pitch and roll drift during insertion", "alignment, insertion, set-down", "cone index; sinkage under load change", "MPa; mm", "ours", "design CI 0.5-1.5 MPa (367; no work below 0.5); sinkage change while stopped not found", "published (CI floor, in 367); ours (sinkage)", SOIL, "with added: a soil spring and creep under the tyres (the tyre flag 150-500 kN/m stands in for stiffness only)"],
 ["G3", "Potholes, trenches, rocks in the aisle", "a wheel drops: the bay is jolted, the strut bottoms, the rover stops short or off line", "travel, entry", "gap or pothole depth", "mm", "ours (trench widths 0.30-0.60 m)", "365's design: ISO 8608 class D + one 100 mm pothole; an open 0.30/0.45/0.60 m trench drops the 728 mm wheel 32/78/158 mm against 100 mm of strut; PVH: terrain free of rocks, undulation +/-200 mm", "published (ISO class, PVH); derived (drop)", f"{ROUGH} ; {PVH}", "no in the placement scene; yes in 365/370/379's travel model"],
 ["G4", "Slope and undulation at the stop", "the bay meets the placed neck pitched; a dip past the neck's rise puts its far end on the saddle first", "alignment, insertion", "grade, cross slope, bend at a pile", "% ; deg", "flags; design case", "along 15 % typical (to 23.5 %), across 5-15 %; bends 0.75-2 deg; 312: <= 0.35-19 % of joint piles past 2-0.3 deg", "published (makers, survey; in 169/312)", UNDUL, "yes (--grade, --cross, --crest; not drawn per bay)"],
 # Piles
 ["P1", "Pile place and top within the maker's tolerance", "the seat is off where the rover expects it", "alignment, set-down", "along, across, top height", "mm", "uniform", "Trina: +/-50 along, +/-15 across, +/-20 top (drive post +/-10); Array: +/-12.7 top", "published", f"{TRINA} ; {ARRAY}", "yes (drawn: +/-50, +/-15, +/-20 mm)"],
 ["P2", "Pile plumb", "a leaning pile moves its top beyond the place tolerance", "alignment, set-down", "plumb N-S / E-W", "deg", "uniform", "Trina +/-3 / +/-1.5 deg: the top moves 63-77 mm along, 32-38 mm across at 1.21-1.47 m reveal (the scene draws +/-50, +/-15); Built RPS 25: plumb +/-1 deg", "published; derived", f"{TRINA} ; {BUILT}", "with added: a plumb draw (or a wider across draw)"],
 ["P3", "Piles outside tolerance as built", "a seat beyond the attachments' range or the entry band", "entry, alignment, set-down", "share of piles outside tolerance", "%", "site-specific tail", "one site: 6 of 244 piles adjusted (2.5 %) at about 1 in tolerance; 3-4 cm deviations cause install issues; EPCs inspect 5-10 % of piles (some 100 %)", "published (one case; QC practice)", f"{TRIMBLE} ; {SITEMARK} ; {DNV}", "with added: a tail draw beyond the maker's tolerance"],
 ["P4", "Pile top above the cradle's reach", "the hold_7 cradle runs out of stroke and the bay cannot reach its seat", "set-down", "pile top over ground", "m", "design case plus tolerance", "design case 1.21-1.47 m with 0 stroke margin at 1.47; +/-20 mm tolerance; 1.70-1.83 m on some sites", "published (practice, in 171); lib (stroke)", TRINA, "yes (--pile-top; +/-20 mm drawn)"],
 ["P5", "Refusal piles cut, re-driven, moved or replaced", "a remediated pile stands lower, of another section or moved along: inside the rover's pile-free 7.20 m entry band, or off its joint offset", "entry, set-down", "refusal share; remediated pile's place", "%; mm", "site-specific", "up to 7 % (schedule case), 20-30 % needs geotesting, 29 % ground-screw break-even, 50 % stress case; cut-and-drill remediation; the remediated pile's place: not found", "published (refusal shares); ours (place)", TERRA, "with added: a moved or lowered pile in the entry check"],
 ["P6", "Pile twist", "the bracket and saddle are yawed under the bay", "set-down", "twist", "deg", "uniform", "Trina +/-5 deg standard post, +/-1 drive post; Built RPS 25 +/-1 deg", "published", f"{TRINA} ; {BUILT}", "with added: a saddle yaw draw"],
 ["P7", "Bracket or bearing missing, loose or set at the wrong hole", "no seat, or a seat a hole pitch off: the bay is set on nothing or high", "set-down, release", "share of seats wrong", "%", "not found", "rate not found; NX sets bracket height by M12 pins in holes; QC samples 5-10 % of piles", "published (practice only)", f"{NX} ; {DNV}", "with added: a missing or stepped seat; P8's check must see it"],
 # Tube and bay
 ["T1", "Joint clearance per bay", "the plain end's bore and the neck vary: too tight wedges at entry, too loose lets the joint tilt", "insertion", "diametral clearance", "mm", "from A500 tolerances", "A500 bore 116.47-119.53 mm vs a 117 mm neck: -0.53 to +2.53 mm (design 1.0); swage tolerance not published", "published (A500, in 301); derived", ATLAS, "with added: clearance drawn per bay (a flag today)"],
 ["T2", "Ovalised or dented tube end", "an oval or dented plain end refuses the neck", "insertion", "out-of-roundness", "mm", "uniform to the standard's limit", "EN 10219-2: 2 % = 2.48 mm on 124: least bore 116.76 mm < 117 mm neck (-0.24); handling dents not found", "published; derived", TATA, "with added: an oval bore in the joint model"],
 ["T3", "Bow of the carried and placed bays", "the end's axis and place differ from the line through the grips", "alignment, insertion", "bow over 10.616 m", "mm", "uniform 0 to the limit", "A500 22.1 mm: end angle 0.48 deg (joint 0.57 at c 1 mm), end 18 mm off the grips' line; half: 0.24 deg, 9 mm", "published (420); derived", BOW, "with added: a bowed bay (the profilers see the end relative to the neck)"],
 ["T4", "Sun on one side of the bay", "a temperature difference bows the placed bay toward the shade", "alignment, insertion", "temperature difference across the tube", "K", "ours", "2-5 K: end angle 0.06-0.15 deg", "ours (dT); derived", "ours", "with added: as T3"],
 ["T5", "Neck roll and rivet holes", "the holes do not line up with the latch pin", "insertion, release", "neck roll; hole place", "deg; mm", "uniform", "neck roll +/-5 deg; hole and pin place drawn (119)", "ours (119)", SCENE, "yes (drawn)"],
 # Sensing and positioning
 ["S1", "Sun on the snapshot camera", "P1's structured-light snapshot returns noise or nothing in direct sun", "alignment (P1)", "ambient light at the joint", "lux", "by sun angle and the bay's own shade", "tested to 1,500-3,000 lux; direct sun 32,000-100,000+ (11-67x); maker: not feasible unshaded", "published", ZIVID, "with added: frame loss and noise by ambient light (the scene's sensor never fails)"],
 ["S2", "Sun on the laser profilers", "P3-P8's profiles drop out or jump when sun reaches the joint or the far saddle", "alignment to release", "ambient light", "lux", "by sun angle", "maker: imager highly sensitive to ambient light, shield where it is high; no lux limit published", "published (qualitative)", LMI, "with added: as S1"],
 ["S3", "Dust, rain and vibration on sensors and I/O", "signal drop-outs, noise, failed connectors", "all", "drop-outs", "per hour", "not found", "off-the-shelf I/O and sensors failed in dust, vibration, moisture (Built, Queensland); lidar points fall from 10-20 mm/h rain", "published (qualitative)", f"{ARENA_BUILT} ; {LIDAR}", "with added: drop-outs; no rate exists"],
 ["S4", "Positioning drop-outs", "a lost or wrong RTK fix stops the rover short, off line or not at all", "travel, entry", "fix availability; wrong-fix error", "% ; m", "not found", "machines grounded for days where the sky was blocked; multipath loses the fix or fixes wrong; no rate for solar sites found", "published (cases)", f"{EUSPA} ; {RTKD}", "yes within the stop draw (+/-0.10 m, +/-1 deg); with added: a stop outside it"],
 # Others
 ["O1", "People and machines in the aisle; safety stops", "the scanner or an operator stops the rover mid-insertion or mid-set-down; the bay is left half in", "all", "stops per bay", "per bay", "not found", "Leapting: crew interaction the primary safety constraint; a two-module buffer kept; rate not found", "published (qualitative)", f"{LEAP} ; {SICK}", "with added: a stop at a random time and the controller's recovery"],
 ["O2", "Battery, drive and electronics faults; heat", "the rover stops with a bay held or half placed", "all", "faults per hour", "per hour", "not found", "Leapting: overheating downtime at 43-48 C; no fault rate published by any maker found", "published (qualitative)", f"{LEAP} ; {ARENA_BUILT}", "no"],
 ["O3", "The rover's stop", "the bay arrives off its place and heading", "entry", "stop place, heading, pitch", "m; deg", "uniform", "+/-0.10 m, +/-1.0 deg, pitch +/-1.1 deg", "ours (166, 215)", SCENE, "yes (drawn)"],
 ["O4", "Tyres and their ground", "body modes and settle differ by site", "alignment to release", "tyre vertical stiffness", "kN/m", "flags", "150-500 kN/m (128); envelope tyre 215", "published (in 128, 379)", SCENE, "yes (--tyre-k; sensed by mode_sense)"],
]

LINK = re.compile(r"^https?://\S+$")


def source_ok(s):
    return s == "ours" or all(LINK.match(p.strip()) for p in s.split(";"))


def table():
    out = ["| id | cause | what goes wrong | phase | quantity that varies | spread | basis | source | could today's scene show it |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in ROWS:
        d = dict(zip(COLS, r))
        src = "ours" if d["source"] == "ours" else " ".join(f"[link]({p.strip()})" for p in d["source"].split(";"))
        out.append(f"| {d['id']} | {d['cause']} | {d['fails']} | {d['phase']} | {d['what']} ({d['unit']}) | {d['spread']} | {d['basis']} | {src} | {d['sim']} |")
    return "\n".join(out) + "\n"


def csv_text():
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLS)
    w.writerows(ROWS)
    return buf.getvalue()


def splice(readme, tab):
    a, b = "<!-- R1 -->\n", "<!-- /R1 -->"
    i, j = readme.index(a) + len(a), readme.index(b)
    return readme[:i] + tab + readme[j:]


def main():
    mode, path = sys.argv[1], sys.argv[2]
    here = os.path.dirname(os.path.abspath(__file__))
    bad = [r[0] for r in ROWS if len(r) != len(COLS) or not source_ok(r[9])]
    if bad:
        sys.exit(f"rows with a bad source or shape: {bad}")
    readme = open(path).read()
    want = splice(readme, table())
    csv_path = os.path.join(here, "causes.csv")
    if mode == "--write":
        open(path, "w").write(want)
        open(csv_path, "w").write(csv_text())
        print(f"wrote {len(ROWS)} rows")
    else:
        ok = readme == want and open(csv_path).read() == csv_text()
        print(f"{len(ROWS)} rows, every source a link or 'ours': yes; README and causes.csv match: {'yes' if ok else 'NO'}")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
