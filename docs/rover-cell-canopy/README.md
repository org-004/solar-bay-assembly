**Withdrawn on 2026-12-10:** the cell is assumed shaded (shade set up on site, not part of the product; task 493); kept as a record.

# A shade canopy over the rail and module stations (task 423)

**Since task 430:** C1 is in line Q (a candidate version, `docs/rover-cell-line-q/`), as the
layout's `canopy`. There it is an obstacle to every arm, the arms are planned under a 3.45 m ceiling
less C16, and the masts are moved off module_arm_a's swing. This page is 423's design on line K,
kept as it was.

421 found that no 3D camera with a stated test condition is shown working at 100 klux at arm's
length, and recommended a skirted canopy over each station with a Mech-Eye PRO S (shown at 80 klux)
for the rail and module looks. This desk study designs that canopy for line K's stations (the module
station 409 builds on) and checks four things together: light at the looks, clearance to every arm's
swept volume (C16), stowed height on the LCG rollback, and wind.

**Basis** of every figure: *pub* (published; the source is in the sources table, with a link), *der*
(derived in `canopy.py` / `sweep.py` by the stated rule), *ours* (an estimate with its reason).

## Headline

- **A canopy that meets light, clearance, stowed height and wind together is buildable: C1, a low
  roof (underside 3.45 m) on two telescoping masts per platform, with short side skirts.** It needs
  two things that are not true of today's line K: **the arms must be re-planned under a 3.40 m
  ceiling**, enforced by a monitored workspace limit, and **the cell must be set down with its
  bay-exit end toward the pole**. The committed plan sends module_arm_a to 4.725 m and
  module_arm_b to 4.291 m. Every pose where an arm takes, sets, waits or stows tops out at 3.134 m.
  The rest of that height comes from the planner's free paths.
- **Without a re-plan, only C2 fits: a tall roof (underside 4.80 m) with 0.075 m to module_arm_a's
  planned path.** It also passes all four checks, but it has the thinnest margins (light 0.093 m of
  hem, clearance 0.075 m). Its wind limit is 16.2 m/s against C1's 30.0 m/s.
- Tightest margins for C1: **light**: the side hems may rise 0.221 m before low sun reaches a look.
  **Clearance**: 0.154 m from mast (−3.25, −1.45) to module_arm_a's committed path, against the
  0.050 m C16 needs. **Stowed height**: the canopy stows at 2.850 m above the skid underside,
  0.046 m under the checker's 2.896 m envelope and below the arms' own 2.8736 m. It does not use the
  41 mm platform a has under 13 ft 6 in. **Wind**: platform b, the lighter one, holds the canopy's
  overturning, and the masts carry it, up to a 30.0 m/s gust. That is with 1.5 on both, against the
  site's 12 m/s stop. The canopy adds no wind downtime.
- Mass: **1,550 kg a platform** (C1; 1,959 for C2). A 6.9 t platform would weigh 8.45 t, 2.25 t under
  the 10.7 t gate. Seconds a module: 0. Set-up: about +10 min a site to deploy and +10 to stow (ours).
- Light under C1 at the looks: **at most 15.5 klux** (summer noon, on a vertical face toward the
  open end). The worst surface in each sun case sees 8.1-15.5 klux, under both PRO S's 80 klux and
  421's 17. No direct sun reaches
  any look at any of 3,581 sun positions at or above 15° over the year at Bomen.
- If the cell is set down in any other orientation, low sun reaches looks through the open −Y end
  (579 of 6,480 look-sun pairs). A −Y skirt would then have to hang beyond module_arm_a's swing,
  at y ≤ −5.4 m. One fact eases low sun: at 15° the direct beam is 59 klux (der), under PRO S's
  80 klux shown.

## Run it

    python3 -I docs/rover-cell-canopy/canopy.py           # every table below (~50 s, standard library)
    python3 -I docs/rover-cell-canopy/canopy.py --check   # exit 0 when this README holds them
    python3 -I docs/rover-cell-canopy/sweep.py            # each arm's swept extremes

`sweep.py` runs the forward kinematics of each arm's model (`models/arm.xml`, `kr20_r1810_2.xml`,
`kr10_r1100_2.xml`) over every joint path of `rover_cell/plans/rover_cell_line_k.json` (three bays).
It is checked against the plan: the module set puts the cup centre at (0, −2.004, 2.004) and the
rail set at (0, 0.856, 1.794). Links are capsules through the joint frames, with radii that are
ours: KR 210 0.30 m, KR 20 0.13, KR 10 0.09. A held module is a 2,382 x 1,134 x 30 mm plate 0.300 m
out on the flange axis.

