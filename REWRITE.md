# solar-bay-assembly written-text rewrite: owner's notes (chat 2026-12-03)

_Working notes for the lift-and-shift on branch `rewrite/structure`. Deleted before the branch lands on `main`._

Collected from the owner, one by one, before any change. The plan is drafted from these at the
end and goes to the owner for approval. Nothing is edited until then.

## Notes (as given)

1. ADRs are weirdly structured. Drop the half of ADR 0001 that says an accepted record is
   superseded, not edited. Project goal: reduce context costs; extra rules for agents to track
   are unnecessary.
   - Found: the rule appears in 0001 (title + "An accepted record is not edited..."),
     docs/adr/README.md (intro, "The form", status values incl. "superseded by" /
     "amended by"), AGENTS.md "Rules" ("comes with a new record that supersedes it, in the
     same commit"). measure.py checks "superseded by NNNN" citations resolve. Live cases:
     0025 superseded by 0027; 0018 amended by 0026.

2. Yes: git keeps the history; records are edited in place, no superseding. The decision
   records are really long and the owner questions their value.
   GOVERNING PRINCIPLE (applies to the whole rewrite): a constraint lives, in order of
   preference, (a) as static analysis / tests, (b) as natural structure (file hierarchy, code
   modules, APIs), (c) last and fewest, as explicit instructions an agent has to track.

3. docs/architecture/ is a lot of text; owner doubts an agent gets more from it than they do.
   Evidence (transcripts of 145 runs, 001-151; a run counts if it Read or cat/sed/grep'd the
   file): AGENTS.md 94 runs; docs/architecture/baseline.txt 46 (measure.sh failures send them
   there: the check working); principles.md 12; architecture/README.md 10; backlog.md 7 (all
   013-036 but 1); research.md 2 and behavior.md 2 and dependencies.md 1 (013, their author,
   plus 055); any ADR: 013 (author), 017-019 (0009, 0023, 0024), 090/091/107 (wrote or
   read 0025-0027). No run after 108 opened any docs/architecture prose or any ADR.

4. Is the backlog valuable? Found: 40 items (B1-B40), 39 open, 1 done (B35); file untouched
   since 2026-11-26 (4 commits, all that day). Items are hand-written expansions of
   `measure.sh --list P<n>` departures, with line numbers and counts now a week stale; several
   target stand-in or flat-rack code. Opened by runs 013-036 only. Coupling: deps.json entries
   carry backlog ids, deps.py --strict-items and measure.py check 4 resolve B<n> against it,
   AGENTS.md "Rules" says to set an item done + update baseline.txt in the same commit.
   Removing it = small code change in tools/architecture (not docs only).

5. Principles, e.g. "dependencies point one way": isn't that enforced by Bazel already?
   Found: no. src/ + tests/ are one package (top BUILD.bazel, 126 cc rules, no visibility;
   ADR 0018 deferred packages until the stand-in cell goes). GCC, so no layering_check.
   Direction is held by tools/architecture/deps.py reading #include lines against deps.json
   (15 groups) — a check (tier a), so the rule is enforced; the prose (principles.md 3.3k
   words, P1-P11) is what's redundant. Program dirs are packages, but only interfaces/ and
   layout_gen/ set visibility. Moving P1 into Bazel = split src/ into packages per group with
   visibility (tier b): a real refactor (ADR 0018: ~463 include lines, every //: label in
   docs/CI), not part of a docs rewrite.

6. Agreed: principles.md goes; the checks stay; measure.sh's one-line description per
   principle is the only text left. Splitting src/ into Bazel packages with visibility is a
   possible follow-on code task, not part of this rewrite.

7. Too many code and target references in the docs; they are ephemeral.
   Found: ~3,100 references across the .md files (backticked paths, //:labels, symbols,
   file:line). Most: backlog.md 790, ompl-integration.md 262, behavior.md 183, AGENTS.md 151,
   principles.md 115, layout.md 111, ompl-comparison.md 107. measure.py check 5 exists to
   catch them rotting (every backticked path / link in docs/architecture, docs/adr, AGENTS.md,
   README.md must exist; file:LINE within range) -- a rule bought by the references.
   Proposed rule: prose names concepts, directories and the commands to run; code-level detail
   (which file, which function, why) lives in the code's own header comments, which AGENTS.md
   already says open each header. Keep the existence check for what remains (cheap, tier a).

8. AGENTS.md: even fewer references than note 7 proposed.
   THE ONE DECISION THE OWNER CARES ABOUT NOW: the repository's structure is self-explanatory,
   conventional, simple and flexible, and holds the information instead of prose wherever
   possible. (Answers the open ADR question: docs/adr/ goes; this is the one standing
   decision, stated once, briefly.)

9. Scope: EVERYTHING in this pass -- text and structure together (lift and shift), not staged.
   Done 16:05: `org drain` (nothing new starts; 142-r3, 146, 149, 152 stay queued) and
   `org loop pause`. Still running, to land before the shift: 141 (ETA 18:39), 145 (16:19),
   150 (19:07), 151 (17:48). Undo: `org undrain`, `org loop resume`.

10. Retire the old work: the stand-in cell, the 40 ft cell, the two-rack cell, their code,
    layouts, plans, scores, docs and probe tools. Keep `docs/report/initial-approach.md`: it
    is the record of that period; nothing else needs to stay. Rearchitect the repository
    around getting rover-based assembly to work.

### Map for note 10 (what the rover cell uses), at 40d500c

Method: the Bazel dependency closure (deps and data in every BUILD.bazel) from every rule in
`rover_cell/`, `layout_gen/`, `field_placement/`, `interfaces/`, `kpi/`, plus `//:check_layout`,
`plan_layout`, `score_layout`, `viewer_layout`, `run_physics`, `versions_test`.

- Top-level rules: 132; reached 30, not reached 102 (of which many are tests of kept code).
- src/ files: 153; in reached rules 93, not reached 60.
- Reached: arm arm_follower bay_hardware bay_model check_layout container flat_rack joint_move kpi_rover_cell_files layout layout_check layout_margins layout_model layout_plan layout_rail_magazine mj_handles path_timing physics_record physics_run plan_layout portable_random profile rrt run_physics score_layout scorecard suction versions_test viewer_layout viewer_lib
- Not reached (libraries and programs, i.e. retire candidates): the stand-in cell (cell,
  pick_place, trial_runner, gate, perception: camera_model, depth_camera, module_finder,
  plane_fit, rectangle_fit, point_generator, held_module_finder, check_rig, conveyor, pallet,
  score, cycle_check, ik, step_arm, torque_demand), the old planner (motion_planner, collision,
  rrt_worlds), OMPL (ompl, ompl_search; with it Boost leaves MODULE.bazel), the print_* and
  viewer_* programs, run_cell, run_gate, view_cell, gen_bay.
- Kept but carrying retired forms: `flat_rack`, `container`, `suction` (stand-in), `bay_model`,
  `layout_rail_magazine`; the layout format/checker/planner still hold the 40 ft and two-rack
  options (stages, gap rows, ports, borrowed swages...).
- 27 test files use retired layouts (`flat_rack_*`, `two_flat_racks_*`) as fixtures; 6 use rover
  layouts. Tests of kept code need re-fixturing on rover layouts.
- layouts/: 23 flat_rack, 7 two_flat_racks, 5 closed-container (above/below/beside), 8 rover.
- `layout_gen` benchmark `constraint-set/0` (`layout_gen/bench/sets`, witnesses) is the two-rack
  staging form; `constraint-set/1` (`sets_1`) is the rover lane. Run 151 is working on set 0.
- No Bazel on the desk machine (4 cores, 15 GB, 7 free).

11. Depth: (b) -- also strip the 40 ft and two-rack options out of the layout format, checker
    and planner, not only delete unreached code. Who: the manager does it itself, on this
    machine (Bazel to be installed here), not engineers. Open: constraint-set/0 (asked for the
    reasons for and against).

12. Retire `constraint-set/0`. Done on the desk (63cfc9b): objectives.md Program 2 P0 names
    `/1` only; `/0`'s last score 18/30 kept as a record; run 151 stopped before landing. So
    `layout_gen/constructive/` (the `/0` generator), `layout_gen/bench/sets/`, `witnesses.json`
    and the two-rack schema go in this pass.

13. Before the old cells go: a GIF of the 2x20 ft layout completing a module, in the report.
    Plan: render v14's committed plan (`two_flat_racks_2_pin_arms_balanced_ordered_fast_retreat`,
    the best two-rack version, 717.37 s) with `tools/video/play_gif.sh` at `main`, bay 0, plan time
    100-186 s: module 0 taken (105.5 s), set (114.2-125.5 s), pinned by pin arm A (133.0-161.0 s)
    and swaged (161.0-184.6 s); 4x speed, about 22 s, 720 px wide. Saved under `docs/report/img/`.
    Found with it: the report embeds six images that stage 1 would delete (`docs/img/pallet_depth.png`,
    `docs/evolution/v04.gif`, `v25.gif`, both direction cycle SVGs,
    `docs/img/two_flat_racks_2_pin_arms.png`). They move to `docs/report/img/` with the new GIF.

