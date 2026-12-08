# Published cycle times, with feeding, for line I's process steps (task 310)

Line I (`rover_cell/layouts/rover_cell_line_i.json` at d1eed85, the `_m8` twin the same) takes
every process time as `basis: "ours"`. This page gives, for each of its seven steps, the best
published cycle found that includes feeding and engaging the part, and a verdict. Sources were
read 2026-12-08 UTC. Marks: **P** published by the maker, **D** derived here from published
figures, **mkt** a maker's marketing claim without stated conditions. No figure here is a
measurement.

Verdicts: **backs** (a maker's fed cycle for an equivalent operation, at or below ours),
**lengthens** (a qualifying figure longer than ours), **partial** (a figure exists but excludes
feeding or engaging, or is for a different part), **none** (nothing found; what was searched).

## The table

| step | ours | best published cycle | source | feed + engage included? | published for | verdict |
|---|---|---|---|---|---|---|
| rail take (gripper closes on the rail in its magazine) | 2.0 s | 0.15 s jaw closing (P) | [S9] SCHUNK PGN-plus 160 | no: jaw motion only, "valve switching times, hose fill times, or PLC reaction times are not included" | 2-finger pneumatic parallel gripper, 160-1, recommended workpiece 8.2 kg (rail 5.12 kg) | **partial**: the jaws' stroke only; no published cycle of a gripper finding and closing on a part in a magazine |
| rail set (tab into the tube's hole) | 3.0 s | 3.3 s position-only peg insertion (research, not a maker) | arXiv 2103.05140 (already in `library`, run 198) | engaging yes, feeding no | lab peg-in-hole, not a tab into a tube | **partial**: research figure for a different part; none from a maker |
| strap bolt (M8 to 17.6 N m, nut and bolt pre-fitted) | 6.0 s | **from 1.6 s** fed robot screwdriving (P); < 1.5 s a tightening (mkt) | [S3] Weber RSF25; [S4] Atlas Copco FTM32 | yes (fed screw, swivel-arm preload, run down, torque) | screws, **up to 15 N m** (ours 17.6), drive up to 8,000 r/min; FTM32: torque and size not stated | **partial**: a fed *screw* cycle below our torque; no maker publishes a cycle for a socket engaging a pre-fitted M8 nut to 17.6 N m. Would shorten (1.6 s against 6.0) if it held |
| module take (cups on the glass, module in its pallet) | 2.0 s | none isolating the take; whole cells: 55 s a module robot-loaded framing (P, 2012) | [S11] ATS Solstice brochure | yes, but the whole station, not the grip | 60/72-cell module framing station | **none** for the step (searched: Schmalz solar pages, LiSEC RHV, ABB glass handling, Mondragon layup, ConfirmWare and ATS framing) |
| module set (lowered onto two rails into the noses' capture) | 3.0 s | none isolating the set; same whole-station figures | [S11] | as above | as above | **none** for the step (same search) |
| blind rivet set from below, fed head, start to start | 3.0 s | **2 s** "Arbeitszyklus (theoretisch)" (P) | [S1] Gesipa GAV HF brochure 04/2023 | yes: bowl feeder, hose feed up to 25 m, set, mandrel vacuum removal | blind rivets 4.8-8.0 mm "aller Werkstoffe" (stainless included), setting force 25,000 N at 5 bar, head ≤ 19 mm; our ABP-4U8 ¼ in (6.4 mm) stainless bulbing is in range | **backs** (2 s ≤ 3.0 s); "theoretical", and no maker publishes feeding of Huck's bulbing rivet (Gesipa's own G-Bulb is the fed equivalent). Contrary figure: Avdel Avimat ≈ 5 s average [S2] |
| rover grips / releases / aligns the tube | 5.0 s each | grip, release: **1 s or more** clamping, 1 s or more unclamping (P); align: none | [S10] SMC CKZT power clamp | engaging yes (the arm closes on the part); no feeding applies | pneumatic power clamp (car-body tooling) | **partial**: grip and release have a comparable powered clamp, not the rover's mast cradle (suggests 5 s is long); align (settle at a place, lock the roll) has **none** (searched: power clamps, lifts; the rover's own sensing and lock is published by no maker) |

## Sources

Each quoted sentence was read in the document named; PDFs with `curl` and `pdftotext -layout`.

- **[S1] Gesipa (SFS Group Germany GmbH, Division Riveting), "GAV" brochure, German, imprint
  "GESIPA® 04 /2023"** (PDF created 2023-04-20).
  <https://irp.cdn-website.com/0587831a/files/uploaded/GAV_Broschuere_DE_2023.pdf> (a
  distributor's copy of Gesipa's brochure). Page 16 (PDF page 17), table "Gegenüberstellung
  GAV 8000 eco / GAV 8000 electronic und GAV HF": **"Arbeitszyklus (theoretisch) 1,25 Sek. |
  2 Sek."** (GAV 8000 | GAV HF). Page 8: GAV HF "Blindniet-Abmessungen von 4,8 mm bis Ø 8,0 mm
  aller Werkstoffe", "Setzkraft bis 25.000 N bei 5 bar", "Setzkopfdurchmesser bis 19 mm",
  "Förderweiten bis zu 25 m", "Fördertopf-Füllstandsanzeige", "Nietdornentsorgung über
  Vakuumsystem". GAV 8000: "Bis Ø 5 mm Edelstahl" (too small for ¼ in stainless). **P.**
  Gesipa GAV neo (<https://www.gesipa.com/products/industry-solutions/application-specific-setting-tools/gav-neo/>):
  "Cycle time approx. 2 seconds, up to 30 rivets per minute", rivets ≤ Ø 6.45 mm, head ≤ 16 mm,
  no material stated. **P.**
- **[S2] Stanley Engineered Fastening, Avdel Avimat Automated Assembly System** product page
  (<https://www.stanleyengineeredfastening.com/en/Total-Systems/Rivet-And-Lockbolt-Fastening-Systems/Avdel-Avimat-Automated-Assembly-System>,
  read through web.archive.org capture 2025-03-18; the live site refuses scripts):
  "Continuous fastener feed with average cycle time of approximately 5 seconds." and "for
  breakstem fasteners ... placing head that can be mounted separately and work in any
  position." No size or material. Avdel "Automated Assembly Solutions" UK leaflet (PDF
  2014-12-23, same site via the archive): "Can be used in combination with robots" and "Fully
  automatic fastener feed"; no seconds. **P** (≈ 5 s, conditions unstated).