## R1: the canopy

**Concept C1 (ours).** Each platform carries half the roof, the half on its own side of the lane.
The two halves overlap 0.3 m over the lane: platform a's half carries a fabric flap over b's edge.
The halves never touch structurally, so the platforms stay independent within their ±25 mm set-down
tolerance.

| Part | C1 | Basis |
|---|---|---|
| Plan | roof x −4.80..+4.80 m, y −4.60..+3.90 m (9.6 x 8.5 m; the platforms span x ±3.36, y ±3.03). It covers both stations, the arms' pallet takes, and 1.57 m beyond the bay-exit end | der: chosen from trial footprints (x 4.4-5.2 m, ends −3.0 to −4.6 / +3.0 to +3.9 m, not kept); what each hem may be is in the light tables |
| Height | roof underside 3.45 m, frame 0.20 m deep, top 3.65 m; the arms' ceiling 3.40 m | der: the highest end pose 3.134 m + 0.27 m for re-planned moves; the roof's margin to C16 is checked |
| Frame | per platform: two telescoping steel masts (250/200 mm box, 8 mm) on the outer edge, at a (−3.25, −1.45), (−3.25, 0.95) and b (3.25, ±2.95). A 0.25 m aluminium box-truss spine runs along Y on the masts, with telescoping ends (+1.57 m at −Y, +0.87 m at +Y). Two motorised lateral-arm cassettes on the spine: arms 150 x 75 x 4 mm aluminium at 1.5 m pitch, reaching 3.40 m in to the lane centre and 1.55 m out | ours; the mast positions are the only spots on the outer edges that the committed plan never sweeps (`sweep.py` height map) |
| Fabric | blockout PVC-coated polyester, 0.80 kg/m², 0 % light transmission (EN 410). A dark underside keeps glare off the looks | pub (Sioen Easyfluo T0119E) |
| Skirts | roller blinds hanging from the roof's edges, their edges running in zip guides, each with a weighted hem bar. Sides (±X): hem 2.75 m along the whole length. +Y end: hem 2.40 m, raised to 2.154 m over the bay passage. −Y end (bay exit): no skirt (orientation rule below) | der: the highest hem that keeps every look out of direct sun is 2.97 m at the sides and 2.67 m at +Y |
| Bay passage | ≥ 2.154 m over \|x\| ≤ 1.34 m: bay top 2.004 + C16 + 0.10 sway | der / ours |
| Pallet access | forklifts pass under the 2.75 m side hems (mast collapsed ~2.0-2.2 m, ours). The pallets stand under the roof | ours |
| Orientation rule | tube north-south, bay-exit end (−Y) toward the pole: south at Bomen. At 35.1° S the sun at ≥ 15° never stands far enough south to reach the looks through the open end | der (`site_suns`) |
| Arms' ceiling | each arm limited to 3.40 m by a monitored Cartesian workspace (KUKA SafeOperation class), and the planner given the same ceiling. **This needs a re-plan of line K (layout and plan change, outside this task)** | ours; KUKA's capability not fetched here |

