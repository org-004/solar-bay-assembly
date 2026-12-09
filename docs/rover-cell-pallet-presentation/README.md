# Line L's module pallets: a lighter presentation and a shorter swing (task 382)

A paper study with planner probes. It changes no layout, no plan and no `rows.csv` row on any
branch. It starts from `main` at 7e7f871, using L's committed layouts and plans.

    python3 -I docs/rover-cell-pallet-presentation/pallets.py           # every figure below
    python3 -I docs/rover-cell-pallet-presentation/pallets.py --check   # also asserts the key ones

The script is pure Python with no numpy. It reads L's layouts and plans and `models/arm.xml`.
It prints every table on this page. The planner figures come from the probes below; it keeps
them as constants (`PROBES`), because the probe plans are not committed.

## The answer

- **Seconds: yes, but much less than the swing angle suggests.** The recommended placement cuts
  the module arm's A1 travel per pair stop from 468° to 312°. On paper that is worth at most
  2.71 s a module. The planner gives −0.385 s a module with seed 1 and −0.574 s with seed 2,
  over the mix. Both seeds clear the 0.10 s threshold.
- **Why so much less: A1 travel is not what binds.**
  - L's moves run at the 0.87 torque limit (TOPP), not at A1's speed.
  - In the probe, the empty swing back to the wait pose fell from 240° to 152° but saved only
    0.25 s (4.74 → 4.49 s).
  - The swing between the two takes fell from 125° to 45° and saved 1.19 s.
  - The move to the set got slower (+0.54 s), because the wrist turns further (A4 153°).
- **Mass: lighter stands save 230.4 kg (published) or 272.7 kg (derived).** Both keep L's take
  height, so neither the planner nor physics needs to see the change.
- **The pallet set on the bed saves all 453.6 kg, but costs seconds L does not have.** Placed on
  the bed, the mix is 18.371 s a module, which fails the gate by 0.371 s. Closing that gap would
  take a separate time saving of at least 0.371 s a module.

## R1: presenting one pallet of 36

Full pallet: 1,300 kg. That is rows.csv's figure: 36 × 32.4 kg = 1,166.4 kg of modules
(published, `library/parts.md`) plus packaging (ours). No maker found publishes a gross figure
for a 2,382 × 1,134 module.