14. Why drop physics? Answer: the rover tip-over (side transfer tips on level ground under
    2 m/s^2) was a hand calculation, run 100's `tip_and_floor.py` (static moment ratio with
    dynamic loads, criterion 1.33), not MuJoCo. MuJoCo itself stays regardless: field_placement
    simulates the joint, latch and placement in it (runs 104+). The `[choose]` was only the
    `physics/` group: `run_physics`, which replays a cell's committed plan with the module arm
    on servos (torque, tracking, clearance in dynamics; caught v24's rail-9 dip and the torque
    limits of run 045). Never run on the rover cell (physics_share 0); records are v25's only.
    Decision: KEEP it. Stage 0 runs it on `rover_cell_v4`; its test is re-fixtured there. If it
    does not run on the rover cell, the code stays and a rover-cell task is noted.

15. Why remove the file-size check? Manager's reason was that it does not work as built: it
    counts files over the limit, so an already-long file grows freely. Since 2026-11-25
    `layout_check.cc` went 2,610 -> 3,193 lines and `layout_plan.cc` 1,462 -> 2,144 with the
    check green. But the goal (agents read whole files; context cost) argues for it.
    Decision: KEEP, as a real gate: every .cc <= 1,000 lines and header <= 600, except a
    listed file, whose ceiling is its length after stage 2 and only goes down; and every
    header opens with a comment saying what it is (the comment now carries what the docs did).
    Owner: the size limit is an explicit test that gates -- a Bazel test target
    (`//tools:file_size_test`) run by `bazel test //...`, so `check.sh` and CI fail on it.

