# Two trucks: the short tilt-bed truck that carries one platform, and what a platform may weigh on it (task 413)

Brought onto main by task 422 from branch `org/413-find-the-truck-that-carries` (c47189e), unchanged, as the basis of the 10,700 kg gate (`bay/flat_rack.h`) and of the per-platform truck check (`tools/video/transport.py`, `docs/transport/transport.json`); the figures below are run 413's, on line N (v55).

The owner (2026-12-09): each platform travels on its own truck with a 20 ft bed, no 53 ft semi; set
down without a crane by a tilt-bed truck; mass in transit a gate, 13,608 kg (30,000 lb) a platform.
This desk study names real trucks of that kind, works out what each carries without a permit and
how tall the stowed platform stands on it, and says which gate the design should hold.

Every figure is published (a maker's, dealer's or regulator's, linked below), derived from such
figures by `two_trucks.py`, or ours (assumed, with the reason, and swept). The tables between the
markers are the script's output, checked by `python3 docs/transport/two-trucks/two_trucks.py --check`.

## Answer

- **13,608 kg is not carried by the usual short tilt-bed truck.** The kind that sets a 20 ft skid
  down without a crane and is a single short truck is the **industrial rollback** (tilt-and-slide
  carrier, 26-30 ft deck, 30,000 lb deck rating, Class 8 6x4 chassis). Its 30,000 lb is a
  structural deck rating only (Miller's and Landoll's sheets say so); with the truck's own ~27,000 lb
  and the deck hanging ~12 ft behind the drive axles, **the drive tandem reaches its federal 34,000 lb
  first: 10,808 kg a platform on a 26 ft deck, 12,052 kg on 30 ft**. At 13,608 kg the 26 ft unit's
  tandem carries 39,016 lb, **5,016 lb (2,275 kg) over**.
- **Only a low-deck (LCG) rollback clears 13 ft 6 in with today's platform a** (stowed top 2.8736 m above
  the skid's underside): Miller's LCG deck at 47.25 in leaves **41 mm**; a conventional industrial
  carrier's deck sits 6-8 in higher (Miller's own comparison) and is **137 mm over**; a hooklift
  frame 49 mm over.
- **Recommendation (R3): design to a tandem-axle LCG industrial rollback, 26-30 ft deck, and a gate of
  10,700 kg a platform** (the 26 ft unit's 10,808 kg rounded down, so it holds on any 26-30 ft
  tandem LCG carrier). Tightest limit behind it: the drive tandem, 34,000 lb (23 CFR 658.17), at
  33,807 lb: 193 lb (88 kg) to spare. Its other two limits: the stowed top of platform a, 41 mm
  under 13 ft 6 in, and the winch (below).
- 13,608 kg is reached only by trucks the owner's intent does not favour: a rollback with a
  pusher (lift) axle, 4 axles (RBP30: 13,558 kg, bound by the bridge formula, 50 kg short; rare to
  hire), or a tag-and-tilt trailer behind a straight truck (TT24: 15,885 kg, but ~58 ft long, as
  long as the semi it replaces). A 53 ft Landoll (the ruled-out reference) carries 19,392 kg.

## What the lower gate costs the design

- **Mass: nothing so far.** The heaviest platform of any line planned to date is line L's a at
  6,888.2 kg (`rover_cell/progress.md`); line N's a is 5,500.2. Line K, 13,201.7 kg over both
  platforms, fits two trucks if neither platform passes 10,700 (its split is not in the record; L's
  split, 64/36, would give 8,400 / 4,800). The replacement module station (task 409) must keep its
  heavier platform ≤ 10,700 kg, not ≤ 13,608: 2,908 kg less room a platform.