- **[S3] WEBER Schraubautomaten GmbH, "Technical brochure"** (PDF created 2025-06-13),
  <https://www.weber-online.com/wp-content/uploads/Technical-brochure-WEBER-Schraubautomaten-1.pdf>.
  Page 48 (PDF page 48), "Robot-assisted screwdriving system RSF25", Technical data: "Torque [Nm]
  up to 15", "EC drive [rpm] up to 8.000", **"Cycle time [s] from 1,6"**. PDF page 21, SEM | SEK
  "For DIN-, flange- and application specific nuts SEM", "Suitable for automatic feeding", SEM30
  "Torque range [Nm] 3 - 30", "Nut size (SEM) M5 - M10": the right tool for a fed M8 nut, **no
  cycle published**. PDF page 28, feeders: "Cycle times as fas[t] as 0.8 seconds" (feeding
  only). **P.**
- **[S4] Atlas Copco, "Screw feeder" page, FTM32 Series Fixtured Tightening Module**,
  <https://www.atlascopco.com/en-uk/itba/industry-solutions/tighteningsolutionsandservices/screw-feeder>:
  "Reduces tightening cycle time down to less than 1.5 seconds per tightening." No torque or
  size stated. **mkt.** Already known (`library`): QST34-20CT rundown D ≈ 1.0-1.3 s, excluding
  presenting the nut.
- **[S5] DEPRAG**: searched the DEPRAG Plus (Universal Robots marketplace) and Adaptive DFS
  (Thomasnet press release, 15 N m maximum) pages through search-result text, not opened:
  "reduced cycle time due preload function", feeds screws and nuts. **No seconds found.**
