# How rough the aisles are, and whether 2.0 m/s holds on them (task 365)

Run 352's field-speed model re-run on **published roughness of ground like the rover's aisles** in place of
352's assumed 50 mm step, at task 362's rover (2,418.3 kg, unsprung 67.8 kg a corner, laden 2,828.6 kg with
the bay of 9), on a tyre stiffness range taken from makers' data. Paper and script; nothing in `interfaces/`,
the placement scene or the site model changes. Every figure is **pub** (published, sources below), **der**
(derived here or by the run named) or **ours** (assumed here).

```
git fetch origin org/352-find-whether-the-laden          # the script takes 352's model from git at bae361f
python3 -I docs/rover-field-speed/rough365.py           # prints every table below (~50 min on 8 cores)
python3 -I docs/rover-field-speed/rough365.py --check   # and exits 0 only if this README holds them all
```

`ROUGH365_CACHE=/tmp/r.pkl` keeps the runs in a pickle and re-runs only what it lacks. Needs apt's
python3-numpy and python3-scipy. Output of the last run: `rough365_output.txt`.

## Answer

- **2.0 m/s does not stand on the design profile** (ISO 8608 class D at its upper limit with one 100 mm
  pothole, 0.6 m long, under one track). At the design point (2.0 Hz, ζ 0.3) a wheel lifts in the pothole
  from 1.0 m/s on every tyre from 300 to 1,000 kN/m. On the stiffer tyres the grip load (5.21-5.69 of
  5.0 kN) and the tube (176.3-177.3 of 174 MPa, bay of 8) also bind. The least point (2.5 Hz, ζ 0.4) is worse:
  210-232 MPa at 600-1,000 kN/m. The speed that holds is **0.5 m/s** (`speed`). No passive spring and
  damper in the 1.0-2.5 Hz x ζ 0.15-0.4 grid restores 2.0 m/s (`grid`). The softest, 1.0 Hz with ζ 0.15-0.2,
  still lifts a wheel by 0.4-0.7 kN and uses 97-102 mm of the 100 mm half-stroke.
- **On random class-D ground alone (no pothole), 2.0 m/s holds at the design point on every tyre from 150 to
  1,000 kN/m** for tube, grip, lockbolts, lift-off and tip: tube 114-154 MPa. Travel is 35-42 mm, beyond the
  envelope's 32 mm field but inside the stroke (`grounds`). At the least point it fails on tyres of 600 kN/m
  and stiffer (tube 191-192 MPa, a wheel lifts).
