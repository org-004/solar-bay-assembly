"""R1's rows (task 411): writes causes.csv and prints the README's table.

Run: python3 -I docs/rover-cell-fault-causes/rows.py [--check README.md]
--check: every row's source is a link or "ours", and the README's R1 table equals what this prints.
"""
import csv, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["id", "cause", "what_goes_wrong", "operation", "quantity", "spread", "distribution",
        "basis", "source", "physics_today"]
GH = "https://github.com/org-004/solar-bay-assembly/blob/"
ROWS = [
 # --- weather on the parts ---
 ["W1", "Wind on a module held by suction", "gust load adds to the arm's torque and the grip's load; the 2.70 m2 sail moves the module off its set-down gate (3 mm, 0.15 deg)",
  "module take, carry, set", "gust at 10 m (force at 2 m, Cn 1.2)", "8-15 m/s gust: 65-229 N = 0.20-0.72 of the module's weight, 0.10-0.34 of module + gripper; site hours over 12 m/s gust 7.3-7.7 %",
  "site's hourly gust record (empirical)", "derived (force); published (site record; lifter limit 8 m/s)",
  "https://www.ggrgroup.com/news/ggrs-guide-to-using-cranes-and-vacuum-lifters-in-windy-weather/ ; " + GH + "main/docs/site-weather/report.md",
  "with added: a wind force (xfrc_applied) on the carried body; slip needs a suction model (today a weld)"],
 ["W2", "Wind on modules left standing on the pallet", "the outer modules of a part-emptied pallet tip over or fall against the arm",
  "module take (pallet)", "gust; lean from vertical; modules left", "one module at 5 deg lean tips at a 5.2 m/s gust (2 deg: 3.3); Beaufort 5 (8.0-10.7 m/s) tips a stack of 2-4; maker: Beaufort 5 overturns < 10 modules at > 85 deg",
  "site's hourly gust record; lean uniform 0-5 deg (ours)", "published (maker); derived (tip speed)",
  "https://canalsolar.com.br/en/problems-in-transporting-large-photovoltaic-modules/ ; https://aikosolar.com/wp-content/uploads/2025/07/Unpacking-Manual-202507.pdf",
  "with added: the pallet's modules as free bodies with contacts and a wind force (today a pallet_hold weld)"],
 ["W3", "Wind on a released module before its rivets", "the module lifts or slides off its located place between release and the first rivet",
  "module set to first rivet", "gust; net normal-force coefficient of a flat module near the ground", "lift-off at 17.7 (Cn 1.2) to 35.4 m/s (Cn 0.3) gust at 10 m; sliding earlier, not quantified",
  "Cn uniform 0.3-1.2 (ours)", "ours (Cn); derived (speed)", "ours",
  "yes, with added wind force on the free module (its contacts and friction 0.61 exist)"],
 ["W4", "Rain, thunder, heat", "the cell stops: module makers forbid handling wet modules and unpacking in rain; lightning; crew heat rule",
  "all", "rain > 1 mm/h; thunder; > 35 C", "0.41 + 0.15 + 0.28 h a day lost at the reference site (each alone)",
  "site's hourly record", "published",
  "https://cdn.shopify.com/s/files/1/0079/6003/5417/files/Trina-Solar-Panel-Installation-Manual-IEC-UL-July-2017-EN.pdf ; " + GH + "main/docs/site-weather/report.md",
  "no (a stop rule, not physics)"],
 ["W5", "Dew on the glass at the morning start", "suction on a wet face loses shear grip (see G1)",
  "module take", "nights with dew", "15-95 % of nights (US grasslands); > 75 % (Almeria, semi-arid coast); dust makes dew form above the dew point",
  "seasonal, site-dependent", "published",
  "https://www.seas.ucla.edu/~pilon/Publications/SOLMAT2021-effect%20of%20droplets%20on%20solar%20cells.pdf",
  "with added: a suction model whose shear limit is mu x vacuum force"],
 # --- the glass and the grip ---
 ["G1", "Wet or dusty glass under the cups", "the module slips in the cups on the vertical pick from its edge (shear) or on fast moves",
  "module take, carry", "friction coefficient cup-glass", "dry glass 0.5; wet 0.2-0.3; a grip sized at S 2 for 0.5 is left at S 0.8-1.2 when wet",
  "two states (dry / wet)", "published",
  "https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup",
  "with added: a suction model (shear limit mu x vacuum force)"],
 ["G2", "Dust or grit under a cup's lip", "a leak: vacuum falls, the cup lets go or the pick is refused",
  "module take", "leak rate / vacuum level", "not quantified anywhere found; dirty surfaces named a top vacuum-gripper problem",
  "none found", "published (qualitative)", "https://blog.robotiq.com/bid/53128/Vacuum-cups-robot-gripper-Top-5-problems",
  "no (needs a vacuum flow model)"],
 ["G3", "Swivelling a held module (edge pick to face down)", "the grip's safety factor drops when the module turns through vertical",
  "module take to carry", "safety factor required", "S >= 1.5 smooth dense parts; >= 2 rough/oiled; >= 2.5 when swivelling",
  "fixed rule", "published",
  "https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/system-design-calculation-example/theoretical-holding-force-of-a-suction-cup",
  "with added: a suction model"],
 # --- the pallet ---
 ["P1", "Pallet as the forklift sets it", "the pallet sits off its nest; the arm's first pick misses or the pallet sits outside the arm's reach or tilted",
  "pallet delivery, module take", "pallet place and yaw on the pad", "ours: +/-50 mm, +/-3 deg; unloading pads inclined < 5 deg (maker)",
  "uniform (ours)", "ours (place); published (tilt rule)", "ours",
  "with added: pallet pose spread in the plan; a pallet model (today a weld)"],
 ["P2", "Modules inside the box", "each module stands at a different place and lean; the stack leans as it empties",
  "module take", "place along the long edge; lean", "box 44 mm longer than the module (+/-22 mm); 35 mm free across 31 modules: lean up to 1.8 deg",
  "uniform", "derived from a maker's box table",
  "https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf",
  "with added: module pose spread at the take (the pallet is a weld today)"],
 ["P3", "Packaging that varies", "straps, corner protectors, carton or the interconnecting straps of stacked pallets left on: the pick is blocked or the module is dragged",
  "pallet opening, first take", "packing method", "five standard packing methods at one maker; pallets shipped stacked two high with interconnecting straps; internal straps cut with the modules leaning on a support",
  "categorical", "published",
  "https://www.jinkosolar.com/uploads/STORAGE%20AND%20UNPACKING%20INSTRUCTION%20Of%20PV%20Module-1.pdf ; https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf",
  "no"],
 ["P4", "Ground under the pallet wet, soft or inclined", "the pallet settles or leans while it empties",
  "module take", "pallet tilt", "maker: do not unpack from a wet, soft or inclined area (no figure)",
  "none found", "published (qualitative)",
  "https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf",
  "with added: a pallet model on a tilted pad"],
 ["P5", "Module damaged in the pallet", "cracked glass or bent frame: the module must be seen and set aside",
  "module take", "share of modules damaged at delivery", "not found for delivery; forklift backrests named the leading cause of damage; field breakage 1-2 % (after install, not handling)",
  "none found", "published (qualitative; field rates)",
  "https://static.longi.com/LON_Gi_PV_Module_Unpacking_Handling_and_Storing_Guide_v16_de1d7accd2.pdf ; https://solarbuildermag.com/featured/solar-module-glass-is-spontaneously-breaking-in-the-field/",
  "no"],
 ["P6", "Module hole rows and frame", "the module's two hole rows do not match its rails",
  "module set", "hole rows across the width", "1,096 +/- 2 mm (in 398's budget); frame straightness has an acceptance check (IPC-8701) whose limits were not read",
  "uniform", "published",
  "https://jinkosolar.us/wp-content/uploads/2025/09/30mm-EAGLE-G7B-JKM615-640N-66HL4M-BDV-F1-US.pdf ; https://www.en-standard.eu/publicdoc/ipc_previews/IPC-8701.pdf",
  "with added: hole-row spread in the bay model (bay tests)"],
 # --- the tube ---
 ["T1", "Torque tube bowed as made", "neighbouring rails sit offset across the tube; the module between them cannot take its rivets (play across the tube +/-2.20 a side, 4.4 mm between rails with the module yawed)",
  "rail set, module set", "bow over 10.616 m", "0-22.1 mm (ASTM A500 limit, 1/8 in x ft / 5); offset of neighbouring rails up to 9.5 mm at the tube's ends (4.8 at 11 mm bow, 2.4 at 5.5 mm)",
  "uniform 0 to the limit, random direction (ours)", "published (limit); derived (offset)",
  "https://atlastube.com/wp-content/uploads/2018/02/Comparison-of-ASTM-A500-Grade-C-vs.-CSA-G40.21-50W.pdf",
  "with added: a bowed tube in the bay model (hole sites moved) through the rail gate and locate test"],
 ["T2", "Sun on one side of the tube", "a temperature difference across the tube bows it toward the shade; adds to T1",
  "rail set, module set", "temperature difference across the tube", "2-5 K (ours): bow 2.7-6.8 mm, neighbouring rails offset 1.2-2.9 mm at the ends",
  "uniform (ours)", "ours (dT); derived (bow)", "ours",
  "with added: as T1"],
 ["T3", "Tube's growth with temperature", "hole pitch differs from the calibrated pitch; each rail locates in its own hole so it does not accumulate",
  "rail set", "tube temperature above calibration", "+20 to +40 K: 2.5-5.1 mm over 10.616 m, 0.27-0.55 mm a pitch",
  "uniform (ours)", "ours (dT); derived", "ours",
  "with added: tube length scaled"],
 ["T4", "Modules' growth with temperature", "hole rows grow +0.51 to +1.14 mm (Al) against the tube's +0.27 to +0.62 a pitch",
  "module set", "module temperature", "+20 to +45 K",
  "uniform (ours)", "derived (398 scales the pitch to the frames)", GH + "org/398-find-how-much-of-each-tool/docs/rover-cell-error-budget/README.md",
  "yes, as a hole-row spread"],
 # --- sensing ---
 ["S1", "Structured-light 3D camera in direct sun", "the look returns noise or no points; the rail, module or rivet is placed blind or the step stops",
  "every look", "ambient light at the scene", "tested to 1,500-3,000 lux; direct sun 32,000-100,000+ lux (11-67 x): not feasible unshaded",
  "daylight hours, sun or cloud", "published",
  "https://support.zivid.com/en/latest/camera/support/faq.html ; https://support.zivid.com/academy/camera/capturing-high-quality-point-clouds/dealing-with-strong-ambient-light.html",
  "no (no sensing in physics)"],
 ["S2", "Stereo depth camera in sun and glare", "works in strong light but glare and textureless glass give wavy or missing depth",
  "every look", "glare; texture", "range degrades past ~4 m outdoors (users); maker: use sunlight, avoid glare",
  "none found", "published (maker deck; user reports)",
  "https://forums.intel.com/cipcp26785/attachments/cipcp26785/feeditem_no_topic/6363/1/BKM-For-Tuning-D435-and-D415-Cameras-Webinar_Rev3.pdf",
  "no"],
 ["S3", "Lidar in rain and dust", "fewer points and lower intensity; dust clouds are seen as obstacles",
  "rover index, safety field", "rain rate; airborne dust", "point count and intensity fall through light rain 10-20 mm/h to intense 30-40 mm/h",
  "site's rain record", "published", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10051412/",
  "no"],
 ["S4", "Dust or water on a camera window", "a smeared or blocked look",
  "every look", "window soiling", "not found", "none found", "ours", "ours", "no"],
 # --- fastening ---
 ["F1", "Rivet misfeed or jam in the feed", "no rivet in the nose, or two; the set is skipped or the head jams",
  "rivet set", "feed faults per rivet", "rate not published; makers detect a jam by the mandrel-collection window timing out",
  "none found", "published (failure mode only)", "https://patents.justia.com/patent/6240613",
  "no (fastenings not in physics)"],
 ["F2", "Spent mandrel not broken or not cleared", "the next rivet cannot load; or a set looks done and is not",
  "rivet set", "mandrel break / disposal", "rate not published; verified by the break signal or force-stroke energy",
  "none found", "published (failure mode only)", "https://patents.google.com/patent/EP0738551 ; https://patents.google.com/patent/US7024746",
  "no"],
 ["F3", "Rivet tip misses its passage", "the tip lands on the frame; a retry or a damaged flange",
  "rivet set", "tip position at the slot", "+/-1.40 capture; 398's budget: sum 0.841, RSS 0.342, cross-talk 0.369 mm",
  "RSS of 398's terms", "derived (398)", GH + "org/398-find-how-much-of-each-tool/docs/rover-cell-error-budget/README.md",
  "with added: sensing and the rivet head (the tip is not in physics)"],
 # --- base, rover, power ---
 ["B1", "Bed settling or softening after rain", "a station's base tilts during the day; its calibration drifts",
  "all arms", "pad stiffness; settlement over a day", "pad design 100 MN/m3 (sources 30-430); settlement over a day not found; wetter aggregate deforms more",
  "none found", "ours (drift); published (pad range, in skid study 386)", "ours",
  "with added: base pose offsets on the fixed bases"],
 ["B2", "Rover's stop at a station", "the tube stops off its expected place",
  "rover index", "stop place", "a 1,350 kg AMR docks to a marker within +/-2-3 mm, +/-0.25 deg (controlled conditions)",
  "uniform", "published (analogue)", "https://mobile-industrial-robots.com/ko/products/robots/mir1350/specifications",
  "with added: the rover's index (not run in physics today)"],
 ["E1", "Power dip on the site supply", "drives stop (mains failure), the line stops; held parts rely on vacuum hold",
  "all", "sags below 70 % a year", "about 18 a year (EPRI DPQ, distribution customers); about 12 a year (PG&E); KR C4 mains tolerance -10/+10 %",
  "Poisson (count a year)", "published",
  "https://PGE.com/assets/pge/docs/contact-us/report-an-issue/Short_Duration_Voltage_Sags.pdf ; https://wtp.hoechsmann.com/de/lexikon/pdf/kuk_kr_c4_en_2013.pdf",
  "no"],
 ["E2", "Cold morning", "an arm below its operating temperature must warm up before running",
  "all", "ambient temperature", "KUKA sheets list operation from +5 or +10 C to +55 C (the KR 210 R2700-2's own sheet not read)",
  "site's hourly record", "published (sibling arms)", "https://www.csir.co.za/sites/default/files/Documents/Annexure_A%5B1%5D.pdf",
  "no"],
]

def check_sources():
    bad = []
    for r in ROWS:
        parts = [p.strip() for p in r[8].split(";")]
        if not all(p == "ours" or p.startswith("http") for p in parts):
            bad.append(r[0])
    return bad

def table():
    out = io.StringIO()
    out.write("| id | cause | what goes wrong | operation | quantity that varies | spread | source | physics today |\n")
    out.write("|---|---|---|---|---|---|---|---|\n")
    for r in ROWS:
        src = " ".join(p.strip() if p.strip() == "ours" else f"[link]({p.strip()})" for p in r[8].split(";"))
        cells = [r[0], r[1], r[2], r[3], r[4], f"{r[5]} ({r[7]})", src, r[9]]
        out.write("| " + " | ".join(c.replace("|", "/") for c in cells) + " |\n")
    return out.getvalue()

def main():
    with open(os.path.join(HERE, "causes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(ROWS)
    bad = check_sources()
    t = table()
    if "--check" in sys.argv:
        readme = open(sys.argv[sys.argv.index("--check") + 1]).read()
        ok = t in readme and not bad
        print(f"rows {len(ROWS)}; sources not a link or 'ours': {bad or 'none'}; table in README: {t in readme}")
        sys.exit(0 if ok else 1)
    print(t, end="")

main()