- **Height: the real constraint.** On an LCG rollback the stowed top may rise only 41 mm (to
  2.915 m above the skid's underside), against 301 mm on the Landoll 440 (task 338). Any taller
  stowed arm or the planned 409 station must be checked against 2.915 m.
- **Skid:** a rollback has no kicker rollers and loads at 11°, not 6.5°. Dragging 10,700 kg of steel
  runner on a steel deck needs 14,200 lb sliding, up to 23,000 lb to break it free (μ 0.8 static,
  ETB) against the carrier's 20,000-30,000 lb winch. **Polyethylene wear shoes on the runners
  (μ 0.20) bring it to 9,100 lb**, inside a 20,000 lb winch on one line; or specify the 30,000 lb
  planetary winch (Miller option). The runner ends need a lead-in of at least 11° to climb the deck's
  tail. Runner spacing (±0.86 m) and width (96 in) need no change: a rollback deck is flat and
  102 in wide.

## R2: what the skid needs on each kind

| kind | runners (±0.86 m, W14x26 / 394's W12x14) | winch points | rollers | approach | verdict |
|---|---|---|---|---|---|
| rollback (RB26, RB30, JD28, LD26, RBP30) | bear anywhere on a flat 102 in deck | 325's two front padeyes and bridle, as on the Landoll | none on the deck: polyethylene shoes under the runners (ours), or slide steel on steel with a 30,000 lb winch | 11° (Miller LCG); runner ends chamfered ≥ 11° | fits as designed, plus shoes |
| hooklift (HL22) | must become hooklift long rails at 40.5-41.3 in centres (Hiab), with a hook bail at 54 or 61.75 in and rear rollers: a new subframe (~1,500 lb, ours) | the hook bail, not a winch | the truck's rear rollers on the long rails | n/a (arm lifts the body) | needs a skid redesign; also 49 mm over height |
| tag-and-tilt trailer (TT24) | flat 102 in deck | add a winch: none is listed | none | not published | fits; winch to be added |
| roll-off (cable hoist, CTOS rents 60,000 lb, 16-24 ft containers) | must become ANSI roll-off rails with the hoist's rollers | the hoist cable hook | the truck's | not published | not tabulated: no maker's deck height found, and it needs the same rail redesign as the hooklift |

## R4: the rovers on the same kind

A 26-30 ft rollback takes two rovers abreast in one file (rover 5.328 m over its wheels, two 1.29 m
bodies in 102 in, run 379: 1 mm of tyre past each body side, still inside), 4,890 kg, top 2.05 m.
**Seven rollbacks deliver a working system (2 platforms + 10 rovers) with no 53 ft trailer**,
against 1 Landoll + 2 flatbeds today (run 338). The rovers cannot drive themselves up: 11° is a
19.4 % grade and the drive is sized for 15 % (`rover-drive`); they are winched up, as a rollback
takes a car (whether the drive back-drives freely is not established).

## R5: rent (not met: almost no prices are published)

| kind | daily rent | source |
|---|---|---|
| rollback, bare | $200-400 a day, $1,000-1,500 a week (Washington, 2025; rating not stated) | COUNTBRICKS (a rental-marketplace guide, not a renter's price list) |
| rollback with driver | by the hour from towing / heavy-haul firms; no published industrial rate found | - |
| hooklift (tandem) | quote only | CTOS-HOOK |
| roll-off 60,000 lb | quote only; minimum term longer than one week | CTOS-ROLLOFF |
| tag trailer | quote only | CTOS-TRL |
| 53 ft Landoll + tractor | trailer: "call for availability" or flat monthly; tractor: no base rate published | HALE, LTC, PENSKE |

## Assumptions that are ours, and how much they move the answer

- Chassis 18,700 lb with 60 % on the steer axle (one dealer listing; swept 55-65 %: RB26
  10,286-11,330 kg). The whole RB26 tare, 26,970 lb, agrees with a listed 28 ft Jerr-Dan on an
  International 9200i at 26,800 lb unladen (UNIT-WT, a search extract) within 0.6 %.
- Platform centre of mass at the skid's middle (±0.5 m: RB26 9,887-11,918 kg). The mass tables
  should record each platform's centre of mass along the skid; the gate assumes it is not behind the
  middle.
- Federal limits without a permit; some states allow more on a tandem (grandfathered), none less on
  the Interstate. Steer axle 20,000 lb (single-axle limit and the 20k front axle these chassis carry);
  state tyre-width limits are not checked.
- Platform set against the headboard (the script scans every position on the deck; the headboard is
  best on every unit because the drive tandem binds).
- Turning radius: Ackermann at a 45° wheel cut (Meritor's MFS steer axles publish up to 55°), outer
  front wheel; the tag trailer's figure is its towing truck's.
- Body weights for the 30 ft and 40 Series carriers scaled from Landoll's published HDI30 weights
  (+85 lb a foot, +1,500 lb for the 40,000 lb deck, ours); the tag-and-tilt trailer's tare is the
  LK-20-T's GVWR less its capacity (7,350 lb) plus 1,500 lb for the tilt (ours).

## Not found, and so not claimed

- No published load angle or deck height for Jerr-Dan's or Landoll's industrial carriers, or for the
  LK-20TT; no published turning radius for any chassis; no published daily rate for any of the kinds.
- No traveling-axle tilt trailer shorter than 48 ft: Landoll's shortest (317) comes in 48, 50 and
  53 ft (LAND317).

## Sources

| key | what | link |
|---|---|---|
| MILLER-LCG | Miller Industries LCG carrier 30/40 Series sheet: 30,000 / 40,000 lb deck, 26-30 ft, 102 in, deck 6.25 in (SSW) / 9.00 in (DRW) above a 41 / 39-42 in frame, 6-8 in lower than conventional, load angle as low as 11°, 30,000 lb planetary winch option, GVWR 50,000-66,000 / 56,000-80,000, CA 174-206 in | https://zips.com/document-finder/attachment/7963/25d9b3712917cde7fa04f889ad755898472df78e20c74067be65cae16c4b7655.pdf |
| JD-15T | Jerr-Dan 15-Ton LP industrial carrier: 30,000 lb deck, 24-30 ft, 96/102 in, 20,000 lb winch, GVWR ≥ 46,000 | https://www.jerrdan.com/dfsmedia/e4042b10c9ce4595b4cc059f1299f079/150324-source/options/download/15-ton-industrial-spec-sheet-v0824 |
| LISTING-567 | 2026 Peterbilt 567 with Jerr-Dan 15-ton 28 ft, 60,000 GVWR, 20,000 front, 2 x 20,000 rear (dealer; read via a search extract, the page refuses scripts) | https://www.truckpaper.com/listing/for-sale/253850431/2026-peterbilt-567-rollback-tow-trucks |
| LANDOLL-HDI | Landoll Loadoll III HDI30: 30,000 lb, 22-28 ft, 102 in, body 6,900-7,520 lb, CA 138-226 | https://www.waterstruck.com/?p=882 |
| HIAB-ULT | Hiab Multilift Ultima 21S/26S/30S: 50,000-72,000 lb, 20-22 ft bodies, body mounting height 9.8-10.6 in, frame up to 45 in, long rails 40.5-41.3 in, weights 5,510-6,330 lb, GVWR ≥ 60,000-80,000 | https://cms.hiab.com/globalassets/documents/local/united-states/ultima-21-26-_-30---hooklift-tech-data.pdf |
| LK-20TT | Load King LK-20TT tag-and-tilt: 20 t, 24 ft deck, 8 ft 6 in wide, 37 in deck, 34 ft 3 in overall, 2 axles | https://www.customtruck.com/trailers/lk-20tt/ |
| LK-20T | Load King LK-20-T tag trailer: 40,000 lb at GVWR 47,350, 2 x 22,500 lb axles, 36 in deck | https://www.customtruck.com/wp-content/uploads/2019/04/LK-20-T.pdf |
| LAND440 | Landoll 440/455 traveling axle (runs 321, 325, 338) | https://landoll.com/wp-content/uploads/2025/10/Printable-440-455-TravelingAxle-Landoll-Trailers-1025.pdf |
| LAND317 | Landoll 317/318: 48, 50, 53 ft only; 38 in deck; 8.5° | https://landoll.com/wp-content/uploads/2025/06/Printable-317-318-TravelingAxle-Landoll-Trailers-0525.pdf |
| CTOS-T880 | 2024 Kenworth T880 6x4 day cab, approximate bare weight 18,700 lb (dealer; search extract, the listing has since left the page) | https://www.customtruck.com/new-used/vocational/tractor/2024-kenworth-t880-6x4-road-tractor/RJ352814 |
| KW-T880S | Kenworth T880S: 114 in BBC, 28 in bumper setting | https://www.truckinginfo.com/news/kenworth-adds-set-forward-option-for-t880 |
| UNIT-WT | 28 ft Jerr-Dan on an International 9200i, unladen 26,800 lb (search extract) | https://www.machinio.com/model/jerr-dan-rollback |
| CFR | 23 CFR 658.17: 20,000 lb single, 34,000 lb tandem, bridge formula, 80,000 lb | https://www.ecfr.gov/current/title-23/chapter-I/subchapter-G/part-658/section-658.17 |
| FHWA | The bridge formula and its table | https://ops.fhwa.dot.gov/freight/publications/brdg_frm_wghts/bridge_formula_gross_weight_limits.htm |
| ETB | Friction: steel on steel clean and dry 0.5-0.8 static, 0.42 sliding; polyethylene on steel 0.2 | https://www.engineeringtoolbox.com/friction-coefficients-d_778.html |
| MERITOR | Meritor MFS steer axles, up to 55° wheel cut (search extract) | https://www.cummins.com/components/drivetrain-systems/axles/front-non-drive/mfs |
| ZIPS-IND | Industrial carriers in 20,000 / 30,000 / 40,000 lb, dealer stock | https://zips.com/trucks-and-equipment/rollback-carriers/industrial-carriers |
| CTOS-HOOK, CTOS-ROLLOFF, CTOS-TRL | Custom Truck One Source rentals: hooklift trucks; 60,000 lb cable roll-off (16-24 ft containers); trailers | https://www.customtruck.com/rentalportal/hooklift-trucks/ , https://www.customtruck.com/rental/waste/roll-off-trucks/60000-lbs-cable-tandem-axle-roll-off-truck/753-2105 , https://www.customtruck.com/rental/trailers |
| COUNTBRICKS | Rollback rental guide, Washington | https://www.countbricks.com/post/rollback-truck-rental-washington-heavy-equipment-hauling |
| HALE, LTC | Landoll traveling-axle trailers for rent, call for price | https://www.truckpaper.com/listings/for-lease/landoll/traveling-axle-trailers-semi-trailers/15104 |
| PENSKE | Tandem-axle day cab rental | https://www.pensketruckrental.com/commercial-truck-rental/commercial-trucks/heavy-duty-trucks/tandem-axle-day-cab/ |

## The tables (`two_trucks.py`)

Units: `pub` published, `der` derived, `ours` assumed, `n/p` not published, `n/a` not applicable.
Heights: deck height plus the stowed top of platform a (2.8736 m) or b (1.7449 m), line N, v55
(`docs/transport/transport.json`), against 4.1148 m.

<!-- tables begin -->
### R1: the units

| id | unit | deck ft | deck rating lb | deck height in | load angle deg | winch lb | GVWR lb | overall ft | turning radius ft | rent in the US |
|---|---|---|---|---|---|---|---|---|---|---|
| RB26 | Miller Industries Century/Vulcan 30 Series LCG (super single), 26 ft, on a 6x4 Class 8 chassis | 26 (pub, MILLER-LCG) | 30,000 (pub, MILLER-LCG) | 47.2 (pub, MILLER-LCG) | 11 (pub, MILLER-LCG) | 30,000 (pub, MILLER-LCG) | 60,000 (pub, MILLER-LCG) | 35.7 (der) | 34.0 (der) | with driver from heavy-haul towers; bare: COUNTBRICKS |
| RB30 | Miller Industries 30 Series LCG (super single), 30 ft, on a 6x4 Class 8 chassis | 30 (pub, MILLER-LCG) | 30,000 (pub, MILLER-LCG) | 47.2 (pub, MILLER-LCG) | 11 (pub, MILLER-LCG) | 30,000 (pub, MILLER-LCG) | 60,000 (pub, MILLER-LCG) | 39.7 (der) | 37.7 (der) | as RB26 |
| JD28 | Jerr-Dan 15-Ton LP industrial carrier, 28 ft, on a Peterbilt 567 6x4 (60,000 GVWR, 20k/40k) | 28 (pub, JD-15T) | 30,000 (pub, JD-15T) | 54.2 (der, MILLER-LCG) | n/p [JD-15T] | 20,000 (pub, JD-15T) | 60,000 (pub, LISTING-567) | 37.7 (der) | 35.9 (der) | as RB26 |
| LD26 | Landoll Loadoll III HDI30-26, 26 ft, on a 6x4 Class 8 chassis | 26 (pub, LANDOLL-HDI) | 30,000 (pub, LANDOLL-HDI) | 54.2 (der, MILLER-LCG) | n/p [LANDOLL-HDI] | n/p [LANDOLL-HDI] | 60,000 (ours) | 35.7 (der) | 33.7 (der) | as RB26 |
| RBP30 | Miller Industries 40 Series LCG, 30 ft, 40,000 lb deck, on a 6x4 chassis with a 13,500 lb pusher | 30 (pub, MILLER-LCG) | 40,000 (pub, MILLER-LCG) | 47.2 (pub, MILLER-LCG) | 11 (pub, MILLER-LCG) | 30,000 (pub, MILLER-LCG) | 80,000 (pub, MILLER-LCG) | 39.7 (der) | 37.7 (der) | rare; dealer stock (ZIPS-IND) |
| HL22 | Hiab Multilift Ultima 21S-6100 hooklift (50,000 lb), 20-22 ft body, on a 6x4 Class 8 chassis | 22 (pub, HIAB-ULT) | 50,000 (pub, HIAB-ULT) | 50.8 (der, HIAB-ULT) | n/a [HIAB-ULT] | n/a [HIAB-ULT] | 60,000 (pub, HIAB-ULT) | 33.7 (der) | 32.3 (der) | CTOS-HOOK (quote) |
| TT24 | Load King LK-20TT 20-ton tag-and-tilt trailer, 24 ft deck, behind a 6x4 truck | 24 (pub, LK-20TT) | 40,000 (pub, LK-20TT) | 37 (pub, LK-20TT) | n/p [LK-20TT] | none listed [LK-20TT] | 47,350 (pub, LK-20T) | 57.9 (der) | 26.9 (der) | CTOS-TRL (Load King is CTOS's brand) |
| L440 | Landoll 440B-53 behind a 6x4 day cab | 43.2 (pub, LAND440) | 80,000 (pub, LAND440) | 37 (pub, LAND440) | 6.5 (pub, LAND440) | 20,000 (pub, LAND440) | 80,000 (pub, CFR) | 71.0 (der) | n/p (der) | trailer: HALE/LTC (quote); tractor: PENSKE |

### R2: the heaviest platform each carries without a permit, and its stowed height

| id | tare lb | wheelbase in | bridge L ft | skid front behind headboard in | heaviest platform kg | binds | next limit kg | at 13,608 kg: steer / tandem lb | top of a m (margin) | top of b m (margin) |
|---|---|---|---|---|---|---|---|---|---|---|
| RB26 | 26,970 | 260 | 23.8 | 0 | **10,808** | drive tandem 34,000 lb | 12,034 (gross bridge 53500 lb) | 17,955 / 39,016 | 4.074 (+0.041) | 2.945 (+1.170) |
| RB30 | 27,310 | 292 | 26.5 | 0 | **12,052** | drive tandem 34,000 lb | 12,248 (steer axle 20,000 lb) | 20,829 / 36,482 | 4.074 (+0.041) | 2.945 (+1.170) |
| JD28 | 27,130 | 276 | 25.2 | 0 | **11,440** | drive tandem 34,000 lb | 12,415 (gross bridge 54500 lb) | 19,472 / 37,658 | 4.252 (-0.137) | 3.123 (+0.992) |
| LD26 | 26,970 | 258 | 23.7 | 0 | **10,694** | drive tandem 34,000 lb | 12,034 (gross bridge 53500 lb) | 17,710 / 39,260 | 4.252 (-0.137) | 3.123 (+0.992) |
| RBP30 | 29,610 | 292 | 26.5 | 0 | **13,558** | gross bridge 59500 lb | 14,029 (pusher + tandem bridge 43000 lb) | 17,282 / 28,829 (pusher 13,500) | 4.074 (+0.041) | 2.945 (+1.170) |
| HL22 | 25,230 | 246 | 22.7 | 0 | **9,141** | drive tandem 34,000 lb | 11,916 (gross bridge 53000 lb) | 13,247 / 41,983 | 4.164 (-0.049) | 3.035 (+1.080) |
| TT24 | 32,460 | 200 | 49.8 | 0 | **15,885** | trailer tandem 34,000 lb | 17,463 (trailer GVWR 47350 lb) | 10,123 / 22,236 (trailer 30,102) | 3.813 (+0.301) | 2.685 (+1.430) |
| L440 | 37,247 | 0 | 0.0 | 0 | **19,392** | gross 80,000 lb | 22,680 (10 ft concentrated 50,000 lb) | - | 3.813 (+0.301) | 2.685 (+1.430) |

### R2: sensitivity of the heaviest platform, kg (the inputs that are ours)

| id | as above (skid where it carries most) | platform CG 0.5 m forward | 0.5 m rearward | tare +1,000 lb | tare -1,000 lb | chassis 55 % on steer | 65 % |
|---|---|---|---|---|---|---|---|
| RB26 | 10,808 | 11,918 | 9,887 | 10,584 | 11,031 | 10,286 | 11,330 |
| RB30 | 12,052 | 9,848 | 11,025 | 11,264 | 12,303 | 11,466 | 10,715 |
| JD28 | 11,440 | 11,218 | 10,465 | 11,203 | 11,677 | 10,886 | 11,994 |
| LD26 | 10,694 | 11,793 | 9,782 | 10,472 | 10,915 | 10,176 | 11,212 |
| RBP30 | 13,558 | 13,558 | 12,833 | 13,104 | 14,011 | 13,443 | 13,558 |
| HL22 | 9,141 | 10,038 | 8,383 | 8,951 | 9,331 | 8,697 | 9,584 |
| TT24 | 15,885 | 17,290 | 14,692 | 15,436 | 16,335 | - | - |

### R2: winch pull to drag a platform up the deck, single line, lb

| platform | kg | at 11 deg, steel runner on steel deck (mu 0.42 sliding / 0.8 static, ETB) | at 11 deg, polyethylene shoes on steel (mu 0.20, ETB) | at 6.5 deg on Landoll kicker rollers (mu 0.05, ours) |
|---|---|---|---|---|
| N a (today) | 5,500 | 7,313 / 11,836 | 4,694 | 1,975 |
| gate | 13,608 | 18,093 / 29,284 | 11,614 | 4,887 |
| recommended gate | 10,700 | 14,227 / 23,026 | 9,132 | 3,842 |

### R2: tandem rollback, deck length swept (Miller's CA for each length, body +85 lb a ft)

| deck ft | CA in | heaviest platform kg | binds |
|---|---|---|---|
| 26 | 174 | 10,808 | drive tandem 34,000 lb |
| 27 | 182 | 11,122 | drive tandem 34,000 lb |
| 28 | 190 | 11,434 | drive tandem 34,000 lb |
| 29 | 198 | 11,744 | drive tandem 34,000 lb |
| 30 | 206 | 12,052 | drive tandem 34,000 lb |

### R3: the recommended gate on the recommended kind (RB26, any 26-30 ft tandem LCG rollback)

| platform kg | steer lb (of 20,000) | drive tandem lb (of 34,000) | gross lb (of bridge 53,500) |
|---|---|---|---|
| 10,700 | 16,753 | 33,807 (+193) | 50,559 (+2,941) |
| 13,608 | 17,955 | 39,016 (-5,016) | 56,971 (-3,471) |

### R4: rovers on the same kind (rover 5.328 m over its wheels, 1.29 m body, 2,445.1 kg, 0.85 m high)

| id | in file | abreast | rovers a truck | rover load kg | top m | trucks for 2 platforms + 10 rovers |
|---|---|---|---|---|---|---|
| RB26 | 1 | 2 | 2 | 4,890 | 2.050 | 7 |
| RB30 | 1 | 2 | 2 | 4,890 | 2.050 | 7 |
| TT24 | 1 | 2 | 2 | 4,890 | 1.790 | 7 |
| L440 | 2 | 2 | 4 | 9,780 | 1.790 | 5 |
<!-- tables end -->
