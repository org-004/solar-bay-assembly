# How light a steel skid can be that still survives transport and setting (task 394)

The rover cell's P0 measure is **total mass in transit**. On the chosen line (N, scored on line M's
rows: 7,908.0 kg) the two steel skids and their pedestals were 4,475.9 kg (run 381). Run 325 sized the
skids' runners, headers and fittings to handling cases of its own and nobody had questioned them. This
study sources every case that sizes the skid (R1), says what sets each item (R2), re-sizes the skid
in concepts C0-C3 with the arms' stiffness allowables, the pad (100 MN/m³) and the 25 % share kept
as 344/381/386 left them (R3), settles what the walkway must cover (R4), and recommends one (R5).
**Basis**: *published* (a maker's or a code's figure, linked), *derived* (computed here from
published inputs by the stated formula), *ours* (an estimate with its reasoning).

## Headline

- **Recommended: C3, skids + pedestals 4,475.9 -> 3,503.4 kg (−972.6 kg) on the chosen line**:
  mass in transit 7,908.0 -> ~6,935 kg (a 5,500.2 -> 5,061.0, b 2,407.9 -> 1,874.2). Over three
  times the 300 kg bar; the lever is open. Without lowering the deck (C2) the saving is 654.5 kg.
- **The sourced cases do not size the skid's steel.** Road transport (49 CFR 393.102 / EN 12195-1:
  0.8 g forward, 0.5 rear, 0.5 lateral) loads a stowed arm's mount to at most 0.6 of the strength
  case the arm's emergency stop already sets; the 20,000 lb winch line loads a W6x9 end header to 0.21;
  the kicker rollers carry 0.31 of their rating. 325's ×1.5 handling factor (ours, no published
  figure found for a skid winched off a tilt deck) does not move the answer: ×1.0, ×1.5 and ×2.0 give
  the same skids. What set 325's runners was **the deck height** (W14 to keep 0.37 m), and most of its
  fittings were **nothing derived**.
- **What the saving is made of**: runners −378.6 (W14x22 -> W12x14 on a, W6x9 on b; the deck drops
  46 / 198 mm and the pedestals grow by as much, +70 kg), end headers −246.7 (W12x26 -> W6x9: a
  bridle strut, pushes only at the runner ends), grating −160.6 (I-bar aluminium at ≤ 1.0 m spans),
  jacks −123.1 (a removable set of six 10 t bottle jacks shared by both skids), edge angles −88.7,
  tie-down rings −24.0 (4: 49 CFR 393.110 needs 3), welds −32.4, members under the KR 210 −21.8;
  risers for deck-standing items +33.3.
- **Margins** (unchanged allowables): rivet arms 0.345 of 0.350 mm, KR 210 0.341 of 0.350, rail
  arms 0.321 of 0.350 (381: 0.347, 0.342, 0.318). Cross-talk at 100 MN/m³ leaves the rivet arms
  0.69 mm of ±1.40.
