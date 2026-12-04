# Transportable robot cells for tracker-bay assembly: a first study, run by an autonomous engineering organization

*Preprint, not peer reviewed. 2026-12-03. Figures are from the runs and commits of this
repository between 2026-11-19 and 2026-12-02, and each one names its source. The repository
was restructured around the rover cell after this report; every path it names is as of commit
[`e95c63d`](https://github.com/org-004/solar-bay-assembly/tree/e95c63d).*

## Abstract

We study how to lay out a robot cell that assembles one bay of a single-axis solar tracker
(a torque tube, ten rails and nine modules, fastened at 46 points) on a base that a truck
can carry: one 40 ft flat rack, or two 20 ft flat racks set side by side. The cells are
designed in simulation by an organization of AI agents. A person, the owner, sets ranked
measures and a few hard limits. A manager agent writes one-page tasks, and engineer agents
carry them out, each landing one verified commit. Over ten days the organization took the
following steps:

- It built a stand-in cell in physics that finds modules on a pallet from depth images and
  places all 240 modules of eight pallets within 3 mm.
- It rebuilt the cell on the real parts of a bay, with layouts written as data and checked
  by a program.
- It planned and verified every move of every arm over three bays back to back.

On the 40 ft base the planned cycle time fell from 622.31 s to 375.27 s per bay (−40%)
across thirteen versions in four days. The 40 ft line's dedicated runs cost about $222 of
inference at list prices. The second form, two 20 ft racks, reused the same tooling: its
first planned cycle came one day after its layout form existed, and it improved from
969.67 s to 717.37 s (−26%) in a day.

The figures are kinematic plans on assumed speeds and process times, not measurements.
About 64% of the chosen 40 ft bay's time has been run in physics, and nothing has been
built. Progress on the 40 ft cell then stopped: we describe that plateau and what we
think caused it.

## 1. Why this problem

**The buildout is large and the queue is longer.**

- The world added about 605 GW of PV in 2025 [1].
- The IEA expects about 3.6 TW more from 2026 to 2031, about 2 TW of it utility-scale [2].
- In the United States, developers planned a record 43.4 GW of utility-scale solar for
  2026 [3], while about 773 GW of solar waited in interconnection queues at the end of
  2025 [4].
- Nearly all of it is built on single-axis trackers: 99% of new US utility-scale projects
  in 2024 [5].

**Installation is still mostly hands.** In NREL's utility-scale cost model, direct
installation labour for all civil and electrical work is about 0.7 hours per square metre
of module, roughly 1.4 labour-hours per module [6]. Hiring is a standing problem: in 2024, 86% of US solar employers found it
difficult, 26% "very difficult" [7].

Automation is arriving in two forms:

- **In-field robots** that place modules on trackers already standing:
  - AES's Maximo placed 100 MW at one project with four robots in parallel [8];
  - Rosendin's robots set 350–400 modules a shift with a two-person crew [9];
  - Cosmic Robotics is another [10].
- **On-site factories** that pre-assemble sections and carry them to the row:
  - Terabase's Terafab mounts modules on torque tubes on a line beside the site, at a
    claimed two minutes a cycle [11];
  - Charge Robotics ships a portable factory that builds finished bays of about 40 ft and
    places them with a robotic vehicle [12].

Our cell is of the second kind and closest to Charge Robotics'. We know of no published
layout study or cycle-time breakdown for any of them, which is part of why we wrote this
one.

**High mix.** Tracker supply is spread across makers. In 2024's record 111 GWdc of
shipments the leader held 26% [13]. The makers differ in the parts a cell must handle:

- **Tubes:** round, square or octagonal [14].
- **Terrain:** terrain-following rows change angle from pile to pile [15].
- **Modules:**
  - large-format sizes were only agreed in 2023 [16];
  - First Solar's thin-film module is frameless and fixed to a steel rail [16].
- **Site and project:** row length [17] and pile types [18] are set per project.

A cell that serves this market sees many variants and comparatively few bays of each.

**Tolerances are coarse in the field.** One recent permit drawing allows piles ±1 inch
north–south against their neighbours, ±3 inches east–west, and ±5° of twist [19]. Module
dimensions are held to about ±2 mm [20]. Parts arrive on standard pallets, for example 36
large-format modules to a pallet and 720 to a 40 ft high-cube container [21]. They are
set down by forklift.

Three things shaped how we framed the problem.

**The field is not a factory.** An indoor assembly cell relies on fixtures and tight
tolerances: parts arrive where the drawing says, to a fraction of a millimetre. A cell set
up beside a solar site gets parts off pallets that a forklift set down on gravel, on a
base that a truck has just levelled by eye. So the robots have to sense where each part
actually is, every time, and the joints have to be simple enough to close despite the
error that remains. Our first cell (Section 3.1) was built to test exactly that.

**The cell has to fit the logistics that already exist.** Construction already runs on
pallets, semi-trailers, shipping containers, flat racks and forklifts. A cell that arrives
as one 40 ft flat rack, or two 20 ft ones, can be moved like any other load and needs no
building. It takes its parts in the packaging they already ship in. Every layout here is
checked against the flat rack's transport limit of 13,608 kg (30,000 lb). The aim is a
technology that complements the construction stack people already have, not one that
replaces it.

**High mix, modest volume.** Trackers differ by maker, tube shape and module format, and
sites differ in what they allow. A cell for this work has to be cheap to *re-lay-out*, not
just fast once laid out. That is why we treated the layout itself as the thing to search
over, and why most of what we built is tooling that makes a new layout cheap to check,
plan and score.

## 2. The problem as posed, and the assumptions

### 2.1 The bay

The bay follows Nextracker's NX Horizon with one module in portrait. We chose it because
it is the most shipped tracker, its torque tube is round, and enough of its hardware is
public to model it (`docs/bay-hardware.md`, run 007). One section is 10.616 m of
galvanized round tube carrying ten rails and nine modules. Each rail is strap-bolted to
the tube, and each module is located, pinned and swaged at four holes (v06, run 011).
Every figure in the hardware model is marked as one of three kinds:

- *published*: taken from a datasheet, manual or standard;
- *derived*: computed from published figures;
- *ours*: chosen by us where nothing was published.

### 2.2 What was measured, and in what order

The owner ranked the measures (`docs/scorecard.md`) and asked that a working system come
before refinement:

| Rank | Measures |
|---|---|
| P0 | cycle time per bay, expected failures per bay, the share of the bay checked in physics |
| P1 | part count, arms, driven axes, placement error |
| P2 | mass in transit, the error of the infed parts that the cell tolerates |

Each figure carries how it is known:

- *measured*: a run in physics produced it.
- *planned*: it comes from a committed, verified motion plan.
- *counted*: it comes from the layout by a written rule.
- *modelled*: it comes from a model over counted operations.
- *none*: it is not known.

### 2.3 Loose constraints, on purpose

Beyond the transport limit, very little was fixed at the start. The owner set four things:

- the 13,608 kg transport limit per base;
- a least clearance of 15 mm between moving things;
- in the first cell, up to three pin arms;
- from 2026-11-26, that every arm be a KUKA.

Everything else came from the organization: arm models, tracks, tool changes, process
times, approach speeds, the stations that feed parts in and take bays out. Each such value
was written as an assumption ("ours") beside the figure it fed.

In hindsight this looseness was a benefit. No task waited for a specification that nobody
could yet write. Each assumption was visible and cheap to revisit. The ranking of measures
was enough to decide between two layouts without a meeting. The cost is equally clear:
much of what the cycle times rest on is our own guesswork (Section 6).

## 3. Method

### 3.1 First, a cell in physics that senses

Before the real bay, a stand-in cell in MuJoCo tested the sensing premise. One KUKA KR 210
with a suction tool picks modules from a tilted pallet of 30 and sets them on a tube
stepped along by a conveyor. The cell went through four versions:

| Version | What changed | Why |
|---|---|---|
| v01 | A scripted cycle that assumes the pallet is where the drawing says. | To have a whole scored cycle in physics before adding perception. |
| v02 | One depth picture per pick. A finder fits the glass plane and the module's outline, and the pick is built from what it finds. | The blind script failed on every pallet set down 30 mm and 3° off. |
| v03 | A second, upward-looking camera checks the held module and corrects the set-down. | A camera calibration error is frozen in at the grip and goes straight into the placement. |
| v04 | A *gate*: eight whole pallets (240 modules) with noisy depth images and both cameras' calibrations off by 1 mm and 0.05°. The gate fails if any module lands more than 3 mm or 0.15° from its slot. | Whole pallets in tolerance became a condition of every later change. |

Over 100 pictures of pallets set down up to 30 mm and 3° off, the found pose was never more than
0.8 mm or 0.03° from the truth (`docs/stand-in-cell.md`). The stand-in cell's measured
placement error is 1.95 mm, at 23.90 s per module (v04).

![The pallet camera's depth image with noise, and the glass points fitted to their plane](img/pallet_depth.png)

*Figure 1. Finding the front module through depth noise (2.2 mm rms off the plane).*

![v04: whole pallets placed within tolerance in physics](img/v04.gif)

*Figure 2. The stand-in cell placing a pallet under the gate's conditions (v04).*

This cell is not the real bay: a square tube, ten slots, a grip that never slips and a
rigid module. Its lesson carried over anyway. Sensing plus a check after pickup turned an
open-loop failure into a cycle that tolerates centimetre-scale set-down error.

### 3.2 Layouts as data, and one pipeline for every layout

For the real bay we stopped hand-building cells and made the layout a JSON file
(ADR 0009). A layout names a few things: the base, the arms and their tracks, the tools,
the stations, the ports where parts come in and bays go out, the order of work, and
optional schedule fields. Every layout then goes through the same pipeline:

1. **Check** (`check_layout`). Transport mass and footprint, reach, clearance at every
   pose, load, the ways in and out, ports and approaches, and, for two racks, the gap
   between them.
2. **Plan** (`plan_layout`). Every move of every arm is planned free of collision. The
   arms are scheduled on one clock over three bays back to back, and the result is
   verified by an independent check of the whole timed schedule. The verified plan is
   committed, and a test replays it.
3. **Score** (`score_layout`). Every measure, with how it is known.
4. **Register** (`tools/evolution/add.sh`). Each version is recorded with what changed
   and why, its recording, its status (*chosen*, *superseded*, or *candidate*: built and
   scored but not adopted), and the version it was weighed against. The pages and charts
   are written from this registry, never by hand.
5. **Physics** (`run_physics`). Steps of the committed plan are replayed on the arm's
   servos with its real payload. The share of the bay that passes is the
   `physics_share` measure.

The pipeline is what let the organization work on more than one front. A new idea is a
new layout file plus, at most, one new opt-in field in the planner. Old layouts plan
byte-identically, so every version stays reproducible.

### 3.3 The organization

The work was done by an organization of Claude agents, with a person setting direction.
The owner writes the directives (ranked measures, constraints, budget shares) and, now and
then, a decision such as "every arm is KUKA". A manager agent keeps the plan, reads each
result and writes the next task as one page: what is wanted, why, how each requirement is
checked, and caps on cost and hours. Engineer agents (Claude Code sessions) each work
alone in a fresh container with no one to ask. Each one lands a single squashed commit on
`main` after its own checks, or reports a negative result and lands nothing.

The rules that mattered most:

- A figure comes from a run.
- Every result carries its tightest margins.
- A task names a stop condition, so that a branch that does not pay is closed cheaply.

## 4. Results

### 4.1 One 40 ft flat rack

The first checked layout (v06, run 011) put the bay in a 40 ft container with both long
sides open. It used one KR 210 on a track for rails and modules, and one UR10e for the
holes. Its time was only modelled: 628.50 s for one bay. The cell then moved onto a 40 ft
flat rack, and the owner allowed up to three pin arms. One, two and three pin arms were
planned whole (v07–v09), and three gave the shortest bay. From there the planned cycle
time moved as follows:

| Version | Cycle (s per bay) | Change | Lever | Runs |
|---|---:|---:|---|---|
| v09 | 622.31 | | three UR10e pin arms, whole bay planned | 012, 021 |
| v10 | 554.55 | −67.76 | order of work: the best of 23 orders planned in full | 018 |
| v15 | 612.40 | +57.85 | **owner's rule: all KUKA**, three KR 20 pin arms on one shared beam | 031–037 |
| v16 | 572.56 | −39.84 | faster retreats into free air (found on the two-rack cell) | 036, 040 |
| v17 | 527.64 | −44.92 | modules in turns of the pin arms; each move the quickest of 8 paths | 041–043 |
| v18 | 498.55 | −29.09 | three modules to each pin arm | 044, 046 |
| v19 | 502.13 | +3.58 | timed so that no move needs more than 0.90 of a motor's torque (found in physics) | 045, 047, 048 |
| v20 | 496.16 | −5.96 | the bay goes out as soon as it is clear | 050, 052 |
| v21 | 470.68 | −25.48 | an infeed unit: the next tube comes in over the outgoing bay | 053, 054 |
| v22 | 418.31 | −52.37 | a ten-rail magazine on the gripper: one trip for all rails | 055–057 |
| v23 | 397.86 | −20.45 | the magazine is refilled while the tube comes in and the last bay is finished | 059, 061, 063 |
| v24 | 387.23 | −10.63 | pallet 0.23 m along its port zone (most of the gain was the planner's draw) | 066, 068 |
| v25 | **375.27** | −11.96 | swages lent between pin arms early in their order; schedule checked every 0.01 s | 070–077 |

Cycle time is the average bay of three planned back to back (`docs/scorecard.md`).

![Cycle time of each version on the 40 ft base](img/one-40ft-flat-rack-cycle.svg)

*Figure 3. Planned cycle time of each 40 ft version. A lighter marker is a candidate that
was not chosen; v06 is one bay, modelled.*

![v25: three bays planned on one 40 ft flat rack](img/v25.gif)

*Figure 4. The chosen cell, v25: one KR 210 module arm on a track and three KR 20 pin
arms on a shared beam. The recording is a playback of the committed plan.*

The chosen cell, v25, scores as follows:

| Measure | Value | How known |
|---|---|---|
| Cycle time | 375.27 s per bay | planned |
| One bay alone | 401.85 s | planned |
| Expected failures per bay | 0.373 | modelled on our own rates |
| Arms / parts | 4 / 39 | counted |
| Mass in transit | 4,144.2 kg of the base's 13,608 kg | counted |
| Physics share | 0.636 | measured: every module take and set, and the rail sets, in physics |

Its tightest margins are 0.016 m of clearance against the 15 mm limit, checked at 0.001 s,
and 1.94 s on the second-longest chain.

### 4.2 Two 20 ft flat racks side by side

The second form stands two 20 ft racks about 25 mm apart. Each rack has its own transport
limit, and arms may reach across the gap. A tube of 30 ft or more does not fit whole, so
it is worked in three stages and moved between them by infeed and outfeed units.

This form needed three things the 40 ft cell did not have:

- a reader for two racks;
- stages for the tube;
- checks at the ends of the racks' placement tolerance.

All three were added to the same checker and planner (runs 020 and 022). The first
three-bay plan followed on 2026-11-27, and four versions came the same day:

| Version | Cycle (s per bay) | Change | Lever |
|---|---:|---:|---|
| v11 | 969.67 | | first plan: one module arm, two pin arms, one bolt arm |
| v12 | 819.11 | −150.56 | holes shared between the pin arms by whole modules (20/16, was 8/28); one posture per module |
| v13 | 748.38 | −70.73 | an order of work, as on the 40 ft cell |
| v14 | 717.37 | −31.01 | faster retreats into free air |

![Cycle time of each version on two 20 ft flat racks](img/two-20ft-flat-racks-cycle.svg)

*Figure 5. Planned cycle time of each two-rack version. All four are candidates: none
beat the 40 ft cell of the day.*

![The two-rack cell with two pin arms, finished bay at the last stage](img/two_flat_racks_2_pin_arms.png)

*Figure 6. The two-rack cell (v11's layout). The tube is worked in three stages, so every
bay pays two 30 s transfers that the 40 ft cell does not.*

![v14 completing a module: module 0 taken, set, pinned and swaged](img/two_racks_module.gif)

*Figure 7. v14, the fastest two-rack version, completing one module: bay 0 from 100 s to
186 s of its committed plan, played 4 times faster. The module arm takes module 0 at
105.5 s and sets it by 125.5 s; pin arm A locates and pins its four holes (133.0 to
161.0 s) and swages them (to 184.6 s), while the module arm goes on to set modules 1 and 2.
Rendered from `plans/two_flat_racks_2_pin_arms_balanced_ordered_fast_retreat.json` at
`e59d17b` with `tools/video/play_gif.sh`.*

The two-rack cell never became the chosen direction. At v14 it was still 1.29 times the
40 ft cell of the time (v10, 554.55 s). The 40 ft levers were cheaper, so the slots went
there. That was a budget decision, not a dead end. A layout for the next two-rack lever,
faster paths for pin arm B, was built (run 038) but never planned over three bays.

### 4.3 Shared tooling, two fronts

The point we most want to make is how little each front cost once the pipeline existed,
and how levers moved between fronts:

- **Faster retreats** were found on the two-rack cell (run 036) and gave the 40 ft cell
  its v16 (−39.84 s).
- **Searching the order of work** was found on the 40 ft cell (v10) and gave the two-rack
  cell its v13 (−70.73 s).
- **One posture per module** for a pin arm was found on the two-rack cell (run 029). It
  became a checker report used by every later layout (run 039).
- **The critical-path print** (run 055) was built to explain the 40 ft bay. It ranked the
  rail magazine as the first design lever, and the magazine became the largest single
  step (v22, −52.37 s).

## 5. What the organization found on its own

The owner's interventions are named above: up to three pin arms, all KUKA. Every other
step in the tables was proposed by the organization, from reading the previous plan's
critical chain. A few stand out.

- **The order of work is a design variable.** v10 has no new part, arm, speed or margin,
  only a different order: modules in the order 0, 1, 4, 2, 5, 7, 6, 3, 8, each taken as
  soon as its own rails are bolted. That alone removed 67.76 s.
- **Overlap at the boundaries of a bay.** v20, v21 and v23 together removed 51.89 s by
  letting the next bay start before the last one has left. The bay goes out once it is
  clear, not when every arm is free. The next tube comes in over the outgoing bay. The
  module arm refills its rails while the pin arms finish.
- **Carry more per trip.** The rail magazine (v22) replaced ten round trips with one.
  It cost one part.
- **Physics caught an optimistic plan.** v18's plan asked up to 1.25 times the module
  arm's joint-1 torque limit. In physics that joint saturated. The fix (v19) slows only
  the moves that need it, and cost 3.58 s per bay. A regression the organization chose
  over an infeasible plan.

## 6. Limitations

We want to be plain about what these numbers are.

- **Planned, not measured.** Every cycle time of the 40 ft and two-rack cells comes from a
  kinematic plan on our assumed speeds, accelerations and process times: how long a pin
  takes to locate, how long a swage takes. They are what a verified schedule says, not
  what a machine did.
- **Physics covers part of the bay.** v25's physics share is 0.636: the module arm's
  takes and sets and the rail sets run on servos with their payloads. The pin arms'
  work, the swaging, the infeed unit's carriage and the magazine's indexing are not
  simulated.
- **Our own failure rates.** Expected failures per bay (0.373) is a count of operations
  times rates that are 100% "ours" (`scores/rates.json`).
- **No sensing in the real-bay cells.** The perception result is from the stand-in cell.
  The 40 ft and two-rack cells assume their parts arrive where the layout says, so their
  placement error and tolerated input error are "none".
- **A kind simulation.** Grips do not slip, modules are rigid, and cameras and motors have
  estimated noise.
- **Margins we would now reject.** v25's least clearance is 16 mm (an arm to a holder
  stand) and 18.8 mm arm to arm, against the 15 mm rule of the time. The organization has since set 50 mm for anything in transit, and
  v25 would not pass it.
- **Not yet counted.** No equipment cost model, no hardware, and three bays rather than a
  shift.

## 7. The plateau, and why we think it happened

After v22 the steps shrank, from −52.37 s to −20.45, −10.63 and −11.96 s. Then they
stopped. From v23 on, eight of the 40 ft runs aimed at the cycle closed partial or
negative (064, 065, 067, 070, 072, 073, 080, 082). Several of those fed the next version
in part, but after v25 nothing landed.

Run 080 screened four data-only candidates. Two could not be scheduled, and the best that
verified was 16.06 s *slower*. Run 082 showed that its remaining idea could recover at
most 0.75 s of a 12.5 s wait. We think four causes combined.

1. **A serial bottleneck that no reordering removes.** In every bay of v25 the critical
   chain is the same: the module arm sets ten rails and nine modules one after another,
   then one pin arm works the last module's four holes (57.0 s) before release (run 080).
   Reordering, lending and overlapping had already taken what could be taken around that
   chain. What remains needs a change of structure, such as a second module arm or a
   different joint. None of the tasks offered one.
2. **Local search on a fixed topology.** Nearly every task after v15 changed one field
   of the same layout: the same four arms, tracks and stations. The all-KUKA rule removed
   options, the shared beam put three pin arms in each other's way, and we kept climbing
   the same hill. Run 082's finding is the shared beam showing itself: one pin arm's
   approach would pass up to 0.155 m into its neighbour's base.
3. **Gains smaller than the planner's noise.** The planner is randomized. The same v25
   layout plans 375.27, 376.29 and 378.68 s from three seeds. Most of v24's 10.63 s gain
   was the planner's draw, not the pallet move it was credited to. Once a lever is worth
   less than the seed spread, a single-seed comparison cannot tell it from luck. We
   started reporting seed means, but late.
4. **No floor to aim at.** We never derived a lower bound for the 40 ft cell. Without
   one we could not tell whether 375 s was 5% or 40% above what this layout could reach,
   so we kept spending on small levers. The organization's later work starts with a
   derived bound for exactly this reason.

## 8. Failures of the organization

Some costs were the organization's own:

- **Large tasks early.** The first real-bay tasks were multi-part runs on the most
  expensive model. Run 012 (the first whole bay planned) cost $108.42, and the first
  attempt at the design principles (013-r1) failed after $33.06 and landed nothing. Once tasks became one question each, the median 40 ft run cost $3.88.
- **A verifier that sampled too coarsely.** The chosen v24 plan dipped to 11.4 mm, under
  the 15 mm limit, in two passes of about 11 ms each. The verifier's 0.05 s samples missed
  both (run 076). Planning and checking at 0.01 s fixed it for +0.08 s per bay.
- **Planner faults caught late.** Lending swages between pin arms exposed a scheduler
  fault three runs in a row: a move planned through another arm. The verifier always
  caught it, so no bad plan was committed, but three runs paid for the same fault before
  run 075 found its cause.
- **Idle infrastructure.** A container stalled at its memory limit, and a run's time cap
  fired 8 h late. Later the organization slept 3 days and 16 h (2026-11-28 to 12-02) with
  nothing running, because the process that wakes it was down. None of this cost tokens,
  but it cost days.

## 9. Cost

The organization is metered per run, in API-equivalent dollars at list prices. Engineer
runs from 2026-11-23 to 2026-12-02 spent:

| Work | Runs | Spend |
|---|---:|---:|
| Stand-in cell tooling (OMPL comparison, rendering) | 3 | $90.72 |
| Shared tooling (bay model, layout format, checker, planner, scorecard, registry, repository health) | 18 | $472.52 |
| 40 ft flat rack | 42 | $221.51 |
| Two 20 ft flat racks | 12 | $150.74 |
| **Cell work in total** | **75** | **$935.49** |

These figures leave things out. The stand-in cell's v01–v04 came before the ledger, and
their cost is not recorded. The manager's own sessions are not apportioned to this work.
Runs on the organization's own infrastructure ($134.49 over the same days) are excluded.

The shape matters more than the total. About half the spend built shared tooling once.
After that, the 40 ft cell went from v15 to v25 (612.40 to 375.27 s, −39%) for $171.34
of runs over about 44 hours. That is roughly $0.72 per second of cycle time removed, with
a median run of $3.88. For a sense of scale, the account's weekly limit is worth about
$2,111 at the same prices (the organization's own calibration). All of this cell work
fits in less than half of one week.

## 10. Outlook

What we take from this first pass:

- **The pipeline is the asset.** Layouts as data, one checker, one planner and verifier,
  one scorecard, and a registry that writes its own history. These made a second base
  cheap. They should make a third tracker, a different tube shape or a site rule cheap
  too: the high-mix problem from Section 1.
- **Sense, don't fixture.** The one place we put real sensing in, the stand-in cell, is
  where the result is closest to measured. The real-bay cells need it next.
- **Bounds before levers.** A floor tells you when to stop polishing and change the
  structure instead.
- **Small, cheap, checkable steps work.** With loose constraints and assumptions written
  down, a handful of dollars a step bought a 40% shorter planned bay in four days. The
  same speed also made it easy to keep climbing a hill that had already flattened. Both
  lessons are worth keeping.

## References

Read 2026-12-03. Company figures are the companies' own claims.

1. pv magazine, "The world added 605 GW of new PV capacity in 2025, says IEA", 2026-04-21. https://www.pv-magazine.com/2026/04/21/the-world-added-605-gw-of-new-pv-capacity-in-2025-says-iea/
2. IEA, *Renewables 2026*, renewable electricity. https://www.iea.org/reports/renewables-2026/renewable-electricity
3. US EIA, Today in Energy, February 2026. https://www.eia.gov/todayinenergy/detail.php?id=67205
4. LBNL, *Queued Up: 2026 Edition*. https://emp.lbl.gov/publications/queued-2026-edition-characteristics
5. LBNL, *Utility-Scale Solar, 2025 Data Update*. https://emp.lbl.gov/publications/us-utility-scale-solar-2025-data
6. NREL, *U.S. Solar Photovoltaic System and Energy Storage Cost Benchmarks, Q1 2022* (the per-module figure is our arithmetic from its inputs). https://docs.nlr.gov/docs/fy22osti/83586.pdf
7. IREC, *National Solar Jobs Census* (15th edition, data for 2024). https://irecusa.org/census-workforce-development/
8. Solar Power World, "Robots install 100 MW of solar panels on 1-GW AES project", 2026-03. https://www.solarpowerworldonline.com/2026/03/robots-install-100-mw-of-solar-panels-on-1-gw-aes-project/
9. Construction Dive, on Rosendin's robotic installers in Texas, 2025. https://www.constructiondive.com/news/rosendin-robotic-solar-panel-installers-texas/745226/
10. TechCrunch, on Cosmic Robotics, 2025-04-16. https://techcrunch.com/2025/04/16/cosmic-robotics-is-building-robots-to-speed-solar-power-deployments-for-data-centers
11. pv magazine USA, on Terabase's platform at a 457 MW Texas project, 2026-11-12. https://pv-magazine-usa.com/2026/11/12/spanish-ipp-deploys-automated-solar-installation-platform-at-457-mw-texas-project/
12. MIT News, "Charge Robotics makes solar projects cheaper and faster with portable factories", 2025-03-12. https://news.mit.edu/2025/charge-robotics-makes-solar-projects-cheaper-faster-portable-factories-0312
13. Wood Mackenzie, global PV tracker market 2024. https://www.woodmac.com/press-releases/the-global-pv-tracker-market-saw-its-strongest-year-ever-in-2024-with-shipments-increasing-20-to-a-record-111-gwdc/
14. PV Hardware, on octagonal torque tubes. https://pvhardware.com/en/real-stories/the-physics-of-savings-why-octagonal-torque-tubes-win-in-utility-scale-solar/ ; and `docs/bay-hardware.md` of this repository.
15. PV Tech, on Nextracker's NX Horizon-XTR. https://www.pv-tech.org/terrain-following-tracker-nextrackers-revolutionary-nx-horizon-xtr-is-key-to-unlocking-challenging-sites
16. Trina Solar, module dimension standardization, 2023; First Solar Series 7 datasheet. https://www.trinasolar.com/us/resources/newsroom/TrinaSolar-takes-lead-standardization-initiative-unify-module-dimensions/ ; https://firstsolar.com/-/media/First-Solar/Technical-Documents/Series-7/Series-7-TR1-Datasheet.ashx
17. Nextracker NX Horizon datasheet, as filed with a town's solar application. https://townofmarlboroughny.gov/DocumentCenter/View/3387/Independent-Solar-Exhibit-N
18. A sample pile-installation scope of work for a Nextracker project (labelled a sample). https://www.communityenergyinc.com/wp-content/uploads/Item-3-Pile-Installation.pdf
19. Racking and foundation drawings filed with the Connecticut Siting Council, 2025 (read from a search excerpt). https://portal.ct.gov/-/media/csc/1_dockets-medialibrary/1_media_do500_600/do525/applicantsubmissions/dandmplan/condition-2e-2025-03-04-12588-stonington-jeremy-hill---racking-foundation-ifp-reva.pdf
20. Jinko Solar, EAGLE G6R datasheet. https://jinkosolar.us/wp-content/uploads/2023/08/EAGLE-G6R-JKM420-440N-54HL4-B-F4-US-1.pdf
21. Jinko Solar, JKM610-635N-66HL4M datasheet. https://www.jinkosolar.com/uploads/JKM610-635N-66HL4M-(V)-F2-EN.pdf

## Appendix: where everything is

As of commit [`e95c63d`](https://github.com/org-004/solar-bay-assembly/tree/e95c63d), the
last commit before the restructuring:

| What | Where |
|---|---|
| Every version, what changed and why | `versions/versions.json`; pages in `docs/directions/` |
| The measures and how each is known | `docs/scorecard.md` |
| Layouts and committed plans | `layouts/*.json`, `plans/*.json`; replay with `bazel run --config=opt //:plan_layout -- <name>` |
| The bay's hardware and its sources | `docs/bay-hardware.md` |
| The 40 ft cell's design and margins | `docs/flat-rack-cell.md`, `docs/flat-rack-physics.md` |
| The two-rack cell | `docs/two-flat-racks-cell.md`, `docs/two-flat-racks-balanced.md` |
| The stand-in cell and its gate | `docs/stand-in-cell.md`, `docs/gate.md` |
| Decisions | `docs/adr/` |