| Option | Parts a pallet | kg a pallet | kg both | saves of 453.6 | basis | source |
|---|---|---|---|---|---|---|
| L today: Uline H-2508 stands | 2 × 113.4 | 226.8 | 453.6 | 0 | published | [uline H-2508](https://www.uline.com/Product/Detail/H-2508/Stackers-and-Positioners/Pallet-Stand-5000-lb-Capacity): 250 lb, 5,000 lb, 20/30/35 in |
| **(a) Little Giant SPS-4048-AH-LR stands** | 2 × 55.8 | 111.6 | **223.2** | **230.4** | published | [spill911](https://spill911.com/products/little-giant-sps-4048-ah-lr): 123 lb, 4,000 lb rated, deck 40 × 48 in, 27.5–43.5 in (set 30 in = 0.762 m, as L's) |
| (a) Uline H-10612 mobile stands | 2 × 95.7 | 191.4 | 382.8 | 70.8 | published | [uline H-10612](https://www.uline.com/Product/Detail/H-10612/Stackers-and-Positioners/Mobile-Pallet-Stand-3600-lb-Capacity): 211 lb, 3,600 lb, 24–34 in |
| (a) fabricated steel dock (one a pallet) | 1 × 90.4 | 90.4 | 180.9 | 272.7 | derived | `steel_table()`: S355 RHS/SHS, 2.45 × 1.15 m top at 0.75 m; long beams at 21 MPa under 1.3 t |
| **(b) on the levelled bed** | none | 0 | 0 | 453.6 | ours | the pallet's own deck is taken as 0.14 m (ours) |
| (c) a site forklift holds it at height | none carried | 0 | 0 | 453.6 | ours | ties up a forklift for about 10.7 min a pallet (36 × 17.9 s) |
| (c) empty module pallets as dunnage | none carried | 0 | 0 | 453.6 | ours | site material; height in 0.14 m steps; the level is not sensed |

Each Little Giant carries 650 kg against its 1,814 kg rating (36 %).

**(b) The pallet on the bed: what it does to reach and torque**

- **The take height.** The take drops 0.612 m: the module centre goes from 1.319 m to 0.707 m.
- **Reach.** The checker reaches all 36 slots of both pallets at L's placement and at the
  recommended one.
- **Clearance at L's placement.** The take's approach and retreat pass 0.037 m and −0.039 m from
  platform a's side rail, against 0.050 m.
- **What fixes it.** The checker passes every row with both changes:
  - the pallets set 0.10 m further out;
  - the module_take retreat set 60° up instead of 45°.
- **The recommended placement on the bed.** Pallet 1 is boxed in:
  - moving it 20 mm out loses its last slot (10 mm short);
  - leaving it where it is gives 0.036 m to the platform's end sill.
  - The 60° retreat passes there too.
- **Torque at L's take poses lowered to the bed** (static, as a share of the model's peak):

| pose | j2 stand → bed | j3 stand → bed | j5 stand → bed |
|---|---|---|---|
| step 20 (frame 1 takes, then holds 1) | 0.387 → 0.592 | 0.225 → 0.123 | 0.378 → 0.415 |
| step 41 (frame 2 takes, holding 2) | 0.440 → 0.639 | 0.278 → 0.157 | 0.475 → 0.534 |

  On the bed, A2 tilts out from −69° to −35°. That puts more load on j2 and less on j3, the
  joint where L's step-41 excess sits.
- **Seconds.** All on seed 1:

| case | figure | against |
|---|---|---|
| L's placement on the bed, one bay of 9 | +3.81 s | L |
| recommended placement on the bed, one bay of 9 | +6.20 s | the same placement on stands |
| recommended placement on the bed, the mix | **18.371 s a module** | +0.504 against L; +0.889 against the same placement on stands |

## R2: the swing, and what a better placement gives

**L's committed plans** (3 bays of 9 and 3 of 8, 28 stops):

- A pair stop lasts 29.19 s. 14.23 s of it is swinging between the pallets and the bay:

| move | seconds | A1 travel |
|---|---|---|
| back to the wait pose, empty | 4.74 | 240° |
| to the first take | 0.87 | — |
| swing between the takes, one module held | 5.40 | 125° net |
| to the set, the pair held | 4.09 | 113° |

- **Why 480°.** The wait pose and pallet 0 are at A1 150°, pallet 1 at 29°, the set at −90°.
  A1's ±185° range keeps the arm from crossing behind itself, so every stop travels the span
  twice.
- **The A1 model.** A take's A1 is the bearing of its wrist centre, which sits 0.530 m in front
  of the glass. The model reproduces all 51 planned takes within 0.002°.

**The search** (`free_search`, `pair_search`, on a 0.05 m / 5° grid):

- Rule 1: each deck stays ≥ 0.050 m (C16) from both platforms and both lanes. The bays_out lane
  is taken as ±1.4 m beyond the −Y end.
- Rule 2: the decks stay ≥ 0.050 m from each other.
- Rule 3: the forklift has a clear 3.0 m strip behind each stack (ours), away from the cell.
- Rule 4: each take's wrist radius is between 1.20 and 2.45 m (ours).
- Turning the pair of pallets rigidly about the arm gains almost nothing: at most 33° of travel.
  Pallet 1 hits the platform's −Y end first.

| | pallet 0 (frame 1, taken first) | pallet 1 (frame 2) |
|---|---|---|
| L | (−4.05, −0.212), yaw 90; A1 150..125 | (−4.05, −2.712), yaw 90; A1 29..54 |
| **recommended** | **(−4.55, −2.05), yaw 90**: −X side, 0.62 m toward −Y of the arm; A1 63..75 | **(−2.70, −3.85), yaw 180**: beyond platform a's −Y end, glass toward +Y; A1 16..9 |

**Seconds a module over the mix:**

| measure | value | inputs that are ours |
|---|---|---|
| A1 a pair stop, plan window (slots 0–13) | 468 → 312° | none (geometry) |
| A1 a pair stop, a pallet's life (slots 0–35) | 452 → 319° | none |
| **upper bound** (all swing time linear in A1; a rest-to-rest move's time is concave in its length) | **2.71** | none; cap 7.6 s a stop (rail chain + index, 21.6 s) |
| paper estimate, time ∝ √A1 | 1.53 | the scaling law |
| **best estimate, planner** (3 bays a type, two seeds) | **−0.385 (seed 1), −0.574 (seed 2); about −0.48** | wait pose over the new pallet 0 `[62, −65, 155, −31, −67, 283]` (ours); `probe.patch`; take height 0.752 m (L's) |

- **Seed noise.** L itself replans at 18.104 s a module with seed 2, against 17.866 committed: a
  spread of ±0.24 s. The saving holds on both seeds.
- **The probes are verified plans.**
  - Least clearance: 0.0530 m (seed 1), 0.0530–0.0531 m (seed 2), against 0.050.
  - `torque_steps` of placed bay 0: the module arm's worst inverse dynamics is 0.870 (j2, step
    20; gate 0.88).

**The probe, step by step:**

1. `write_probes(DIR)` writes the probe layouts. They are L's, with:
   - the pallets and their ports placed as recommended;
   - the module arm's wait pose moved;
   - for the `_bed` variants, decks at 0.14 m and a 60° retreat.
2. Apply `probe.patch` to `layout/layout_check.cc`. It turns a world-frame `module_take`
   approach or retreat by the pallet's yaw. L's legs are written for yaw 90; without the patch,
   pallet 1 at yaw 180 drags its module through the stack.
3. Build, then run `check_layout` and `plan_layout <name> --threads 4 --seed N` from the runfiles
   with `LAYOUT_DIR=DIR`. A probe plan takes about 5 min and 3.2 GB.

## R3: the recommendation for the next line run

**1. Place the pallets as in the table above, and keep the take height at 0.752 m.**

- Pallet 0 goes at (−4.55, −2.05), yaw 90; pallet 1 at (−2.70, −3.85), yaw 180.
- Move the module arm's wait pose to `[62, −65, 155, −31, −67, 283]`.
- Move each pallet's port to its deck, as `probe_layout()` does: the ports' frames on the
  outline, the zones being the deck plus 0.31 m behind it.

**2. Replace the four Uline H-2508 stands with four Little Giant SPS-4048-AH-LR**, set at 30 in.

- Change the two dock rows in `rows.csv`: 2 × 55.8 kg, published, URL above.
- **Expected: −230.4 kg** (453.6 → 223.2). The fabricated dock gives −272.7 kg but is derived.
- **Expected: −0.48 s a module** (−0.39 to −0.57 over two seeds; paper bound −2.71).

**3. Before the run adopts it:**

- **Planner.**
  - Land a pallet-frame take leg, as `probe.patch` does, with a test.
  - Replan both types; three seeds are worth it, given ±0.24 s of seed noise.
  - Re-check C16's work clearance with `score_layout`, which the probes did not run.
- **Physics: re-run run 369's method on the new plan.**
  - The step-41 off-axis hold still exists: frame 1's module sits 0.572 m off the axis while
    frame 2 takes.
  - At the new second take, the static load on j3 rises from 0.233 to 0.273 of peak (+0.040).
  - j3 carries L's +0.131 excess. The 0.86 limit may bind harder and take back part of the
    seconds.
- **Site.**
  - Pallet 1's forklift strip runs 0.089 m outside the bays_out lane's ±1.4 m. The forklift and
    the departing rover share the −Y end.
  - Pallet 1's deck is 0.089 m from platform a's end.
- **Do not set the pallets on the bed with L's seconds.** 0.08 s of margin cannot absorb
  +0.5–0.9 s a module.

## R4: lighter arms for the pair (catalogue, partial)

The load is 154.8 kg at 95.1 kg m² about the flange axis. The KR 210 R2700-2 is 1,077 kg, rated
210 kg and 105 kg m².

- **Yaskawa GP180** ([datasheet](https://a.storyblok.com/f/298593/x/8fe862fd5a/ds_gp180.pdf),
  [Yaskawa India](https://www.yaskawaindia.in/products-details.php?slug=gp180)): 1,020 kg, 180
  kg, reach 2,702 mm. Its T-axis allows 46.3 kg m², **less than half the pair's 95.1: it fails.**
- Not found within the budget: published A6 inertias for FANUC R-2000iC/165F–210F, Kawasaki
  BX200L and ABB IRB 6700. At 165–210 kg rated, their class's wrist inertia ratings sit well under
  95 kg m². The pair's inertia, not its mass, picks the arm.

## Tightest margins

| what | value | limit | belongs to |
|---|---|---|---|
| bed: pallet 1's last slot | reached; 20 mm further out is 10 mm short | reach | recommended placement on the bed |
| deck / forklift strip to the −Y platform end and the bays_out lane | 0.089 m | 0.050 m | recommended pallet 1 |
| mix seconds, L as committed | 17.866 s (0.134 under) | < 18.0 s | (L replans at 18.104 with seed 2) |
| step-41 j3 static | 0.273 of peak (L 0.233) | physics 0.86 rule | recommended second take |
| module arm inverse dynamics | 0.870 (j2) | 0.88 | placed bay 0 |