- **[S6] Desoutter, RAPID screw-feeding leaflet**
  (<https://files.desouttertools.com/content/leaflet/RAPID-Screwfeeding-system_leaflet_Desoutter_EN.pdf>):
  "significantly improved cycle time", "Best cycle time"; asks the buyer to state the cycle
  time. **No seconds published.**
- **[S7] Bosch Rexroth**: searched its tightening-technology pages and press releases (Nexo
  cordless nutrunner); no fed or robot cycle in seconds found. **None.**
- **[S8] Böllhoff, "RIVKLE automatic setting machines for blind rivet nuts"** (file name 2310,
  <https://media.boellhoff.com/files/pdf13/rivkle-automatic-setting-machines-for-blind-rivet-nuts-en-2310.pdf>):
  for an M8 robot/automatic-fed head "Loading / speed 1,7", "Setting 0,9", "Spin off 0,8"
  (D 3.4 s a part), "Max production rate 13 RIVKLE®/min". A blind rivet **nut**, not a blind
  rivet: **partial** for the rivet row. RIVQUICK (Böllhoff's fed blind rivet) catalog refused
  the download (403). Huck/Howmet: Broetje-Automation news 2021-05-12
  (<https://broetje-automation.de/news/broetje-automation-demonstrates-fully-automatic-installation-of-ergotech-single-sided-fasteners-on-powerrace-robotic-system/>)
  "The additional cycle time for the fastener installation is less than 10 seconds." for a
  robot-fed Ergo-Tech blind bolt (5/32-5/16 in, aerospace): an upper bound, not a figure;
  Howmet publishes no feeder for its bulbing rivets.
- **[S9] SCHUNK PGN-plus 160 datasheet** (distributor copy,
  <https://cdn.logic-control.com/docs/schunk/Product%20Datasheets/PGN-Plus%20160%20Gripper%20Datasheet.pdf>),
  technical data, PGN-plus 160-1: "Closing/opening time [s] 0.15/0.15", "Recommended workpiece
  weight [kg] 8.2"; note: "Closing and opening times: are purely the times that the base jaws or
  fingers are in motion. Valve switching times, hose fill times, or PLC reaction times are not
  included". **P.**
- **[S10] SMC, PowerClamp CKZT series catalog**
  (<https://ca01.smcworld.com/catalog/PowerClamp-en/mpv/PowerClamp-CKZT-X_en/data/PowerClamp-CKZT-X_en.pdf>,
  PDF 2023-03-17), page 3, specifications: **"Operating time Clamping: 1 sec. or more,
  Unclamping: 1 sec. or more"**. **P.**
- **[S11] ATS Automation, "Solar Module Assembly" brochure** (© 2012,
  <https://atsautomation.com/wp-content/uploads/sites/9/2020/05/6_0-ATS-Solar-Module-Assembly-Brochure.pdf>,
  read through web.archive.org): Solstice auto framing "Robotic load of framing station",
  "55 seconds per module". A whole station. **P.** Also seen and not usable for a step: Schmalz
  "cycle times of less than one second" for *cells* and wafers (mkt); Mondragon LU10000 layup
  44 s a cycle (strings); ABB/Guardian float-glass sheets, two in 35 s (news; page did not load).

## What the evidence moves (R4, line I's bay of 9, no replanning)

The score's `process` block (`rover_cell/scores/rover_cell_line_i.json`) holds 189.385 s, all
assumed, 53.095 s of them critical. The rivet set is not a kind of its own: a module_set step's
seconds are its row's 3.0 s **plus** one 3.0 s rivet set **plus** 0.265 s heads' drop (RivetSeconds
in `layout/layout_line.cc`), 6.265 s a module, 9 × 6.265 = 56.385 s.

| | all s | critical s |
|---|---|---|
| assumed today | 189.385 | 53.095 |
| backed if adopted (rivet set: 9 × 3.0; critical: 22.102 × 3.0 / 6.265) [D] | **27.0** | **10.58** |
| assumed after | 162.4 | 42.51 |
| critical move where the qualifying figure differs (rivet set 2 s against 3 s: 10.58 × 2/3) [D] | | **−3.53** (10.58 → 7.06) |
| if Avdel's ≈ 5 s held instead (10.58 × 5/3) [D] | | +7.06 |
| not qualifying, for scale only: strap bolt at RSF25's 1.6 s (11.993 × 1.6/6) | | −8.79 |
| not qualifying, for scale only: clamp at SMC's 1 s (5.0 × 1/5) | | −4.00 |

The critical share of module_set is split pro rata over its three parts (D, an assumption: the
plan does not record which part of a step lies on the chain).

**The scorecard would count 0 of these 27.0 s today:** it reads one basis per kind from the
work rows, and the module_set row also carries the module's lowering (3.0 s, unbacked). For the
27.0 s to count, the next line run splits the rivet seconds into their own kind in
`layout/scorecard_process.cc` (basis from the line block) or gives the line a
`rivet_set_basis` field; that is planner/scorecard work this task did not touch.

## Proposed basis and source, ready to paste

Only the rivet set is backed. Work rows take `basis` and `note` only (no `source` field:
`layout/layout_read.cc`), and `rivet_set_s` lives in the line block, so the proposal is:

```json
"rivet_set_s": 2.0,
"rivet_set_basis": "vendor_fed",
"rivet_set_source": "Gesipa GAV HF brochure (SFS Group Germany, Division Riveting, 04/2023), p. 16: 'Arbeitszyklus (theoretisch) ... 2 Sek.'; blind rivets 4.8-8.0 mm all materials, 25 kN, bowl feed and hose up to 25 m (p. 8). docs/rover-cell-process-sources/README.md (task 310)."
```

The two `rivet_set_*` fields are new (the reader rejects unknown fields today). Keeping 3.0 s
with `vendor_fed` is the conservative reading: Gesipa's figure is "theoretical" and our 3.0 s
is start to start for four heads at once. Every other row keeps `"basis": "ours"`.

## Put to the owner as measurements

Nothing published qualifies for: **strap bolt** (a socket finding a pre-fitted M8 nut and
running it to 17.6 N m: time it on a QST34 or Weber SEM30, ~30 rundowns), **rail take**, **rail
set**, **module take**, **module set**, and the **rover's grip, release and align**. The rivet
set's 2 s is a maker's theoretical figure for the head, with a bulbing rivet not shown fed:
a timed bench run of ABP-4U8 or G-Bulb 6.4 through a GAV HF would turn it into a measurement.