16. Owner has no opinion on the remaining [choose] items; the manager chose:
    - Rover cell data under `rover_cell/` (`layouts/`, `plans/`, `scores/`, `physics/`,
      `versions.json`): the structure says whose it is. The programs already read the layout
      directory from `LAYOUT_DIR`; the default path changes in stage 3.
    - `docs/bay-hardware.md` becomes `bay/sources.md`, cut to the table of figures and their
      sources (67 links; which figures are published and which are ours). Not folded into the
      header: `bay_hardware.h` is already 976 lines and cites the page for every figure.
      The container and flat rack sections go.
    - Land as the stage commits, not squashed.

17. docs/directions/: four pages and four cycle charts, all written by `tools/evolution/pages.py`
    from `versions.json` (direction description and limits, then one section per version with
    its scorecard; nothing hand-written). The three retired pages go (the report keeps copies of
    the two charts it shows). The rover cell's page moves next to its data:
    `rover_cell/progress.md` and `rover_cell/cycle.svg`, still generated, still linked from the
    README's results. `docs/directions/` stops existing. `versions.json` keeps its `directions`
    list (one entry), so a second direction later needs no change to the tools.

## Questions asked / answers

- Answered by note 8: docs/adr/ goes; one standing decision (structure holds the information). Still open: does docs/adr/ go entirely (survivors become checks or one AGENTS.md line each), or does a short "why" list stay? Does docs/architecture/ get the same treatment? Owner is reading docs/architecture/ first.

## Planned rewrite (draft for the owner's mark-up)

Mark up in place: write `OWNER:` under any line, or strike it. Lines marked **[choose]** are
the manager's proposal on a question still open.

### Goal and the one rule

The repository exists to get rover-based assembly working (Program 1), with the layout generator
(Program 2) and tube placement (Program 3) beside it. Its structure is self-explanatory,
conventional, simple and flexible, and holds the information instead of prose. A constraint is,
in order of preference: a check or test; then structure (directories, packages, visibility,
APIs); last and fewest, a line an agent must remember. Git keeps the history; nothing is kept
on `main` only as a record, except `docs/report/initial-approach.md`.