**Clearance (paper check, C16).** There are three readings, in the clearance table below.
(1) The committed plan: C2 clears it, and C1 does not (its roof would be 1.275 m inside
module_arm_a's path). (2) The committed plan held under the ceiling: every point above 3.40 m is
moved down to the ceiling at the same place in plan, our model of a re-plan. (3) The end poses
alone. The rovers stay in the lane under the tube; the canopy has no part in the lane below 3.45 m
except the bay passage, which has 0.396 m over the bay top. The pallets and forklift lanes are
outside every mast. The masts clear the committed plan by 0.154 m (module_arm_a).

**Light.** The model is in `light_at` (der). It adds direct sun where its beam reaches a look, an
isotropic sky (421's 17.4 klux diffuse) through the openings, and ground at albedo 0.25 (ours),
sunlit outside the roof and shaded under it. The direct normal follows Meinel's clear-sky law on
Kasten-Young air mass, scaled to 421's 100 klux at the zenith. The looks are L1 (rail on the tube,
6 points) and L2 (module on its rails, 24 points). Each is checked on its up face and its four
vertical faces. The rivet and nut looks from below, and the pallet and rover-stop looks, stay bare
(421: 2D and stereo), so the pallets need no canopy of their own; C1's roof happens to cover them.

## R2: stowing and deploying

- **Deploy (ours):** two hydraulic rams lift the spine 0.90 m (2.55 to 3.45 m, about 20 s) and
  mechanical pins lock each mast stage. The cassettes drive their arms out (~60-90 s). The spine
  ends telescope out on their own rams. The skirts roll down in their guides. All of it is driven
  from the deck at the cell's control panel, on site power: no crane and no person at height. Stow
  is the reverse. Each platform does this alone before the tilt-bed truck winches it on.
- **Stowed height:** the band along each platform's outer edge (0.65 m wide) tops out at 2.850 m
  above the skid underside. That is under the arms' own 2.8736 m (checker, line K, both platforms),
  so the platform's stowed top stays 4.074 m on the Miller LCG deck: 0.041 m under 4.1148 m. The
  band itself is 0.046 m under the checker's 2.896 m envelope, and 0.109 m from the nearest stowed
  arm. It stays inside the platform's 2.438 m width.
- **Mass a platform:** 1,550 kg (C1), basis by row in the mass table below. On 6.9 t, the heaviest
  designed platform, that gives 8,450 kg against the 10,700 kg gate. Line K's racks carry
  4,209 / 3,615 kg of arms, tools and items (checker, this run).

## R3: wind

Coefficients are pub, from EN 1991-1-4: Table 7.6, monopitch canopy at 0°, cf −1.3 uplift at
blockage 1 (skirts down) and +0.2 down; 7.4.3 signboard cf 1.80 for the skirts; Figure 7.16,
centre of force shifted 0.2 d; air 1.25 kg/m³. The gust pressure is taken directly (ours: the site
stop is a gust). Overturning is taken about the platform's outer edge, against the platform's own
weight: rack mass from the checker plus 1,000 kg of skid (ours, a lower bound), with no anchors and
a factor of 1.5 (ours). Mast stress is bending in the inner 200 mm stage, x 1.5 against 150 MPa
(ours, S355). Arm stress is the longest folding arm as a cantilever, x 1.5 against 140 MPa (6061-T6).

- **C1 stands to a 30.0 m/s gust (der).** At the site's 12 m/s stop it uses 0.14 of the platform's
  restoring moment (x 1.5). **Strike rule (ours): lower it when the forecast gust exceeds 20 m/s.**
  This leaves margin for the arms' joints and the fabric, which are not designed here. Struck, the
  roof sits at 2.85 m in its cassettes.
- **C2 stands to 16.2 m/s.** Its 4.80 m roof and 1.85 m skirts give 4x C1's overturning moment.
- A bought folding-arm awning of the best wind class, EN 13561 class 3 (≥ 110 N/m², about 13.6 m/s
  by makers' tables), must retract close to the site stop. Domestic practice retracts at 8.9-11 m/s.

## R4: bought products against our own

| Product | What | Price | Mass | Stowed | Wind rating | Source |
|---|---|---|---|---|---|---|
| Folding-arm awnings (EN 13561 classes) | motorised cassette awnings, the class of C1's arm cassettes | quote | not found | cassette ~0.3 m | class 2: 70 N/m² (~10.6 m/s); class 3: ≥ 110 N/m² (~13.6 m/s); retract at 28-40 km/h in domestic use | [EU 2019/1188](https://eur-lex.europa.eu/eli/reg_del/2019/1188/oj), [Paramondo manual](https://www.manualslib.de/manual/956957/Paramondo-2000.html?page=25), [Luxaflex](https://www.luxaflex.com.au/stories/folding-arm-awnings-how-much-wind-is-too-much) |
| OpenRoad 270° freestanding vehicle awning | truck-rack awning | US$700 | 23 kg | 2.18 x 0.20 x 0.20 m | 10 mph (4.5 m/s) freestanding, 25 mph (11.2 m/s) with legs and guys | [OpenRoad](https://openroad4wd.com/products/OPENROAD-270-degree-freestanding-awning) |
| Mobile stage with canopy (trailer, hydraulic) | deployable roof on a towed trailer | quote | GVW 4,240 lb (1,923 kg) | trailer | 50-60 mph max | [AustinMap24 spec](https://parcelsfolder.portlandmaine.gov/Files/027/027%20%20C012/Old%20Port%20Festival/2016-01488%20Special%20Events/2.%20Documents/Stage%20-%20AustinMap24_Specs.pdf), [Wenger Showmobile](https://www.wengercorp.com/Lit/Wenger_Showmobile_TS.pdf) |
| Shade trailers (Shade Haven) | towable shade up to 1,200 ft² | not found | half-ton-pickup towable | trailer | not found | [Specialty Fabrics Review](https://specialtyfabricsreview.com/2024/05/13/mobile-shade-solutions/) |
| CAMSS 20EX40G shelter | 40 x 26 ft aluminium-frame shelter, tensioned fabric | GSA/DLA | 1,650 lb (748 kg) | packaged 1,950 lb | design 100 mph (ASCE 7-16); tested 55 mph sustained / 65 gust | [DLA](https://www.dla.mil/Portals/104/Documents/TroopSupport/CloTex/shelters/CAMSS/CAMSS-HIT-20EX40G.pdf) |
| Alaska Structures AK40 | 40 ft wide arch shelter, 20 ft peak | quote | not found | not found | 65 mph | [Alaska Defense](https://alaskadefense.com/?p=386) |
| 40 ft clear-span A-frame tent | 12 m span, 3 m eave, 6061-T6 | quote | not found | not found | not found | [TMG](https://tmgindustrial.ca/products/40-wide-clear-span-a-frame-tent-aluminum-frame) |
| Will-Burt telescoping masts | pneumatic and locking masts, survival wind charts by model | quote | e.g. 25 kg for a portable set | nest 10 ft 5 in (3.18 m) for the 10.3-60 | per chart | [Will-Burt](https://willburt.com/products/telescopic-masts/pneumatic-locking/non-military/pneumatic-locking-non-military-specifications/) |
| Blockout membranes | Sioen Easyfluo T0119E 800 g/m²; Dickson Blockbuster 750 g/m², 0 % | quote | as listed | rolls | n/a | [Sioen](https://leykom.ro/pub/media/catalog/product/file/Fisa_tehnica_Prelate_Sioen_Easyfluo_T0119E.pdf), [Dickson](https://www.trivantage.com/itemfiles/pdfs/tds/Dickson_Coatings_Blackout_BLOCKBUSTER_Specifications.pdf) |

How they compare with our own:

- **No bought product does C1's job whole.** Awnings (EN 13561) give the cassette and arm
  mechanism, but their wind class sits at or below the site's 12 m/s stop. C1 uses their mechanism
  with heavier arms (150 x 75 box). Masts that nest in 2.9 m do not come from mast makers: a 60 ft
  Will-Burt nests at 3.18 m. Hence our own 2-stage rams.
- **Worth looking at, though the task did not ask: a site-erected clear-span shelter over the whole
  cell.** A 12 m (40 ft) span with uprights at x ±6 clears every arm (|x| ≤ 4.36 m). It is rated
  65-100 mph (pub), weighs ~750 kg for 40 x 26 ft, and loads neither platform nor the 41 mm. A
  published buyer's benchmark is 2-3 h with 4-6 people for 40 x 40 ft. At the reference site the
  cell makes 0 moves (406, 408), so it would be raised once a site. Against it: it travels on a
  third vehicle, its gables need openings for rovers and forklifts, and erecting it may need work
  at height. That is not checked here.

## R5: what the canopy adds to the fault count and to set-up

| Row | Rate | Basis |
|---|---|---|
| Wind strike downtime | 0 beyond the site's stop: C1 is struck above a 20 m/s forecast gust (stands to 30.0), and work already stops above 12 | der / ours |
| Skirt into a look or a path | 0 within C16: skirts run in zip guides with hem bars and are ≥ 0.459 m from any swept arm. Bellying in a 0.7 m drop is < 0.1 m (ours) | der / ours |
| Roof fabric sagging onto an arm | 0 for C1: 0.316 m roof margin against ~0.075 m fabric sag (span/20 at 1.5 m pitch, ours). **C2: 0.075 m margin, the same order as the sag: a real risk** | der / ours |
| Direct sun on a look (look miss) | 0 at the site with the orientation rule, sun ≥ 15°. Below 15° the beam can reach a look, but it is under 59 klux (der), inside PRO S's 80 klux shown | der |
| Canopy failure to deploy (ram, motor, pin) | ours, unmeasured: one deploy a site. A failed deploy stops the cell in sun, not in shade | ours |
| Heat | shade keeps the cameras (rated 40-45 °C, 421) under the cell's 35 °C stop more often; not counted | 421 / ours |
| Set-up time | +10 min a site to deploy, +10 to stow (rams ~20 s, cassettes 60-90 s, skirts 30 s, locks and checks); 0 s a module | ours |

## Assumptions and limits

- The swept volumes are those of line K's committed plan. When 409's module station or any re-plan
  changes the paths, run `canopy.py` again: it reads the plan.
- C1's clearance under the ceiling assumes re-planned paths keep the committed plan's plan-view
  places below 3.40 m (`clearances`, mode `clip`). The re-plan itself is not done here.
- Platform frame: z = 0 is the skid underside on the levelled bed; deck at 0.370 m.
- 15° and noon are taken at Bomen (35.1° S) at both solstices. The orientation rule is part of the
  design. The any-orientation case is a sensitivity.
- The canopy does not change the camera choice (421). 421's 17 klux "under a canopy" is its
  estimate. Here, under C1, it is 8-15.5 klux (der).

## Figures (written by `canopy.py`)

<!-- canopy tables: written by canopy.py -->

**Swept tops of line K's arms** (der: FK of the committed plan, 3 bays; link capsules ours)

| Arm | Top, planned paths m | Top, end poses only m | x range m | y range m |
|---|---|---|---|---|
| rail_arm_0 | 3.533 | 2.680 | -2.55 .. 0.43 | -0.01 .. 1.99 |
| rail_arm_1 | 2.680 | 2.680 | -2.80 .. 0.42 | 2.00 .. 3.61 |
| nut_arm_0 | 1.949 | 1.894 | 0.27 .. 1.65 | 0.76 .. 0.89 |
| nut_arm_1 | 1.944 | 1.894 | 0.27 .. 1.65 | 1.91 .. 2.02 |
| module_arm_a | 4.725 | 3.134 | -4.27 .. 1.38 | -5.35 .. -0.81 |
| module_arm_b | 4.291 | 3.134 | -1.29 .. 4.36 | -2.05 .. 2.60 |
| rivet_arm_0a | 1.798 | 1.798 | -1.56 .. -0.26 | -1.41 .. -0.31 |
| rivet_arm_0b | 1.798 | 1.798 | 0.26 .. 1.56 | -1.41 .. -0.31 |
| rivet_arm_1a | 1.798 | 1.798 | -1.56 .. -0.26 | -2.55 .. -1.46 |
| rivet_arm_1b | 1.798 | 1.798 | 0.26 .. 1.56 | -2.55 .. -1.46 |

**The designs** (ours)

| Design | What | Roof underside m | Footprint x .. m | y m | Hem sides / ends m | Bay passage hem m |
|---|---|---|---|---|---|---|
| C1 | low roof over a ceiling: arms held below 3.40 m (re-plan + KUKA SafeOperation zone) | 3.45 | ±4.80 | -4.60 .. 3.90 | 2.75 / 3.45 | 3.450 over |x| ≤ 1.34 |
| C2 | tall roof over line K's committed plan as it is (no ceiling) | 4.80 | ±6.00 | -5.70 .. 4.40 | 3.20 / 4.80 | 4.800 over |x| ≤ 1.34 |

**Light at the looks** (der; worst look and surface; direct beam counted where it reaches)

| Design | Sun | Elev deg | Az deg (cell) | Direct normal klux | Worst look | Surface | Direct klux | Total klux | vs PRO S 80 | vs 421's 17 (its estimate) |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | noon, summer | 78.3 | 0 | 99.5 | L2 module 1 | -y | 0.0 | 15.5 | under | under |
| C1 | noon, winter | 31.5 | 0 | 82.1 | L2 module 1 | -y | 0.0 | 10.6 | under | under |
| C1 | 15°, summer am | 15.0 | 108 | 59.0 | L2 module 1 | -y | 0.0 | 8.1 | under | under |
| C1 | 15°, summer pm | 15.0 | 252 | 59.0 | L2 module 1 | -y | 0.0 | 8.1 | under | under |
| C1 | 15°, winter am | 15.0 | 46 | 59.0 | L2 module 1 | -y | 0.0 | 8.1 | under | under |
| C1 | 15°, winter pm | 15.0 | 314 | 59.0 | L2 module 1 | -y | 0.0 | 8.1 | under | under |
| C2 | noon, summer | 78.3 | 0 | 99.5 | L2 module 1 | -y | 0.0 | 14.0 | under | under |
| C2 | noon, winter | 31.5 | 0 | 82.1 | L2 module 1 | -y | 0.0 | 10.2 | under | under |
| C2 | 15°, summer am | 15.0 | 108 | 59.0 | L2 module 1 | -y | 0.0 | 8.3 | under | under |
| C2 | 15°, summer pm | 15.0 | 252 | 59.0 | L2 module 1 | -y | 0.0 | 8.3 | under | under |
| C2 | 15°, winter am | 15.0 | 46 | 59.0 | L2 module 1 | -y | 0.0 | 8.3 | under | under |
| C2 | 15°, winter pm | 15.0 | 314 | 59.0 | L2 module 1 | -y | 0.0 | 8.3 | under | under |

**Direct sun on any look, all sun positions ≥ 15° over the year at the site** (der)

| Design | Sun positions | Look-sun pairs in direct sun | Highest hem that shades every look -x / +x / -y / +y m | Hem margin m (least) |
|---|---|---|---|---|
| C1 | 3581 | 0 | 2.97 / 2.97 / 3.45 / 2.67 | 0.221 |
| C2 | 3581 | 0 | 3.29 / 3.29 / 4.80 / 2.86 | 0.093 |

**Sensitivity: the cell set down in any orientation** (sun at 15°, 30°, 45° from every 5° of azimuth; der)

| Design | Look-sun pairs in direct sun | Highest hem that shades every look -x / +x / -y / +y m |
|---|---|---|
| C1 | 579 of 6480 | 2.97 / 2.97 / 2.55 / 2.44 |
| C2 | 852 of 6480 | 3.29 / 3.29 / 2.84 / 2.57 |

**Clearance to C16 (50 mm)** (der: least distance from each canopy part to a swept arm capsule or held part; C16 needs ≥ 0.050 m)

| Design | Against | Roof underside m | Skirts m | Masts m | Bay passage m |
|---|---|---|---|---|---|
| C1 | committed plan, held under the ceiling (re-plan) | 0.316 (module_arm_b) | 0.459 (rail_arm_1 +y) | 0.154 (module_arm_a mast (-3.25, -1.45)) | 0.396 |
| C2 | committed plan | 0.075 (module_arm_a) | 0.959 (rail_arm_1 +y) | 0.154 (module_arm_a mast (-3.25, -1.45)) | 0.396 |
| C1 | end poses of every planned path (take, set, wait, stow) | 0.316 (module_arm_b) | 0.817 (module_arm_a -x) | 0.154 (module_arm_a mast (-3.25, -1.45)) | 0.396 |
| C1 | committed plan (no re-plan) | -1.275 (module_arm_a) | 0.006 (module_arm_a -y) | 0.154 (module_arm_a mast (-3.25, -1.45)) | 0.396 |

**Stowed, each platform** (ours: the band along the outer edge; der: margins)

| Item | Top above skid underside m |
|---|---|
| mast nest (2 or 3 stages, 250 mm outer box) | 2.550 |
| spine box truss, 0.25 m deep, on the nests | 2.800 |
| awning cassettes, folded arms and end rollers beside the spine (not on it) | 2.800 |
| weather covers and fixings | 2.850 |
| arms stowed (checker, line K) | 2.8736 |

Stowed top 2.850 m: 0.046 m under the checker's 2.896 m envelope; on the LCG deck 4.074 m, 0.041 m under 4.1148 (the arms' own top leaves 0.041). Least gap from the stowed stack to a stowed arm: 0.109 m.

**Mass a platform** (basis in each row)


C1: half roof 42.1 m², skirts 13.7 m² a platform

| Item | kg |
|---|---|
| fabric, roof (blockout PVC-polyester 0.80 kg/m2, pub) | 34 |
| fabric, skirts (same, 0.80 kg/m2) incl. hems and pockets x1.15 | 13 |
| roller tubes and motors for skirts and roof (12 kg/m of edge, ours) | 160 |
| folding arms (lateral-arm awning class), aluminium 150 x 75 x 4 box, 1.5 m pitch, 5.0 kg/m (ours) | 245 |
| spine truss along Y, aluminium, 25 kg/m incl. telescoping ends (ours) | 212 |
| two telescoping steel masts, 2 stages 250/200 mm box, 8 mm wall, 2.4 m each, +10 % (der, 7850 kg/m3) | 597 |
| mast base frames into the skid runners, braces, pins (ours) | 150 |
| two hydraulic cylinders, power pack, hoses, controls (ours; site power) | 140 |
| **total** | **1550** |
| heaviest platform 6,900 + canopy against 10,700 | 8450 (margin 2250) |

C2: half roof 62.1 m², skirts 34.6 m² a platform

| Item | kg |
|---|---|
| fabric, roof (blockout PVC-polyester 0.80 kg/m2, pub) | 50 |
| fabric, skirts (same, 0.80 kg/m2) incl. hems and pockets x1.15 | 32 |
| roller tubes and motors for skirts and roof (12 kg/m of edge, ours) | 193 |
| folding arms (lateral-arm awning class), aluminium 150 x 75 x 4 box, 1.5 m pitch, 5.0 kg/m (ours) | 333 |
| spine truss along Y, aluminium, 25 kg/m incl. telescoping ends (ours) | 253 |
| two telescoping steel masts, 3 stages 250/200/160 mm box, 8 mm wall, 2.4 m each, +10 % (der, 7850 kg/m3) | 809 |
| mast base frames into the skid runners, braces, pins (ours) | 150 |
| two hydraulic cylinders, power pack, hoses, controls (ours; site power) | 140 |
| **total** | **1959** |
| heaviest platform 6,900 + canopy against 10,700 | 8859 (margin 1841) |

**Wind on platform b's half canopy, the lighter platform** (der from EN 1991-1-4 coefficients; platform b 3615 kg of arms, tools and items + 1000 kg skid, ours; a: 4209 kg)

| Design | Gust m/s | q kN/m² | Uplift kN | Side force kN | Overturning kN m | Restoring kN m | Ratio | x 1.5 | Mast moment kN m | Mast stress MPa | Arm stress MPa |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 12.0 | 0.090 | 4.8 | 1.6 | 5.1 | 55.2 | 0.09 | 0.14 | 3.0 | 8 | 15 |
| C1 | 15.0 | 0.141 | 7.5 | 2.5 | 7.9 | 55.2 | 0.14 | 0.22 | 4.6 | 12 | 23 |
| C1 | 20.0 | 0.250 | 13.3 | 4.4 | 14.1 | 55.2 | 0.26 | 0.38 | 8.2 | 22 | 41 |
| C1 | 25.0 | 0.391 | 20.7 | 6.9 | 22.0 | 55.2 | 0.40 | 0.60 | 12.9 | 34 | 65 |
| C1 | **stands to 30.0** (overturning x 1.5, steel x 1.5; aluminium arms 6061-T6 at 140 MPa allowable) | | | | | | | | | | |
| C2 | 12.0 | 0.090 | 7.1 | 3.4 | 20.1 | 55.2 | 0.36 | 0.55 | 11.8 | 31 | 15 |
| C2 | 15.0 | 0.141 | 11.1 | 5.4 | 31.5 | 55.2 | 0.57 | 0.86 | 18.4 | 49 | 23 |
| C2 | 20.0 | 0.250 | 19.7 | 9.5 | 55.9 | 55.2 | 1.01 | 1.52 | 32.7 | 86 | 41 |
| C2 | 25.0 | 0.391 | 30.8 | 14.9 | 87.4 | 55.2 | 1.58 | 2.38 | 51.0 | 135 | 65 |
| C2 | **stands to 16.2** (overturning x 1.5, steel x 1.5; aluminium arms 6061-T6 at 140 MPa allowable) | | | | | | | | | | |

**Verdict** (der)

- C1: light pass (hem margin 0.221 m), clearance pass (least 0.154 m), stowed pass (0.046 m under 2.896), wind pass (strike at 30.0 m/s gust vs 12.0), mass pass
- C2: light pass (hem margin 0.093 m), clearance pass (least 0.075 m), stowed pass (0.046 m under 2.896), wind pass (strike at 16.2 m/s gust vs 12.0), mass pass

