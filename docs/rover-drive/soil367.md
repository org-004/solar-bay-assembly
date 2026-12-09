# The laden rover on the soils solar sites are built on (task 367)

Script: `python3 -I docs/rover-drive/soil367.py [--check]` (stdlib, from the repository's root); output in
`soil367_output.txt`. Basis: pub (published), der (derived here), ours (assumed by us).

## R1: published soil strength of ground like the rover's aisles

Cone index (CI) or penetration resistance (PR) with a 30° cone. Brixius uses CI averaged over 0-150 mm.

| # | ground | value | wet / dry | source (pub) |
|---|---|---|---|---|
| 1 | Agri-PV site after construction, Brandenburg (DE), Arenosol (sand), trafficked between tracker rows | PR 4.1 MPa between rows, 3.7 MPa near posts at 20-25 cm; topsoil (4-9 cm) significantly above the untrafficked control (values in a figure only); control's highest 4.7 MPa at 70-75 cm | moist: 14-22 vol % in Dec 2024, near these sands' field capacity (20-25 vol %) | Grahmann, Reis Dos Santos Bastos, Donat, Rohlmann, Reckling (2026), *Sci. Rep.*, doi:10.1038/s41598-026-65268-z |
| 2 | Rancho Seco Solar II (160 MW, Sacramento Co., CA), gravelly / sandy loam, 0-61 cm | interspace between rows harder than under the panels' drip line through the profile; 51 of 260 readings at the device's 6.5 MPa ceiling | dry-season Mediterranean; moisture higher under panels | Krasner ... Hernandez (2025), *Front. Environ. Sci.* 13, doi:10.3389/fenvs.2025.1646181 (values in figures only) |
| 3 | soils under machine traffic (forestry, farm) | PR < 0.5 MPa insufficient to support traffic; > 0.7 MPa sufficient | the wet limit | USDA Forest Service NTDP 2125-1815 (2022), *Identifying Soils Trafficability*, p. 17, citing Droogers et al. 1996 and Rab et al. 2005 |
| 4 | clay | bearing capacity 800 kPa dry in summer, as low as 100 kPa wet in winter | both | same, citing Rab et al. 2005 |
| 5 | military vehicles, surface (critical) layer | CI < 69 kPa (10 psi) non-trafficable; > 2,068 kPa (300 psi) trafficable for 50 passes | any | same, p. 14, citing US Army 1981, 2003 |
| 6 | farm soils, tractor traction | CI 450 kPa wet, soft or loose sandy to 1,800 kPa heavy, dry, uncultivated; ~900 kPa tilled | both | tractor-traction literature as quoted in arXiv 2604.17991 (EcoTIM, 2026); secondary |
| 7 | Pacolet sandy loam field, Auburn AL, hardpan (peak CI) | mean 3.29 MPa (1.23-5.86) on a wet date, 4.12 MPa (1.68-8.69) dry; n = 198 / 200 | wet and dry | Tekeste, Raper, Schwab, Seymour, *Soil drying effects on spatial variability of soil hardpan attributes on Pacolet sandy loam soil* (ASABE) |
| 8 | how often: Wagga Wagga AMO (the reference site, Bomen, is beside it) | 72.2 days a year with ≥ 1 mm of rain (1941-2026); 7.4-8.9 a month Jun-Aug, ~4 Jan-Apr | - | Bureau of Meteorology, station 072150 climate statistics |
| 9 | how long soft: CA farm soils after deep wetting | rain-free time to trafficability longest in fine and loamy soils in cold months (numbers not retrieved) | wet | Devine, Dahlke, O'Geen (2022), *Soil Till. Res.* 218, 105316 |

Nothing found gives CI of a solar site's aisle surface (0-150 mm) wet, or how many days a year it is
below a limit. No published soil-strength data for Bomen were found.

**Design range: CI 0.5 to 1.5 MPa and firmer** (over 0-150 mm). Firm (1.5) is a dry or a
construction-trafficked aisle (rows 1, 2, 7: compacted solar ground is 3.7-4.1 MPa at depth even when moist);
medium (0.7) is the published "sufficient for traffic" bound for wet ground (row 3); **the soft end, 0.5 MPa,
is the published limit below which ground does not support traffic** (row 3; row 6's wet soft soil, 0.45). 327's
0.3 MPa is below that limit: ground no machine should work, so a working rule, not a design case. How often an
aisle is below 0.5 MPa: unknown; bounded by the 72 rain days a year at Wagga, most in winter (rows 8, 9).

## R2-R4 (from `soil367_output.txt`, laden 2,828.6 kg, 15 % along with 5 % across, Brixius at 20 % slip)

| CI MPa | start (1 m/s²) | steady climb | steepest start, 1 m/s² / creep |
|---|---|---|---|
| 1.5 | 1.80x | 2.54x | 44.0 % / 56.1 % |
| 0.7 | 1.15x | 1.52x | 21.3 % / 32.7 % |
| 0.5 | **0.86x** | 1.10x | **8.2 %** / 19.0 % |
| 0.3 | 0.50x | 0.62x | 0 % / 0 % (cannot move on the flat: 0.90x) |

The tyre's deflection (327's 0.20, ours) moves this most: at run 128's published central tyre (300 kN/m,
deflection 0.14) the soft end gives 0.73x and medium 1.00x; at run 128's soil tyre (150 kN/m, 0.28) 1.01x.

R3, at 0.5 MPa: lower inflation to run 128's soil tyre (0 kg) 1.01x; with a gentle start on soft ground
(0.3 m/s², ~2.3 s an uphill start, outside `placed_s`) **1.21x, steepest start 23.1 %: recommended**. Wider
6.50-10 at the 180 mm cap 0.89x (not enough); 6.00-16 (175 x 750 mm, +25 kg ours, fit unchecked) 1.20x.
And a rule: no work when the aisle's topsoil is below 0.5 MPa.

R4: the empty rover braking down 15 % + 5 % at 0.5 MPa: 1.73x at 1 m/s², greatest 2.77 m/s² (laden 1.57x, 2.39).

Assumptions that are ours: tyre deflection 0.20 (and the options' values), slip 20 %, mass-centre heights
0.80 / 0.55 m, the friction circle for the cross slope, braking traction equal to driving, the 6.00-16's
+25 kg. Brixius was fitted to farm tyres in farm soils; at Bn 4.5-7.5 (the soft end) its error is largest.