- **R6** (line M's successor with UR20 rail arms, 2 × 64 kg): 4,303.0 -> 3,319.5 kg, −983.4.

## Run it

    python3 -I docs/rover-cell-light-skid/light_skid.py          # every table below (~45 s)
    python3 -I docs/rover-cell-light-skid/light_skid.py --check docs/rover-cell-light-skid/README.md

`light_skid.py` imports `docs/rover-cell-skids/skid.py` from the same tree unchanged (381's
allowables, 386's pad, 321's pedestals, 325's beam model) and reproduces its 4,475.9 kg as C0 (the
check fails if it does not). It runs on `rover_cell_line_m`: line N has no wrench data, M's rows
carry the chosen line's mass. `--check` fails when a table below differs from what it prints.

## R1: the load cases that size the skid

Each case with its source, what it sizes in the recommended skid (C3) and what it does to 325's
cases. "x" factors on a load are marked as their source has them.

<!-- cases -->
| Case | Factor or figure | Basis | What it sizes here (working ratio) | 325's cases and x1.5 |
|---|---|---|---|---|
| road: forward / rearward / lateral on the cargo | 0.8 / 0.5 / 0.5 g (breaking strength), 0.435 / 0.5 / 0.25 g (WLL); EN 12195-1 0.8 / 0.5 / 0.5 (0.6 tipping) | published: [49 CFR 393.102](https://www.law.cornell.edu/cfr/text/49/393.102) (a)(1)-(2); [EN 12195-1 via Vlkovsky 2020](https://yadda.icm.edu.pl/baztech/element/bwmeta1.element.baztech-e5c0ba0f-9ac1-4063-8bdb-f9cba3db67c7/c/vlkovsky_cargo_2020t15z5_09.pdf) | stowed arms on their mounts (C3's heights): worst rivet_arm_0b, 0.61 kN m at the deck = 0.58 of the mount's strength case 1.5 M(k max), itself <= 0.12 of Fy (CG stowed ours) | new to 325; confirms the mounts are set by the arms' e-stop case, not transit |
| road: vertical | 1.0 g down (EN 12195-1); securement down-force >= 20 %% of the weight (393.102(b)) | published (as above) | skid rides on the trailer's deck (kicker rollers lowered), runners bearing their length: below the handling cases | confirms; 325 had none |
| tie-downs | aggregate WLL >= 0.5 W; 3 tiedowns for a 19.9 ft article not blocked forward; 3/8 in G70 chain WLL 6,600 lb | published: [393.106(d)](https://www.law.cornell.edu/cfr/text/49/393.106), [393.110(b)](https://www.law.cornell.edu/cfr/text/49/393.110), [393.108](https://www.law.cornell.edu/cfr/text/49/393.108) | 4 rings, chains cargo-to-vehicle count half: 58.7 kN aggregate WLL against 27.0 kN = 0.46 | loosens 325's 8 rings to 4 |
| winch line | Landoll 440 winch 20000 lb (89 kN); padeyes x2 | published: [Landoll 440/455 sheet](https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-Trailers-1025.pdf); x2 ours (325) | pull to drag loaded skid a up 6.5 deg on gravel (mu 0.6, ours) 38.3 kN, on the rollers (mu 0.05, ours) 8.8 kN: the winch's rating governs | confirms 325's padeyes |
| bridle strut (end header) | 2-leg bridle, legs 30 deg off the line, x2 line: 51.4 kN compression | derived: T/2 tan(a); angle ours | W6x9 header over 1.62 m, weak axis: allowable 248 kN (AISC 360-16 E3) = 0.21 | loosens 325's 'winch line and pushes': pushes go to runner ends only (procedure) |
| kicker rollers | 8 rollers 10,000 lb each, 53-83 in on a 102 in trailer, 2.5 in rise | published: [Landoll 400 kicker roller](https://landoll.com/wp-content/uploads/2023/10/Printable-400-KickerRoller-Landoll-Trailers-0223.pdf) | worst roller (one a runner a row, rows 3 m apart, ours; C3): 13.8 kN of 44.5 = 0.31; the web over it in the runner table | confirms 325's roller case; rows 3 m apart stay ours |
| handling: ends / rollers 3 m apart / one end + third point | x1.5 on the static load; 0.6 Fy; L/300 | ours (325); 0.6 Fy is AISC ASD's 1/1.67 of Mp less shape factor; L/300 weak provenance (325) | runners: see the runner table; lateral-torsional buckling now checked (AISC 360-16 F2, Lb = the widest member gap) | kept (no published factor for a skid winched off a tilt deck); x1.0 / x2.0 give the same skids: L/300 and the members' depth set the runners, not the factor |
| setting on jacks | 6 jacks, 3 a runner (ends and mid): the mid jack takes 0.625 of a runner | derived: continuous beam on 3 supports; Enerpac GBJ010S 10 t ([RS](https://uk.rs-online.com/web/p/bottle-jacks/1808510)) published | worst jack 14.8 kN of 98.1 = 0.15; the runner on two end jacks is the 'ends' case | confirms 325's 'ends' case bounds it |
| pushing to the window | push screws at runner ends against driven posts: mu W / 2 a lug | ours (mu 0.6 on gravel) | 16.2 kN a lug on loaded skid a | new; carried by the runner in its axis |
| operation on shims | arms' F(v), F(h), M(k) normal / e-stop; 7 shim packs 0.30 m a runner; pad 100 MN/m3 | published: [KUKA](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) 4.7.4; 386's pad; 1.5 M(k max) within Fy ours (321) | the stiffness allowables bind (arms table); runner bending between packs <= 1 m negligible | confirms 344/381's mount sizing |
| lifting | none: no crane (the owner) | the owner (library) | no lifting points; padeyes are winch points only | confirms |
| walkway | 100 psf, deflection <= 1/4 in; covers >= 2 x intended load | published: [NAAMM via McNichols](https://www.mcnichols.com/blog/bar-grating-load-tables-explained); [OSHA 1910.29(e)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.29) | grating table (R4) | confirms 325's 1.2 m spans |

**Readings.** 49 CFR 393.102 and EN 12195-1 set the forces a securement system must hold, not a
structure's; they are applied here to the stowed arms on their mounts as the inertia the trailer
gives them (ours), with a stowed arm's centre of mass 0.25-0.60 m over its base (ours). The skid rides
on the trailer's deck with the kicker rollers lowered, its runners bearing along their length, so
road vertical loads are below the winch-off cases, in which a runner spans its whole length. No crane
is used (the owner), so there is no lifting case. Pushes go only to the runner ends (the push-screw
lugs, a skid-steer's bump on a runner's nose): written into the setting method, it is what lets the
header be a strut.

## R2: what sets each item today (C0, line M's rows)

Items over 20 kg on either skid, with the case that governs them and how hard they work under it.

<!-- items -->
| Item (today) | Skid a kg | Skid b kg | What sets its mass | Governing case | Working ratio | Basis of the kg |
|---|---|---|---|---|---|---|
| runners | 396.7 | 396.7 | the deck height (325: W14 keeps the grating at 0.37 m); W14x22 is AISC's lightest W14 | handling 'ends' x1.5 | stress a 0.29 / b 0.10 of 0.6 Fy; deflection a 0.23 / b 0.08 of L/300 | derived: AISC v16 kg/m x 2 x 6.058 m |
| end headers | 188.7 | 188.7 | nothing derived (325: 'the winch line and pushes') | bridle strut x2 line (derived here) | W12x26: 0.06 of its weak-axis allowable | derived: AISC v16 x 2 x 2.438 m |
| cross members under arms | 370.1 | 261.2 | the stiffness allowables (344/381) | an arm's changing tilt at its tool | 0.91-0.99 of the share at the tool (pedestals' rows) | derived: skid.py's search |
| grating supports | 32.7 | 32.7 | the grating's span 1.2 m (325, ours) and AISC's lightest W | 100 psf on the grating | the grating at 0.70 of NAAMM's 1/4 in | derived: AISC v16 x 2.438 m |
| stiffeners, cap plates, welds | 49.4 | 44.0 | nothing derived: 5 % of the members (ours) | - | - | ours |
| walkway grating | 204.9 | 220.8 | what the walkway must cover (R4) x the grating's kg/m2 | 100 psf, 1/4 in | 0.70 of NAAMM's deflection | published 3.20 lb/ft2 ([Metals Depot](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating)) x derived area |
| winch/tow padeyes | 60.0 | 60.0 | the winch line's rating x2 (325, ours) | winch line 20,000 lb | nothing derived on the plate's 15 kg | ours |
| runner nose plates | 48.0 | 48.0 | nothing derived (sled ends) | riding up the tail | - | ours |
| jacks (and lugs) | 120.0 | 120.0 | nothing derived (325's M42 with a 300 mm foot) | setting on 6 jacks | worst jack 15.2 kN on an M42 8.8 screw (0.6 x 640 MPa x 1,121 mm2 = 430 kN): 0.04 | ours |
| push-screw lugs | 32.0 | 32.0 | nothing derived | pushing to the window | - | ours |
| tie-down rings | 24.0 | 24.0 | nothing derived (325: 8 rings) | 49 CFR 393.110: 3 needed | 8 rings for 3 tiedowns | ours |
| edge angles | 88.3 | 88.3 | nothing derived (325's fitting) | - | - | derived: AISC 4.9 lb/ft x 6.058 m |
| pedestal rail (rail_arm_0/rail_arm_1) | 340 | - | the stiffness allowable (381) | the arm's changing tilt | 0.318 of 0.350 mm (0.91); strength 0.05 | derived: 321's SHS rule (skid.py) |
| pedestal rivet (rivet_arm_0a/rivet_arm_1a) | 120 | - | the stiffness allowable (381) | the arm's changing tilt | 0.347 of 0.350 mm (0.99); strength 0.07 | derived: 321's SHS rule (skid.py) |
| pedestal module (module_arm) | 645 | - | the stiffness allowable (381) | the arm's changing tilt | 0.342 of 0.350 mm (0.98); strength 0.07 | derived: 321's SHS rule (skid.py) |
| pedestal nut (nut_arm_0/nut_arm_1) | - | 120 | the stiffness allowable (381) | the arm's changing tilt | 0.239 of 0.250 mm (0.96); strength 0.06 | derived: 321's SHS rule (skid.py) |
| pedestal rivet (rivet_arm_0b/rivet_arm_1b) | - | 120 | the stiffness allowable (381) | the arm's changing tilt | 0.347 of 0.350 mm (0.99); strength 0.07 | derived: 321's SHS rule (skid.py) |

Of the ~1.5 t a skid not under an arm, only the grating has a requirement behind it (R4); the
runners are set by the deck height and are at 0.10-0.29 of their stress allowable; the headers work
at 0.06; jacks, rings, edge angles, nose plates and lugs are 325's fittings with nothing derived.

## R3: lighter steel skids

Each concept is re-sized by skid.py's search (runner offsets the kicker rollers take, each arm's
lightest pedestal + members at 381's allowable, 1.5 M(k max) within Fy) with this run's changes.
C3 also searches the runner's section, the deck dropping with it (0.37 m less the depth below a
W14x22), the pedestals growing by as much, the members under an arm no deeper than the runner, and
the runner checked for lateral-torsional buckling between members (AISC 360-16 F2) and its web
over a roller (J10.2).

<!-- concepts -->
| Concept | What changes | Runner, deck m | Skid a + pedestals kg | Skid b + pedestals kg | Both kg | Change kg | Basis |
|---|---|---|---|---|---|---|---|
| C0 | today: 325's skid at 381's sizes (W14 runners, deck 0.37 m, W12x26 headers, 325's fittings, rectangular-bar grating) | W14x22 / W14x22, 0.370 | 2719.7 | 1756.3 | 4475.9 | +0.0 | derived (this script; items' bases in the item table) |
| C1 | C0 with sourced fittings: W6x9 headers (bridle strut, pushes at runner ends), 4 tie-down rings, removable bottle jacks, L2x2 edge angles | W14x22 / W14x22, 0.370 | 2472.3 | 1508.8 | 3981.1 | -494.9 | derived (this script; items' bases in the item table) |
| C2 | C1 with the lightest aluminium grating that meets NAAMM's 1/4 in at 100 psf: I-bar 19AI4 1 x 1/4 in, spans <= 1.0 m | W14x22 / W14x22, 0.370 | 2395.4 | 1426.0 | 3821.5 | -654.5 | derived (this script; items' bases in the item table) |
| C3 | C2 with the runner's section free (W6-W14): the deck drops with the runner, pedestals grow by as much, members within the runner's depth | W12x14 / W6x9, 0.324 | 2280.5 | 1222.8 | 3503.4 | -972.6 | derived (this script; items' bases in the item table) |

**The runners** (325's handling cases ×1.5, 0.6 Fy, L/300):

<!-- runner -->
| Concept, skid | Runner | Runners at m | Deck m | Unbraced m (Lp) | Worst stress MPa (x1.5), case | Allowable MPa | Ratio | Deflection mm (L/300 = 20.2) | Web at a roller (J10.2) | Jack under a lug: room mm | Basis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C0, a | W14x22 (32.7 kg/m) | -0.81, +0.77 | 0.370 | 0.80 (not checked) | 61, ends | 207 | 0.29 | 4.6 | 0.13 | 205 (GBJ010S 131 + 12 plate) | derived: AISC v16, AISC 360-16 F2 (Lr = 2 Lp ours), J10.2 (25 mm on a roller ours); x1.5 ours |
| C0, b | W14x22 (32.7 kg/m) | -0.81, +0.77 | 0.370 | 0.84 (not checked) | 21, ends | 207 | 0.10 | 1.6 | 0.04 | 205 (GBJ010S 131 + 12 plate) | derived: AISC v16, AISC 360-16 F2 (Lr = 2 Lp ours), J10.2 (25 mm on a roller ours); x1.5 ours |
| C3, a | W12x14 (20.8 kg/m) | -0.85, +0.77 | 0.324 | 0.80 (0.81) | 115, ends | 207 | 0.55 | 10.1 | 0.19 | 159 (GBJ010S 131 + 12 plate) | derived: AISC v16, AISC 360-16 F2 (Lr = 2 Lp ours), J10.2 (25 mm on a roller ours); x1.5 ours |
| C3, b | W6x9 (13.4 kg/m) | -0.83, +0.77 | 0.172 | 0.82 (0.97) | 100, ends | 207 | 0.48 | 17.4 | 0.07 | 7 (GBJ010S 131 + 12 plate) | derived: AISC v16, AISC 360-16 F2 (Lr = 2 Lp ours), J10.2 (25 mm on a roller ours); x1.5 ours |

**Each arm on C3** (pad + steel tilt that changes during a stop, at the tool, against 25 % of its
tolerance; 381's allowables unchanged):

<!-- arms -->
| Skid | Arm | Pedestal kg (column, height m) | Members | Changing tilt mrad: pad + steel | At the tool mm / share mm (ratio) | Strength (1.5 M(k max)): members, pedestal | Basis of the kg |
|---|---|---|---|---|---|---|---|
| a | rail_arm_0 | 175 (SHS 250x8.0, 0.73) | W8x10 | 0.0099 + 0.1511 | 0.321 / 0.350 (0.917) | 0.06, 0.05 | derived: 321's SHS rule, AISC v16 members |
| a | rail_arm_1 | 175 (SHS 250x8.0, 0.73) | W8x10 | 0.0099 + 0.1511 | 0.321 / 0.350 (0.917) | 0.06, 0.05 | derived: 321's SHS rule, AISC v16 members |
| a | rivet_arm_0a | 60 (SHS 100x6.0, 0.54) | W6x9 | 0.0017 + 0.2554 | 0.345 / 0.350 (0.986) | 0.02, 0.08 | derived: 321's SHS rule, AISC v16 members |
| a | rivet_arm_1a | 60 (SHS 100x6.0, 0.54) | W6x9 | 0.0017 + 0.2554 | 0.345 / 0.350 (0.986) | 0.02, 0.08 | derived: 321's SHS rule, AISC v16 members |
| a | module_arm | 675 (SHS 500x16.0, 0.80) | 2 pairs W12x14 | 0.0499 + 0.0693 | 0.341 / 0.350 (0.974) | 0.12, 0.06 | derived: 321's SHS rule, AISC v16 members |
| b | nut_arm_0 | 70 (SHS 140x5.0, 0.64) | W6x9 | 0.0017 + 0.1403 | 0.195 / 0.250 (0.781) | 0.02, 0.05 | derived: 321's SHS rule, AISC v16 members |
| b | nut_arm_1 | 70 (SHS 140x5.0, 0.64) | W6x9 | 0.0017 + 0.1403 | 0.195 / 0.250 (0.781) | 0.02, 0.05 | derived: 321's SHS rule, AISC v16 members |
| b | rivet_arm_0b | 65 (SHS 120x5.0, 0.69) | W6x9 | 0.0017 + 0.2427 | 0.345 / 0.350 (0.985) | 0.02, 0.07 | derived: 321's SHS rule, AISC v16 members |
| b | rivet_arm_1b | 65 (SHS 120x5.0, 0.69) | W6x9 | 0.0017 + 0.2427 | 0.345 / 0.350 (0.985) | 0.02, 0.07 | derived: 321's SHS rule, AISC v16 members |

**Before and after on the chosen line, by item** (C0 = the scored rows):

<!-- peritem -->
| Item | C0 a kg | C3 a kg | C0 b kg | C3 b kg | Change kg | C3's item | Basis (C3) |
|---|---|---|---|---|---|---|---|
| runners | 396.7 | 252.4 | 396.7 | 162.3 | -378.6 | runners W12x14, 2 x 6.058 m | derived: AISC v16 kg/m x length |
| end headers | 188.7 | 65.3 | 188.7 | 65.3 | -246.7 | end headers W6x9, 2 x 2.438 m | derived: AISC v16 kg/m x length |
| cross members under arms | 370.1 | 348.3 | 261.2 | 261.2 | -21.8 | cross members under arms W12x14, 4 x 2.438 m; cross members under arms W8x10, 4 x 2.438 m | derived: AISC v16 kg/m x length |
| grating supports | 32.7 | 32.7 | 32.7 | 32.7 | +0.0 | grating supports W6x9, 1 x 2.438 m | derived: AISC v16 kg/m x length |
| stiffeners, cap plates, welds | 49.4 | 34.9 | 44.0 | 26.1 | -32.4 | stiffeners, cap plates, welds (5 % of members) | ours |
| walkway grating | 204.9 | 128.1 | 220.8 | 137.0 | -160.6 | walkway grating aluminium 19-4 swaged I-bar 1 x 1/4 in (19AI4), 13.1 m2 | published 2.00 lb/ft2 ([Metals Depot](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating)) x derived area |
| winch/tow padeyes | 60.0 | 60.0 | 60.0 | 60.0 | +0.0 | winch/tow padeyes, both ends of each runner (89 kN winch line, x2), 4 | ours |
| runner nose plates | 48.0 | 48.0 | 48.0 | 48.0 | +0.0 | runner nose plates (sled ends, 30 deg), 4 | ours |
| jacks (and lugs) | 120.0 | 58.4 | 120.0 | 58.4 | -123.1 | bottle jacks Enerpac GBJ010S 10 t (131 mm closed) with 0.30 m foot plates, a removable set of 6 shared by both skids (half here), 3; jacking lugs welded to the runners, 6 | published 6.4 kg a jack; plate derived; lugs ours |
| push-screw lugs | 32.0 | 32.0 | 32.0 | 32.0 | +0.0 | push-screw lugs for trimming (M36 screw against a stop), 4 | ours |
| tie-down rings | 24.0 | 12.0 | 24.0 | 12.0 | -24.0 | transport tie-down rings (4: 49 CFR 393.110 needs 3 for 19.9 ft), 4 | ours |
| edge angles | 88.3 | 44.0 | 88.3 | 44.0 | -88.7 | edge angle L2x2x3/16, both long sides, 2 | derived: AISC kg/m x 6.058 m |
| risers | 0.0 | 19.4 | 0.0 | 13.9 | +33.3 | risers for deck-standing presenters (and a's rail magazine), 46 mm | ours |
| pedestals a | 1105 | 1145 | - | - | +40 | heights +46 mm | derived: 321's SHS rule |
| pedestals b | - | - | 240 | 270 | +30 | heights +198 mm | derived: 321's SHS rule |
| **skids + pedestals** | **2719.7** | **2280.5** | **1756.3** | **1222.8** | **-972.6** | both 4475.9 -> 3503.4 | derived (this script) |

**What C3 changes elsewhere**:

<!-- elsewhere -->
| What | C0 | C3 | Basis |
|---|---|---|---|
| deck top of skid a above the bed m | 0.370 | 0.324 | derived: 0.37 less the runner's depth below W14x22's |
| pedestal heights (base z less deck) | as today | a +46 mm, b +198 mm; arm bases unchanged in z | derived |
| deck top of skid b above the bed m | 0.370 | 0.172 | derived (as above) |
| stowed top on the Landoll 440B-53 m (limit 4.115) | 3.813 | 3.813: arms' bases keep their heights above the skid's underside | derived (docs/transport/transport.json) |
| deck-standing items (presenters, stowed gripper, magazine) | on the deck | presenters and magazine on risers of the drop (counted); the stowed gripper sits lower | ours |
| rover lane | 1.841 m | unchanged: same 2.438 m footprint, same offsets from the lane | derived |
| kicker rollers: runner centres 0.77-0.95 m, flange on a 15 in roller | a -0.81/+0.77, b -0.81/+0.77; 5.0 in | a -0.85/+0.77, b -0.83/+0.77; 4.0 in | published range (Landoll) |
| loaded skids a / b kg (one truck: each <= 9,696) | 5500.1 / 2407.7 | 5061.0 / 1874.2 | derived: rows less skid + this skid |

**Sensitivity to 325's handling factor** (C3's search at each factor):

<!-- dyn -->
| Handling factor (325: x1.5, ours) | Runners a / b | Skids + pedestals kg | Basis |
|---|---|---|---|
| x1.0 | W12x14 / W6x9 | 3503.4 | derived; factor ours |
| x1.5 | W12x14 / W6x9 | 3503.4 | derived; factor ours |
| x2.0 | W12x14 / W6x9 | 3503.4 | derived; factor ours |

## R4: the walkway

<!-- walkway -->
| Requirement | Figure | Basis |
|---|---|---|
| a hole is a gap >= 2 in (5 cm) in a walking-working surface | the frame's open bays between members (<= 1.2 m x 2.4 m, 0.25-0.35 m deep) are holes | published: [OSHA 1910.21](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.21) |
| a hole < 4 ft above a lower level: covers or guardrails against tripping or stepping into it | the whole deck a person can step onto from the bed, less pedestal plates | published: [OSHA 1910.28(b)(3)(ii)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28) |
| a cover carries 2 x its intended load; secured | grating at 100 psf within 1/4 in, clipped down | published: [1910.29(e)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.29); [NAAMM](https://www.mcnichols.com/blog/bar-grating-load-tables-explained) |
| walkway clear width | 800 mm (600 for occasional use; 500 for < 2 m runs) | published: [ISO 14122-2:2016](https://www.iso.org/standard/61281.html) (as summarised by BSI/iTeh; text not read) |
| the owner | heavy robotics on a steel skid, never a wood deck; 344: the deck carries feeders, cabinets and stands and reaches every arm's base | library (cell-mass-and-transport) |
| **what it must cover** | **the deck less pedestal plates: open bays anywhere on it are holes a person can step into from the bed; an 800 mm strip alone leaves holes beside it** | derived from the rows above |

So the walkway is the whole deck less the pedestal plates, as today; the lever is the grating's own
mass. The lightest aluminium grating that meets NAAMM's 1/4 in under 100 psf (steel is heavier at
any span), on C2's frame:

<!-- gratings -->
| Grating (both skids' deck less plates) | kg/m2 | Span m (NAAMM 1/4 in at 100 psf) | Deflection mm, stress MPa | Grating kg | Supports kg | Grating + supports kg | Basis |
|---|---|---|---|---|---|---|---|
| aluminium 19-4 swaged 1-1/4 x 3/16 in | 15.62 | 1.20 | 4.4, 32 | 425.7 | 68.6 | 494.2 | published lb/ft2 ([Metals Depot](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating)); span derived (bar I exact) |
| aluminium 19-4 swaged I-bar 1-1/4 x 1/4 in (19AI4) | 11.62 | 1.20 | 6.3, 46 | 316.6 | 68.6 | 385.2 | published lb/ft2 ([Metals Depot](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating)); span derived (bar I bounded below by its area as a rectangle) |
| aluminium 19-4 swaged I-bar 1 x 1/4 in (19AI4) | 9.76 | 1.00 | 5.9, 50 | 266.0 | 68.6 | 334.6 | published lb/ft2 ([Metals Depot](https://www.metalsdepot.com/aluminum-products/aluminum-bar-grating)); span derived (bar I bounded below by its area as a rectangle) |

The I-bar's stiffness is bounded below here (its area from the published weight, taken as a
rectangle); a maker's load table would allow longer spans. 1 in bars lower the deck 6 mm more than
1-1/4 in (not counted). **Lightest: 19AI4 I-bar 1 x 1/4 in, 266.0 kg for both decks against today's
425.7** (−159.7), with no extra supports on these frames (member gaps ≤ 0.85 m).

## R5: recommendation

**Land C3: −972.6 kg on the chosen line** (skids + pedestals 3,503.4 kg; C2, −654.5 kg, if the
deck must stay at 0.37 m). The three tightest margins, all 381's allowables, unchanged in kind:

<!-- margins -->
| Margin | Value | Limit | Fraction left | Basis |
|---|---|---|---|---|
| rivet arms' changing tilt at the tool (skid a; 381's allowable) | 0.345 mm | 0.350 mm | 0.014 | derived (this script) |
| rivet arms' changing tilt at the tool (skid b; 381's allowable) | 0.345 mm | 0.350 mm | 0.014 | derived (this script) |
| module arms' changing tilt at the tool (skid a; 381's allowable) | 0.341 mm | 0.350 mm | 0.026 | derived (this script) |
| rail arms' changing tilt at the tool (skid a; 381's allowable) | 0.321 mm | 0.350 mm | 0.083 | derived (this script) |
| skid b's runner deflection on its ends (as a fraction) | 17.4 mm | 20.2 mm | 0.139 | derived (this script) |
| cross-talk, rivet arms at 100 MN/m3 (349's tool on these runners and masses) | own 0.345 + 0.37 mm | ±1.40 mm | 0.490 | derived (crosstalk.py) |
| cross-talk, rail arms at 100 MN/m3 (349's tool on these runners and masses) | own 0.321 + 0.20 mm | ±1.40 mm | 0.631 | derived (crosstalk.py) |

Next after them: skid b's W6x9 runner deflects 17.4 of L/300's 20.2 mm on its two ends (L/300 is
325's, of weak provenance), and a 131 mm bottle jack has 7 mm to spare under a lug on that runner.

**What a line run must do to land it** (after 387 and 391, on their plans):

1. `skid.py`: let the runner's section vary with the deck at 0.37 m less its depth below a W14x22;
   bound the members under an arm by the runner's depth (`members_for(max_depth=...)`); pedestals
   from the new deck (`DECK_Z`); end headers W6x9; grating 19AI4 I-bar 1 x 1/4 in, 2.00 lb/ft², spans
   ≤ 1.0 m; `FITTINGS` as this run's C3 (removable jack set, 4 rings, L2x2x3/16, jacking lugs);
   risers for deck-standing items; the F2 and J10.2 checks. `light_skid.py`'s `design()` is that code.
2. Re-run it on the line's own plans and wrench data, then 349's cross-talk; write the skid and
   pedestal rows in `rover_cell/mass/rows.csv` from it.
3. The layout: pedestal boxes from the new decks (a −46 mm, b −198 mm), presenters and the rail
   magazine on risers, and the platform's deck height wherever the checker or planner models it
   (0.37 m in `layout/layout_plan_test.cc`'s comment); `docs/transport/transport.json` regenerated.

## R6: line M's successor with UR20 rail arms

<!-- r6 -->
| Line | Concept | Skid a + pedestals kg | Skid b + pedestals kg | Both kg | Saving kg | Basis |
|---|---|---|---|---|---|---|
| M with UR20 rail arms (2 x 64 kg) | C0 | 2546.7 | 1756.3 | 4303.0 | - | derived; UR20 loads scaled by 321's rule (ours), rows' KR 20 mass swapped |
| M with UR20 rail arms (2 x 64 kg) | C3 | 2096.7 | 1222.8 | 3319.5 | 983.4 | derived; UR20 loads scaled by 321's rule (ours), rows' KR 20 mass swapped |

The UR20's loads are 321's scaling of the KR 210's (ours, as for the KR 20/10), its mass, payload
and reach UR's (run 390); only the arms' mass in the rows is swapped (controllers unchanged).

## Assumptions and what would settle them

- **Ours**: the ×1.5 handling factor, L/300, roller rows 3 m apart (325); the bridle's 30°; stowed
  centres of mass; μ 0.6 on gravel; Lr = 2 Lp (below AISC's tabulated Lr: a lower bound); 25 mm of
  bearing on a roller; ring, lug, riser and padeye masses; 5 % for welds.
- Shim packs stay 0.128 m wide (386's strip) under the narrower W12/W6 flanges (0.10 m), so the pad
  compliance is 381's.
- Pushes only at runner ends, and a removable jack set carried with the cell, are method changes:
  the setting procedure (325 R4 steps 4-6) must say so.
- ISO 14122-2's widths are from summaries, not the standard's text; they do not change the answer.
- A fabricator's drawing and weight; Enerpac's datasheet for the GBJ010S (5.0 kg is a retailer's,
  the model is marked discontinued: its successor GBJ010SA is similar); a maker's load table for
  the 1 in I-bar; a dealer's word that the alignment pins of a Landoll 440 engage W6 and W12 runners.