### The tree after the rewrite

```
AGENTS.md            for agents: build, test, land; the few rules that are not checks (~50 lines)
README.md            for people: what this is, the current result (generated), how to run it
MODULE.bazel  .bazelrc   opt by default; no OMPL, no Boost
core/                MuJoCo handles, portable random draws, profiles, joint moves   (was group base)
arm/                 arm models and catalogue, follower, path timing, RRT, suction tool
bay/                 the bay's parts and its generated model (bay.xml with its generator); sources.md
layout/              layout format and reader, checker, planner, scene, scorecard, report file;
                     the programs check_layout, plan_layout, score_layout, view_layout
physics/             a layout's plan run in physics (run_physics); kept (note 14)
viewer/              the viewer library used by view_layout
models/              MuJoCo XML still used: arm (KR 210), KR 10, KR 20, bay, suction, common
rover_cell/          Program 1: bound/, tube_reach; layouts/, plans/, scores/, physics/, versions.json;
                     progress.md and cycle.svg (generated by pages.py)
layout_gen/          Program 2: rover/ generator, bench/ (constraint-set/1 only)
field_placement/     Program 3
interfaces/          what the programs share (rover envelope)
kpi/                 KPI commands org runs at each commit of main
tools/               check.sh, evolution/ (add.sh, pages.py), video/ (only what pages.py uses)
docs/                report/ (initial-approach.md and its img/), evolution/ (rover recordings)
```

Every package is a Bazel package with its tests beside the code (`foo_test.cc` next to
`foo.cc`), its own `BUILD.bazel` and `visibility` that only admits the packages allowed to use it.
That makes "dependencies point one way" Bazel's own error instead of `deps.py`'s.
`src/`, `tests/` and the 2,000-line top `BUILD.bazel` stop existing.

### Stage 0: set up and baseline (no commit)

- Install Bazelisk on this machine (4 cores, 15 GB; build with `--jobs=3`) with a disk cache.
- At `main`: full build and test, so later failures are known to be ours.
- Capture the outputs that must not change: for `rover_cell_v1..v4`, `check_layout`,
  `plan_layout --summary`, `score_layout`; the committed rover plans replayed; layout_gen set 1
  harness test; field_placement tests; kpi tests. (`tools/architecture/behavior.sh` does this;
  used for the refactor, then deleted.)

- Render the two-rack module GIF (note 13) and move the report's six images into
  `docs/report/img/`; commit with the report's figure added (before stage 1).

### Stage 1: retire the old cells (one commit)

Delete, with nothing on `main` pointing at them:
- The stand-in cell: `cell`, `pick_place`, `trial_runner`, the gate and the cycle tests,
  perception (camera, depth camera, module finder, plane fit, rectangle fit, point generator,
  held-module finder, check rig), conveyor, pallet, score, cycle_check, ik, step_arm,
  torque_demand, run_cell, run_gate, view_cell, and their models (cell, conveyor, pallet,
  check, ik scenes, tool).
- The old planner and OMPL: motion_planner, collision, rrt_worlds, ompl, ompl_search,
  `bazel/ompl.BUILD.bazel`, OMPL and Boost from `MODULE.bazel`.
- The print_* programs and the viewer_* programs other than view_layout.
- The container and flat rack models and headers, unless stage 2 finds the rover cell reads them.
- Retired data: 35 layouts (flat_rack_*, two_flat_racks_*, above/below/beside), their plans,
  scores and the v25 physics records; versions v01-v25 from `versions.json`; their recordings
  in `docs/evolution/` (most of its 26 MB) and `docs/img/`; `docs/directions/` pages of the
  three retired directions.
- layout_gen `constructive/` (the /0 generator), `bench/sets/`, `witnesses.json`, schema /0 and
  its tests.
- Probe tools: `tools/r1_*`, `tools/kr20`, `tools/clearance`, `tools/order`, `tools/time`,
  `tools/plots`, and video scripts nothing uses.
- Re-fixture the tests of kept code that load retired layouts (27 test files) onto the rover
  layouts; a test with nothing left to test once its layout goes is deleted, and listed.
- Check: build, all tests pass, stage 0 outputs identical.

### Stage 2: strip the retired forms from the code that stays (one commit)