- **What decides it is the depth of discrete potholes.** With the rigid wheel (352's convention), 2.0 m/s at the
  design point holds over a pothole up to 40 mm deep on 300 kN/m tyres and up to 30 mm on 600-1,000
  (`depth`). That is TM 5-626's low severity, so the aisles would have to be kept to it. With the tyre's
  enveloping (a first-order model, below), the limits are 100 / 75 / 50 mm at 300 / 600 / 1,000 kN/m.
- **The travel fields (32 / 25 mm) cannot hold any one-track pothole deeper than about twice the field, at any
  speed.** A pothole under one wheel extends that corner's strut by about half the pothole's depth even at a
  crawl, because the body warps on four springs. The fields record 352's 50 mm step. They are not limits of
  the strut, whose stroke is 200 mm (ours, 352). Read against the fields, no speed from 0.5 m/s holds.
- **The tyre is stiffer than 352 assumed.** Makers' loaded radii give 590-980 kN/m for a 6.50-10 at its
  rated load (R2), against the 300 kN/m 352 designed on. On 352's own 50 mm step, a 600-1,000 kN/m tyre at the
  design point gives 170-172 MPa and 36-37 mm of travel. At the least point it gives 199-206 MPa: that point
  no longer holds 2.0 m/s on 352's own step.

## R1: published roughness of comparable ground

| source | ground | measured | basis |
|---|---|---|---|
| Reina, Leanza, Milella, Messina 2020, *Measurement* 151:107136, doi:10.1016/j.measurement.2019.107136 (arXiv 1910.06066) | well-beaten dirt road; gravel-like surface; compact agricultural (olive grove) and ploughed terrain, Italy, measured from a rover | dirt road **class D** (w ≈ 2.2); gravel-like surface **class E** (w ≈ 2.4); compact terrain 393 (sd 279), ploughed 1,734 (sd 1,200), in units of 1e-6 m³/rad at 1 rad/m on the paper's scale (class A = 1, E = 256, F = 1,024), i.e. compact ≈ E (w 2.40), ploughed ≈ F (w 2.59) | pub |
| Kang, Lee, Goo 2007, *Sensors* 7(9):2004-2027, doi:10.3390/s7092004 | 23 unpaved (military) roads in Korea, measured 2003; 5 classified | **D to H**; smoothest (J-1st, 1.3 km): E-F at 0.04-1 cycle/m, D-E at 1-3.46 cycle/m | pub |
| Žuraulis et al. 2021, *Appl. Sci.* 11(16):7582, doi:10.3390/app11167582 | a gravel road in Lithuania in three maintenance states | IRI 5.51-7.28 m/km; elevations within ±20 mm; corrugation peak at 2 cycle/m | pub |
| Mikleš, Helexa, Mikleš 2017, *J. For. Sci.* 63(8):363-369, doi:10.17221/43/2017-JFS | 21 forest-road sections, Slovakia (wavelengths ≥ 0.5 m) | twice the height's standard deviation ≤ ~100 mm (classes 1a/1b), ≤ ~200 (class 2), ≤ ~300 (class 3); haul roads 8 of 10 in class 1 | pub |
| US Army TM 5-626, *Unsurfaced Road Maintenance Management*, 1995, App. B (https://www.wbdg.org/FFC/ARMYCOE/COETM/tm_5_626.pdf) | unsurfaced roads: severity of distresses | **potholes** by depth and diameter: 15-50 mm deep L (< 0.6 m) or M; 50-100 mm L (< 0.3 m), M (0.3-0.6 m), H (> 0.6 m); > 100 mm M (< 0.3 m), else H. **Ruts, corrugations**: L < 25 mm, M 25-75 mm, H > 75 mm | pub |
| Paraforos, Griepentrog, Vougioukas 2016, *J. Terramechanics* 63:1-12, doi:10.1016/j.jterra.2015.10.001 | a country road and a mowed field | classified by ISO 8608 (classes not in the open abstract); Gaussian ISO models "could not model the profile irregularities", which carried most of the fatigue damage | pub |
| ISO 8608:2016 | class limits, Gd(n0) at 0.1 cycle/m, w = 2 | D 512-2,048; E 2,048-8,192 (1e-6 m³) | pub |
| utility-scale solar sites | aisles between tracker rows | **nothing published found** (searched: solar farm access road / aisle between tracker rows roughness, vehicle vibration) | - |

**Design profile (der, chosen before the runs):** ISO 8608 **class D at its upper limit**
(Gd(n0) = 2,048e-6 m³, w = 2): a well-beaten dirt track (Reina) or the rougher half of a maintained gravel road.
Graded aisles the rovers use every day are closer to D than to the E-H of unmaintained or military unpaved roads.
On it comes **one pothole 100 mm deep and 0.6 m long under one track**: TM 5-626's medium severity, the most an
unsurfaced road carries before its pothole counts as high severity. The pothole is there because a
Gaussian profile leaves out the discrete events that bind (Paraforos). Sensitivities: class E (unmaintained
gravel), potholes of 20-100 mm, a 100 mm dip across both tracks, and 352's 50 and 100 mm steps.

Modelling choices (ours unless marked): both tracks random, with the isotropic surface's coherence between them
((2πnB)·K1(2πnB) for w = 2, Robson 1979; ISO 8608 gives none). 6 independent 100 m aisles a case, with the worst
of the 6 reported. Wavelengths 0.1-100 m. The wheel is rigid, as in 352: the wheel-centre path is the
envelope of a 0.295 m circle on the road.

## R2: the tyre's vertical stiffness at about 7 kN

| source | tyre | published | stiffness | basis |
|---|---|---|---|---|
| Camso (Solideal) material-handling data sheet, `camso.co/content/files/2003_MH_DataSheet_IND_A4_EN_V3.pdf` (352's CAMSO) | 6.50-10 10PR, 7.75 bar | OD 592 mm, section 183, load index 122 (1,500 kg at 25 km/h), **static loaded radius 271 mm** | 25 mm at 14.7 kN: **589 kN/m** | der from pub |
| BKT Super Trax HD 6.50-10 data sheet (`bkt-tires.com`, ...super-trax-hd~cd~6.50-10~4435~is.pdf) | 6.50-10 12PR | OD 600 mm, **static loaded radius 282 mm** "at rated load and inflation pressure" | 18 mm at 1,800 kg (load index 128, as Trelleborg's 12PR; the sheet's load is not in the extract): **981 kN/m** | der from pub, load ours |
| Trelleborg MH technical manual 2021 | 6.50-10 12PR | OD 590, section 182, 10.0 bar, LI 128 A5, 2,340 / 1,800 kg (load / steer wheel, 25 km/h); no loaded radius | - | pub |
| run 128 (library `rover.md`) | small tyres | 150 / 300 / 500 kN/m (soil / central / hard) | 352 designed on 300 | pub (128) |

**R2's range: 600-1,000 kN/m** at the rated load. Taking it to hold at the laden 6.9 kN is ours: a
pneumatic tyre's load-deflection is near linear. 352's 300 kN/m sits at half the softest maker figure;
150 kN/m stays as soft soil under the tyre (128). The sheets' values were read from the publishers' PDFs
as search extracts; Camso's and BKT's servers refused a direct download (403, 404). **Foam-filled 6.50-10: no
published stiffness found.** The damping ratio of the 600 and 1,000 kN/m tyres is 0.05 (ours, 128's hard
ground).

**Enveloping.** A pneumatic tyre envelopes an obstacle shorter than its contact patch (Pacejka, *Tire and
Vehicle Dynamics*, ch. 10; Schmeitz 2004, TU Delft). Here the contact patch is 127-229 mm long at 1,000-300 kN/m
(`tyres`). A step is longer than that, and so is a 0.6 m pothole, so **enveloping does not lower the height
the wheel sees. It only rounds the edges**, spreading the rise over the patch. It is modelled as the
rigid-wheel path averaged over the static contact length (der, first order). It lowers the tube by 11-37 MPa
and lifts the least wheel load by 6-8 kN on the design profile (`speed`), enough to change the verdict on
soft tyres. Its true size needs one measured laden wheel crossing a pothole.

## R3: 352's model on R1's profile

How: 352's `speed352.py` is taken from git at `bae361f` and run unchanged, with 362's masses and R2's tyres
added. For a road other than a step, its own matrices (`build`) are driven by the same Newmark scheme
(`newmark` here is 352's `simulate` given a wheel path). The vertical system takes the mean of the two tracks,
the roll system their difference over the track. Tube stress (bending and torsion), grip load, lockbolt, the
four wheel loads, the sides and the strut travel are combined at each instant. Check: on 352's 50 mm step at
300 kN/m it reproduces 362's 152.9 / 172.0 MPa and 31.3 / 24.5 mm (`grounds`). The general solver gives the
150.7 MPa against 352's `point` 150.8 (heave and pitch part) on a two-track 50 mm step at 2.0 m/s. Limits are 352's: tube 174 MPa, grip 5.0 kN
down and 4.4 kN up, lockbolt 810 N, wheel load ≥ 0 (lift-off), tyre peak, tip. Travel is also checked against
the envelope's fields (32 / 25 mm) and the stroke (±100 mm, ours).
**Once a wheel lifts the linear model no longer holds**, so the stress, grip and tip figures beyond lift-off
are indications only.

## R4 (SHOULD): the SCiB 20 Ah cell against task 362's 2.8 V and 3 C

- Toshiba (https://www.global.toshiba/ww/products-solutions/battery/scib/product/cell/high-energy.html): 20Ah
  cell, nominal 2.3 V, about 515 g, "can be charged to over 80% of its capacity in six minutes" (about 8 C
  mean). The page gives no upper voltage. pub
- Batemo's cell page for the 20Ah-HP (https://www.batemo.com/?p=135080), which cites Toshiba's data sheet:
  voltage window **1.5-2.7 V**, charge to 200 A (10 C). pub, for the HP variant, not the 20Ah's own sheet
- **3 C is inside what Toshiba publishes. 2.8 V a cell is above the 2.7 V upper limit** found, so the "1.2 V
  margin" (21 x 2.8 = 58.8 V against 60 V) rests on a voltage the cell may not be charged to. At 2.7 V the
  string is full at 56.7 V, 3.3 V under the contacts' 60 V listing, and stores about 4 % less than 362 counted
  (2.7 against 2.8 V at the top of the curve; ours). One sheet for the 20Ah (not HP) cell would settle it.

## Tables (printed by `rough365.py`)

`r3`: the design profile, each bay, to 2.0 m/s (class D upper at 2.0 m/s, worst of 6 x 100 m, and the
100 mm pothole at every speed up to 2.0). `grounds`: each ground alone, worst bay, "tube MPa / travel mm" and
what binds. `speed`: the speed that holds on the design profile, and the tyre's enveloping. `depth`: the
deepest one-track pothole that holds 2.0 m/s, travel field aside. `grid`: springs and dampers on the design
profile over tyres 300-1,000. `tight`: the three tightest margins a point.

<!-- table:profiles -->
| profile (R1) | Gd(n0) 1e-6 m^3 | w | class | rms height mm (0.01-10 cycle/m) |
|---|---|---|---|---|
| class D random, both tracks (isotropic coherence), 6 x 100 m | 2,048 | 2 | D | 45.3 |
| class E random, both tracks (isotropic coherence), 6 x 100 m | 4,096 | 2 | E | 64.1 |
| pothole 50 mm deep, 0.6 m long, one track | - | - | TM 5-626: medium | wheel drops 50 mm |
| pothole 75 mm deep, 0.6 m long, one track | - | - | TM 5-626: medium | wheel drops 75 mm |
| pothole 100 mm deep, 0.6 m long, one track | - | - | TM 5-626: medium | wheel drops 100 mm |
| pothole 100 mm deep, 0.6 m long, both tracks (a transverse dip) | - | - | TM 5-626: medium | wheel drops 100 mm |
<!-- /table:profiles -->

<!-- table:tyres -->
| tyre a wheel kN/m | basis | static deflection mm at the laden wheel load | contact length mm |
|---|---|---|---|
| 150 | pub (128) | 46.2 | 317 |
| 300 | pub (128) | 23.1 | 229 |
| 600 | der (R2: makers' loaded radius) | 11.6 | 164 |
| 1000 | der (R2: makers' loaded radius) | 6.9 | 127 |
<!-- /table:tyres -->

<!-- table:r3 -->
| bay | suspension point | tyre kN/m | tube MPa (174) | travel mm / field | grip kN (5.0) | wheel min kN (lift-off < 0) | lockbolt N (810) | 2.0 m/s |
|---|---|---|---|---|---|---|---|---|
| 9 | design (2 Hz, 0.3) | 150 | 134.4 | 47.4 / 32 | 3.90 | -2.80 | 317 | **no**: lift-off, travel field |
| 8 | design (2 Hz, 0.3) | 150 | 135.5 | 47.2 / 32 | 4.05 | -2.82 | 333 | **no**: lift-off, travel field |
| 9 | design (2 Hz, 0.3) | 300 | 146.2 | 59.5 / 32 | 4.62 | -5.10 | 378 | **no**: lift-off, travel field |
| 8 | design (2 Hz, 0.3) | 300 | 159.0 | 59.1 / 32 | 4.79 | -5.35 | 413 | **no**: lift-off, travel field |
| 9 | design (2 Hz, 0.3) | 600 | 157.9 | 70.8 / 32 | 5.21 | -7.15 | 459 | **no**: grip, lift-off, tip, travel field |
| 8 | design (2 Hz, 0.3) | 600 | 176.3 | 69.8 / 32 | 5.41 | -7.32 | 563 | **no**: grip, tube, lift-off, tip, travel field |
| 9 | design (2 Hz, 0.3) | 1000 | 159.4 | 74.7 / 32 | 5.50 | -8.38 | 515 | **no**: grip, lift-off, tip, travel field |
| 8 | design (2 Hz, 0.3) | 1000 | 177.3 | 73.4 / 32 | 5.69 | -8.46 | 622 | **no**: grip, tube, lift-off, tip, travel field |
| 9 | least (2.5 Hz, 0.4) | 150 | 143.2 | 35.3 / 25 | 4.40 | -4.35 | 357 | **no**: lift-off, travel field |
| 8 | least (2.5 Hz, 0.4) | 150 | 152.1 | 34.4 / 25 | 4.54 | -4.64 | 392 | **no**: lift-off, travel field |
| 9 | least (2.5 Hz, 0.4) | 300 | 180.2 | 46.4 / 25 | 5.50 | -7.70 | 487 | **no**: grip, tube, lift-off, tip, travel field |
| 8 | least (2.5 Hz, 0.4) | 300 | 197.0 | 45.5 / 25 | 5.68 | -7.78 | 527 | **no**: grip, tube, lift-off, tip, travel field |
| 9 | least (2.5 Hz, 0.4) | 600 | 210.4 | 56.5 / 25 | 6.43 | -10.65 | 584 | **no**: grip, tube, lift-off, tip, travel field |
| 8 | least (2.5 Hz, 0.4) | 600 | 232.1 | 56.1 / 25 | 6.63 | -10.65 | 694 | **no**: grip, tube, lift-off, tip, travel field |
| 9 | least (2.5 Hz, 0.4) | 1000 | 211.1 | 61.4 / 25 | 6.88 | -12.61 | 662 | **no**: grip, tube, lift-off, tip, travel field |
| 8 | least (2.5 Hz, 0.4) | 1000 | 232.0 | 60.9 / 25 | 7.02 | -12.54 | 820 | **no**: grip, tube, bolts, lift-off, tip, travel field |
<!-- /table:r3 -->

<!-- table:grounds -->
| point | tyre kN/m | 352's 50 mm step | class D upper | class E mean | pothole 50 mm | pothole 75 mm | pothole 100 mm | pothole 100 mm both tracks | 100 mm step |
|---|---|---|---|---|---|---|---|---|---|
| design | 150 | 132 / 25 ok | 114 / 35 **travel field** | 139 / 50 **travel field** | 119 / 26 ok | 132 / 36 **lift-off, travel field** | 135 / 47 **lift-off, travel field** | 220 / 63 **grip, tube, lift-off, travel field** | 193 / 47 **tube, travel field** |
| design | 300 | 153 / 31 ok | 139 / 38 **travel field** | 169 / 54 **travel field** | 133 / 32 **lift-off, travel field** | 146 / 46 **lift-off, travel field** | 159 / 59 **lift-off, travel field** | 268 / 78 **grip, tube, lift-off, travel field** | 229 / 58 **grip, tube, travel field** |
| design | 600 | 170 / 36 **travel field** | 154 / 41 **travel field** | 194 / 57 **tube, lift-off, travel field** | 143 / 38 **lift-off, travel field** | 155 / 54 **lift-off, travel field** | 176 / 71 **grip, tube, lift-off, tip, travel field** | 302 / 86 **grip, tube, lift-off, travel field** | 257 / 65 **grip, tube, travel field** |
| design | 1000 | 172 / 37 **travel field** | 153 / 42 **travel field** | 194 / 58 **tube, lift-off, travel field** | 142 / 40 **lift-off, travel field** | 154 / 58 **lift-off, travel field** | 177 / 75 **grip, tube, lift-off, tip, travel field** | 304 / 87 **grip, tube, lift-off, tip, travel field** | 260 / 67 **grip, tube, lift-off, travel field** |
| least | 150 | 143 / 18 ok | 124 / 24 ok | 153 / 34 **travel field** | 125 / 19 ok | 138 / 27 **lift-off, travel field** | 152 / 35 **lift-off, travel field** | 254 / 47 **grip, tube, lift-off, travel field** | 213 / 35 **grip, tube, travel field** |
| least | 300 | 172 / 25 ok | 163 / 29 **travel field** | 207 / 41 **tube, lift-off, travel field** | 138 / 26 **lift-off, travel field** | 153 / 37 **lift-off, travel field** | 197 / 46 **grip, tube, lift-off, tip, travel field** | 343 / 64 **grip, tube, lift-off, travel field** | 263 / 46 **grip, tube, lift-off, travel field** |
| least | 600 | 199 / 30 **tube, travel field** | 192 / 34 **tube, lift-off, travel field** | 248 / 47 **grip, tube, lift-off, tip, travel field** | 155 / 30 **lift-off, travel field** | 190 / 44 **tube, lift-off, tip, travel field** | 232 / 57 **grip, tube, lift-off, tip, travel field** | 414 / 74 **grip, tube, bolts, lift-off, tip, travel field** | 308 / 55 **grip, tube, lift-off, travel field** |
| least | 1000 | 206 / 32 **grip, tube, travel field** | 191 / 35 **tube, lift-off, travel field** | 248 / 49 **grip, tube, lift-off, tip, travel field** | 160 / 33 **lift-off, travel field** | 197 / 48 **tube, lift-off, tip, travel field** | 232 / 61 **grip, tube, bolts, lift-off, tip, travel field** | 413 / 76 **grip, tube, bolts, lift-off, tyre peak, tip, travel field** | 318 / 58 **grip, tube, bolts, lift-off, travel field** |
<!-- /table:grounds -->

<!-- table:speed -->
| point | tyre kN/m | speed that holds, m/s (0.5-2.0), travel within its field | travel only within the stroke | binds next (travel field aside) | the same with the tyre's enveloping | tube MPa at 2.0: rigid wheel -> enveloping | wheel min kN | travel mm |
|---|---|---|---|---|---|---|---|---|
| design | 150 | < 0.5 | 1 | at 1.5: pothole lift-off | 2 | 135.5 -> 104.6 | -2.82 -> 2.98 | 47.4 -> 35.2 |
| design | 300 | < 0.5 | 0.5 | at 1: pothole lift-off | 2 | 159.0 -> 135.5 | -5.35 -> 1.26 | 59.5 -> 45.9 |
| design | 600 | < 0.5 | 0.5 | at 1: pothole lift-off | 1.5 | 176.3 -> 158.7 | -7.32 -> -0.95 | 70.8 -> 56.8 |
| design | 1000 | < 0.5 | 0.5 | at 1: pothole lift-off | 1 | 177.3 -> 166.3 | -8.46 -> -2.66 | 74.7 -> 62.4 |
| least | 150 | 0.5 | 0.5 | at 1: pothole lift-off | 2 | 152.1 -> 115.1 | -4.64 -> 2.04 | 35.3 -> 25.1 |
| least | 300 | < 0.5 | 0.5 | at 1: pothole lift-off | 1.5 | 197.0 -> 160.1 | -7.78 -> -0.17 | 46.4 -> 37.6 |
| least | 600 | < 0.5 | 0.5 | at 1: pothole lift-off | 1 | 232.1 -> 199.4 | -10.65 -> -3.05 | 56.5 -> 46.7 |
| least | 1000 | < 0.5 | 0.5 | at 1: pothole lift-off | 1 | 232.0 -> 213.4 | -12.61 -> -5.45 | 61.4 -> 51.1 |
<!-- /table:speed -->

<!-- table:depth -->
| point | tyre kN/m | deepest pothole that holds to 2.0 m/s, rigid wheel (of 20-100 mm) | with the tyre's enveloping |
|---|---|---|---|
| design | 150 | 50 mm (travel 26 mm) | 100 mm (travel 35 mm) |
| design | 300 | 40 mm (travel 27 mm) | 100 mm (travel 46 mm) |
| design | 600 | 30 mm (travel 24 mm) | 75 mm (travel 44 mm) |
| design | 1000 | 30 mm (travel 25 mm) | 50 mm (travel 33 mm) |
| least | 150 | 50 mm (travel 19 mm) | 100 mm (travel 25 mm) |
| least | 300 | 30 mm (travel 16 mm) | 75 mm (travel 30 mm) |
| least | 600 | 20 mm (travel 13 mm) | 50 mm (travel 25 mm) |
| least | 1000 | 20 mm (travel 15 mm) | 40 mm (travel 22 mm) |
<!-- /table:depth -->

<!-- table:grid -->
| f Hz \ zeta (tyres 300-1,000) | 0.15 | 0.2 | 0.3 | 0.4 |
|---|---|---|---|---|
| 1 | 99 MPa, 102 mm, -0.4 kN **lift-off, stroke** | 104 MPa, 97 mm, -0.7 kN **lift-off** | 115 MPa, 93 mm, -1.9 kN **lift-off** | 123 MPa, 90 mm, -3.0 kN **lift-off** |
| 1.25 | 117 MPa, 99 mm, -1.9 kN **lift-off** | 122 MPa, 95 mm, -2.5 kN **lift-off** | 130 MPa, 89 mm, -3.7 kN **lift-off** | 137 MPa, 84 mm, -4.8 kN **lift-off** |
| 1.5 | 134 MPa, 91 mm, -3.0 kN **lift-off** | 136 MPa, 88 mm, -3.8 kN **lift-off** | 142 MPa, 84 mm, -5.2 kN **lift-off** | 153 MPa, 79 mm, -6.4 kN **grip, lift-off** |
| 2 | 163 MPa, 86 mm, -6.7 kN **lift-off, tip** | 164 MPa, 81 mm, -7.3 kN **grip, lift-off, tip** | 177 MPa, 75 mm, -8.5 kN **grip, lift-off, tip, tube** | 194 MPa, 70 mm, -9.6 kN **grip, lift-off, tip, tube** |
| 2.5 | 213 MPa, 72 mm, -9.2 kN **grip, lift-off, tip, tube** | 214 MPa, 69 mm, -10.0 kN **grip, lift-off, tip, tube** | 221 MPa, 65 mm, -11.4 kN **grip, lift-off, tip, tube** | 232 MPa, 61 mm, -12.6 kN **bolts, grip, lift-off, tip, tube** |
<!-- /table:grid -->

<!-- table:least -->
- no spring and damper in the grid restores 2.0 m/s on the design profile over tyres 300-1,000 kN/m
<!-- /table:least -->

<!-- table:tight -->
| three tightest margins a point, design profile at 2.0 m/s, worst bay, tyres 300-1,000 | margin of its limit | point | tyre kN/m |
|---|---|---|---|
| travel 74.7 of 32 mm (field) | -134 % | design | 1000 |
| wheel min -8.46 kN (static 6.94) | -122 % | design | 1000 |
| travel 70.8 of 32 mm (field) | -121 % | design | 600 |
| wheel min -12.61 kN (static 6.94) | -182 % | least | 1000 |
| wheel min -10.65 kN (static 6.94) | -153 % | least | 600 |
| travel 61.4 of 25 mm (field) | -146 % | least | 1000 |
<!-- /table:tight -->