- Remove from the layout format, reader, checker, planner, scene and model every option no
  rover layout uses: the `container`, `flat_rack` and `two_flat_racks` bases (gap rows,
  racks), `holder`, `tube_in`/`bay_out` ways and `bay_out_when_clear`, `borrowed_after`,
  `first_bay_early`, `next_bay_fill`, `plan_seed`, `torque_limit_scale`, and the branches
  that serve only them. 77 keys appear only in retired layouts; the list is the starting point.
- Options the rover cell does use stay (staging, ports, approaches, swage_after_pins,
  borrowed_last, retreat/approach legs, path_tries, rail magazine).
- Check: build, all tests pass, stage 0 outputs identical.

### Stage 3: the new tree (one commit, moves only)

- `src/` + `tests/` into the packages above; include paths and labels follow; `visibility` set.
- `.bazelrc`: `--config=opt` becomes the default, so no instruction is needed for it; the disk
  cache set there if Bazel accepts a home-relative path.
- Check: build, all tests pass, stage 0 outputs identical; `git log --follow` works on moved files.

### Stage 4: checks in place of prose (one commit)

- Delete `docs/adr/`, `docs/architecture/` (backlog, principles, research, behavior,
  dependencies, baseline, tidy places), `deps.json`, `deps.py`, `measure.*`, `behavior*`,
  `programs.txt`; Bazel visibility now holds the direction.
- Keep: clang-tidy over changed units and warnings as errors (`tools/check.sh`, trimmed), and
  a small check that every relative link and backticked path in `README.md` and `AGENTS.md`
  exists; and the size gate (note 15) as the Bazel test `//tools:file_size_test`: .cc <= 1,000 lines, headers <= 600, listed exceptions
  capped at their length after stage 2 and only going down; every header opens with a comment.
- CI: drop the cycle-test and architecture steps; one job: build, test, clang-tidy, link check.

### Stage 5: the text (one commit)

- `README.md`: one paragraph on what this is and the three programs; the generated results
  (rover cell only); how to build and run (`check_layout`, `plan_layout`, `score_layout`,
  `view_layout` on `rover_cell_v4`); the tree in ten lines; a link to the report as the record
  of the first approach.
- `AGENTS.md`, about 50 lines and few paths: build and test (`bazel test //...`; `--config=agent`
  beside other agents; one Bazel per checkout), `tools/check.sh` before landing, and the rules
  that are not checks: what "correct" means is the owner's (no loosened tolerance or test to
  pass); a figure in text comes from a run at that commit; a new chosen layout is a new file
  plus `tools/evolution/add.sh`; commits `Area: what changed`; each program owns its
  directory; the one rule (structure over prose). No map: the tree is the map.
- One short `README.md` per program directory (what it is for, how to run it); none for the
  library packages, whose header comments say what they are.
- Frames and units: into the header comment of the layout format, the only place they apply.
- The scorecard's definitions stay in the scorecard header; `docs/scorecard.md` goes.
- `docs/bay-hardware.md` becomes `bay/sources.md`: the figures and their sources only (note 16).
- `docs/report/initial-approach.md`: its links to deleted files become links to commit
  `e95c63d`, so the record still resolves.

### Landing

- CI run on the branch by `workflow_dispatch` before landing.
- The branch lands on `main` as its stage commits (fast-forward), not squashed, so each stage
  can be read and reverted alone (note 16).
- Before landing: the four runs still going (141, 145, 150) land first and the branch is rebased
  over them (151 is stopped). After: the queued tasks 142-r3, 146, 149, 152 name old paths and
  are revised before release; the desk library pages (repository-map, build-and-test, layouts,
  planner and others) are rewritten for the new tree; `org undrain`, `org loop resume`.
- Undo: revert the stage commits; the old tree is `e95c63d`'s descendant just before them.

### Risks

- The physics group's only records are v25's; the rover cell has never run in physics
  (physics_share 0). Kept (note 14); if it does not run on `rover_cell_v4`, that is a finding.
- Re-fixturing 27 test files is the bulk of the work and where coverage can silently shrink;
  each deleted test is listed with what it covered.
- Stage 2 changes the checker and planner. "Rover outputs identical" is the guard; any
  difference stops the stage.
- The rebase over 141/145/150 if they land in `src/`.
