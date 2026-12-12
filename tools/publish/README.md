# Derived files and the publish job (task 450)

**Derived files are the publish job's.** A file (or a marked block of a file) that a generator writes from the
rest of the tree, and that every branch would otherwise rewrite, is written after a change lands, by
`.github/workflows/publish.yml` on each push to `main`, never on an engineer's branch. A branch changes sources
and adds its own new files (a version's scorecard, GIF and records; a run's record).

- **The job** (`publish.yml`, one run at a time, never cancelled midway): `tools/publish/publish.py run` reruns,
  at `main`'s head, each generator below whose outputs are not the tree's: whose fingerprint of what it reads
  moved since it last ran (task 453: the site models by their own stamps, the other four by theirs in
  `tools/publish/stamps.json`); then every generator's `--check` must pass;
  `tools/publish/push.sh` commits only the derived files that changed, as `Publish: <generators> at <short sha>`,
  and pushes it. When `main` moved meanwhile it rebases that commit onto the new head (it touches only derived
  files, so it applies) and pushes again: never forced, 5 tries. Then `landing.yml` builds and deploys the
  public page from the published commit. A failure is red on the run of the commit that started it and pushes
  nothing. The records name the commit they were run at (the stamps' and the manifest's `commit`, the
  improvement page's `tree`, the commit message's sha). `gh workflow run Publish -f force=true` reruns every
  generator, stale or not.
- **The check** (`tools/check.sh`, step `derived`: `publish.py check`): fails a branch that changes a derived
  file or block (one that is neither the merge base's nor `origin/main`'s; a file or block `origin/main` does not
  have is the branch's own) and prints the paths and the one command that puts `origin/main`'s back, keeping
  every other edit: `python3 tools/publish/publish.py restore`. It then proves, in a temporary worktree of HEAD
  with the uncommitted changes (under the git directory), that each generator whose inputs the branch changed
  still runs (column "proof"), and that it read no file it does not declare (the audit below). It never fails
  a branch on a stale derived file. `--all` proves and audits every generator, each probe included.
- `python3 tools/publish/publish.py list` prints every path the job owns; `GENERATORS` in `publish.py` is this
  table in code, and `//tools:publish_test` holds the two to each other.

## The job's generators, in the order it runs them

Times: on this repository's CI runner (`ubuntu-24.04-arm`, 4 cores), from the forced test run
(R6, run `48464911325`: the publish job 29.6 min, then the landing build 2.2 min); "proof" is what `tools/check.sh` runs when the inputs changed, timed in a 4-core slot.
None of them needs Bazel, a display or MuJoCo: Python 3's standard library and git's full history; site-films
also ffmpeg and DejaVu fonts, which `films.py` installs with `apt-get` on a runner that lacks them.

| generator | files it writes | command | what it reads | CI runner | proof (check.sh) |
|---|---|---|---|---|---|
| versions | `rover_cell/versions.json`, `docs/evolution/vNN.gif` (each new version's captioned recording; it removes `rover_cell/versions/<layout>.gif`, the uncaptioned one the branch added) | `python3 tools/evolution/registry.py write` (task 452), when its stamp is not the tree's (task 453). First: every other generator reads `rover_cell/versions.json` | `rover_cell/versions/*.json` (one a version, `directions.json`), the previous `rover_cell/versions.json` (the numbers given), main's first-parent history (landing order of the new files), `pages.py caption`, `tools/evolution/caption.sh` (ffmpeg, DejaVu) | under 1 s; a caption a few seconds | the same |
| site-films | `docs/site/{site.gif,site_close.gif,site.json,films_fingerprint.json}`, `docs/site-benban/{benban_night.gif,benban_night_frames.png,benban_night.json}`, `docs/site-us/{fifth_standard_permit.gif,fifth_standard_permit_frames.png,fifth_standard_permit.json}` (task 472) | `python3 tools/publish/films.py run site benban us` for the films whose stamp in `docs/site/films_fingerprint.json` is not the tree's: `tools/video/site_film.sh` (site) and `CASES=0 tools/video/site_film_second.sh` (benban; us at `site/sites/fifth_standard.json`, window permit). Never the landing page's film under `docs/landing/` (C18, task 495: it changes only on the owner's word, `tools/landing/README.md`). Next after versions, because `site_film.sh` refuses a tree whose `site/` has changes and pages reads `site.json` | site: the site model as for site-figures (`site_figures.fingerprint`) with `site/site_film.py`, `tools/video/site_film.sh`; benban: the Benban cases' inputs (`site_figures.site_fingerprint`: every window of `site/sites/benban_16_2.json`, its weather, the model's code) with `site/site_film.py`, `tools/video/site_film_second.sh`; a stamp also holds the hash of the film's record (`site.json`, `benban_night.json`) | when stale: about 3 min (162 s for both in an 8-core container; the runner's, with ffmpeg's install, in task 462's report); when fresh: under a second | `films.py proof`: each record, `site_check.py` and the film's figures without ffmpeg (about 70 s) |
| site-cost | `docs/site-cost/README.md` (blocks: `site_cost output`, `summary`, `award`, `what the figures say`, `rover total`), `docs/site-cost/fingerprint.json` | `python3 -I docs/site-cost/site_cost.py --write`, when its stamp does not match the tree (`quick_check`) | the site model (`site/site_*.py`, `site_inputs.read`: `rover_cell/versions.json`, the chosen version's cards, `field_placement/records/mix_sweep.txt`, `interfaces/rover_envelope.json`, `site/reference_site.json`, `site/cell_parts.csv`, weather tables), `rover_cell/mass/rows.csv` (the chosen layout's rows), `docs/site-cost/{site_cost.py,prices.csv,assumptions.json}` | 12 s | the same `--write` (12-15 s) |
| site-cell-window | `docs/site-cell-window/site_cell_window.txt`, `docs/site-cell-window/fingerprint.json`, `site/README.md` (block `site_cell_window.py --write`) | `python3 site/site_cell_window.py --write`, when its stamp does not match | the site model as above, `site/cell_noise.json`, `site/site_cell_window.py` | 51 s | `--quick` (every case to 3,000 bays, 5-6 s) |
| site-regions | `docs/site-regions/{regions.md,fingerprint.json}`, `site/README.md` (block `site_regions.py --write`; task 507) | `python3 site/site_regions.py --write`, when its stamp does not match | the site model as above, `docs/site-typical/results.json` (tasks 492 and 504: each sampled farm's hours after the weather and mud share), `site/site_regions.py` | 395 s (dry run on the runner, task 507: 29 runs of the model) | `--quick` (Bomen's two cases only, the farms' figures as committed, about 20 s) |
| site-figures | `docs/site-figures/{site_run,reset,reset_2.0,reset_5.0,move,weather,levers,sweep,assumptions,losses}.txt`, `docs/site-figures/inputs.json`, `docs/site-figures/manifest.json`, `docs/site-benban/benban_cases.json`, `docs/site-us/fifth_standard_cases.json` (task 472), `docs/site-figures/start_years.json` and `docs/site-figures/start_years.svg` (task 478: the days to build by start month in each weather year, and their figure), `docs/site-us/fifth_standard_start_years.json` and `docs/site-us/fifth_standard_start_years.svg` (the US case's), `docs/site-figures/land.json` (task 482: the reference's land against Bomen as built, `site/site_land.py`), `site/README.md` (blocks `site_figures.py --write`: inputs, weather limits, weather windows, start years, start years prose, start month, losses, reset, crew, run, move, sweep, levers, benban, benban prose, assumptions, us, us prose, land) | `python3 site/site_figures.py --run [NAME ...]` for the outputs whose fingerprint is not the tree's (all of them after a new chosen version or a site model change), else `--write` when a block is stale | the site model as above (`site_figures.fingerprint`); Benban: `site/sites/benban_16_2.json` and its weather; the US case: `site/sites/fifth_standard.json`, its weather and `site/site_case.py`; the start years: `site/site_start_years.py` and `site/weather/day_hours.csv`, the US case's with `site/site_case.py` and `site/sites/fifth_standard.day_hours.csv` (task 478; `--run start us-start` about 20 s and 40 s, also when they are missing); the land: `site/site_land.py` and `docs/site-layout/bomen_as_built.json` (task 482; `--run land` under 1 s, also when missing) | 1,685 s (28 min) for every output; per output in `docs/site-figures/manifest.json` (`seconds`): assumptions 486, sweep 676, losses 119, weather 101, levers 99, reset 85, move 36, the rest 12-13; Benban the remainder | `--run run inputs` and one Benban window (`site_run.py --site`), `--run start us-start` for the stale start years, then `--write` (about 20 s) |
| pages | `README.md` (block `BEGIN results`), `rover_cell/progress.md`, `rover_cell/cycle.svg` | `python3 tools/evolution/pages.py write`, when its stamp is not the tree's | `rover_cell/versions.json`, `rover_cell/scores/*.json`, `field_placement/recording.json`, `docs/site/site.json`, `docs/transport/transport.json`, `docs/site-cell-window/site_cell_window.txt`, `docs/site-benban/{benban_cases,benban_night}.json`, the site model's code | under 1 s | the same (0.1 s) |
| improvement | `site/improvement/README.md`, `site/improvement/improvement.svg` | `python3 site/improvement/improvement.py`, when its stamp is not the tree's | `rover_cell/versions.json`, and through git's history only the records it shows: each step's and candidate's registering commit, the chosen cards' re-scorings, the bay-type episode (`improvement.py --inputs` prints their fingerprint), `site/ledger/{runs,turns}.csv`, `layout/gate_rules.json` at each card's commit | 1 s | the same (1 s) |
| new-part | `site/improvement/new_part.md` | `python3 site/improvement/new_part.py`, when its stamp is not the tree's | `site/improvement/analogues.csv`, the ledger and the cards through git (as improvement) | under 1 s | the same (0.1 s) |

## What each generator reads, and the audit (task 453)

Each generator of `GENERATORS` declares what it reads (`tools/publish/inputs.py`): the files of the tree
(`reads`: patterns, or for a site model the files its own fingerprint covers), what it reads through git's history
(`keys`: commands whose output joins the fingerprint, and `history`: the paths its git commands may name), the
files it reads that are not inputs with the reason (`helpers`), and one input to edit (`probe`). The job reruns
a generator only when that fingerprint moved: the site models keep it in their stamps (tasks 440, 462), versions,
pages, improvement and new-part in `tools/publish/stamps.json` (one entry each: the fingerprint, a hash of the
outputs it wrote, the commit it ran at; the job's, never a branch's). A push that changes none of a generator's
inputs costs it the fingerprint's computing (about a second each).

`python3 tools/publish/publish.py audit [NAME ...]` (and `check` for each generator it proves) runs the
generator's proof in a worktree with `tools/publish/audit/sitecustomize.py` on `PYTHONPATH`, a Python audit hook
recording every file its processes open or list and every command they start. It fails on a file of the tree
read that is not a declared input, output or helper, and on a git command naming a path outside `history`;
then it appends a line end to `probe` and fails unless the fingerprint moved and the generator is stale (the
job would rerun it). About 2.5 min for all eight on 4 cores (site-films' proof 83 s). A generator that starts
reading a new file fails the check until it declares it.

The improvement page (task 453, R2) names the newest commit among the steps and candidates it shows, not the
newest commit that touched the registry or any card, so a commit that changes none of them leaves it as it was.

## Derived files a branch keeps (R7 and the dead ends)

| files | generator | why the branch keeps them |
|---|---|---|
| a new layout's first `rover_cell/scores/<layout>.json` | `bazel run //layout:score_layout -- <layout> --write` | A version's card is a new file of its branch (R7), registered with it (`tools/evolution/add.sh`). Computing an *existing* card again is main's since task 509 (below). |
| `docs/transport/{transport.json,*.png}` | `tools/video/transport.sh` (about 9 min) | Needs Bazel (`//layout:check_layout`, `//layout:viewer_layout`), Xvfb with GLX and MuJoCo's renderer; `//docs/transport:transport_test` ties it to the chosen version in the suite. |
| `docs/closeups/{closeups.json,rail.gif,module.gif}` (task 494: the README's close-ups of the chosen version) | `tools/video/closeups.sh [VERSION]` (about 9 min), run by `tools/evolution/promote.sh` | Needs Bazel (`//layout:viewer_layout`), Xvfb with GLX and ffmpeg; `//docs/closeups:closeups_test` ties it to the chosen version and its plan. The pages generator only reads the record (declared in `PAGES_READS`) and shows the close-ups while it names the chosen version. |
| `rover_cell/versions/<layout>.gif` (until the job captions it), `docs/landing/{cell,module,site}.mp4` (only on the owner's word, C18), `field_placement/recording.json` and its GIF | `tools/evolution/add.sh`, `tools/video/landing_films.sh`, `tools/video/placement_record.sh` | A version's or a run's own recording (R7); MuJoCo and Xvfb. |
| `rover_cell/plans/*`, `rover_cell/bound/*.json`, physics records, a new layout's first fault record, `field_placement/records/*` | the planner, `layout_terms.py`/`line_terms.py`, `run_physics`, `count_faults --write`, `placement_sweep` | A run's records: new files of the branch that ran them (R7), minutes to hours of MuJoCo or planning each. Counting an *existing* fault record again is main's (below). |
| `site/weather/tables.md`, `site/weather/day_hours.csv`, `site/sites/*.weather.md`, `site/sites/*.day_hours.csv` | the weather studies' fetch scripts | Read from outside data (ISD, ERA5), not from the tree. |

The site films were kept here until task 462: ffmpeg's GIF and MP4 bytes are not the same on every machine, so a
generator rerun on every push would rewrite them each time. They are the job's now because site-films runs only
when the fingerprint of what their records read is not the one stamped (as the site models do), so a push that
changes none of those inputs rewrites no film byte. `docs/site/site_frames.png` is git-ignored and not kept.

Since task 452 the job also writes the registry: a branch adds `rover_cell/versions/<layout>.json` and its
uncaptioned recording (`tools/evolution/add.sh`, a candidate, no number), the job numbers it in landing order, captions
`docs/evolution/vNN.gif` and writes `rover_cell/versions.json`; `tools/evolution/promote.sh` flips a landed candidate
to chosen. Since task 516 `docs/evolution/` may hold at most 750,000 bytes for each version of `rover_cell/versions.json`
and for 60 more (`//layout:versions_test`, `TheEvolutionDirectoryIsSmall`; 74,250,000 bytes at 39 versions), in place of a
fixed 30,000,000: the bound grows with the registry and fails only when recordings grow larger on average. **A promotion needs Bazel, Xvfb with GLX and ffmpeg on the machine that runs it** (an engineer's container or the
manager's render container): `promote.sh` remakes the transport record and, since task 494, the README's close-ups
(`tools/video/closeups.sh`, about 9 min more), which the job cannot make. Since the job writes the pages, `tools/evolution/add.sh`, `site_film.sh`, `site_film_second.sh` and
`placement_record.sh` no longer run `pages.py write`: the README's sections follow on `main` after landing.

## The fault records: counted again on main (task 506)

**A branch that changes the fault count's code, its tables (`rover_cell/faults/*.csv`) or a counted layout's plan
does not count the existing records again.** `.github/workflows/faults.yml` (workflow "Faults", its own
concurrency group: it never waits for or holds a Publish run) does it on `main` when someone starts it
(`gh workflow run Faults`; no push does: the count is a lagging figure, not a check of every change):

- `python3 tools/publish/faults.py status` (seconds, no Bazel) holds each **kept** record to its stamp in
  `rover_cell/faults/stamps.json`: the hash of every file it was counted from (the source closure of
  `//physics:count_faults` by `bazel query`, its BUILD and `.bzl` files, `MODULE.bazel`, `.bazelrc`, the
  tables, and the record's own layout, plan, score card and physics record of each type; not the other
  layouts' files) and of the record that count wrote. A record is stale when one of them moved, or when it has
  no stamp yet (it just became the chosen one).
- Only then is Bazel set up (the CI's disk cache, read only) and `faults.py run` counts each stale kept record
  again with the record's own `command` (`--threads` the runner's 4 cores), then writes its stamp.
  `push.sh ... rover_cell/faults` commits the record only when its bytes changed, with the stamp, as
  `Publish: faults <layout> at <short sha>`, rebasing onto `main` when it moved (never forced).
- **Kept**: the chosen version's record (the version file with `"status": "chosen"`; a promotion makes the
  new one's record kept, and its first run counts it again). **Frozen**: every other record, history of its
  line as its branch counted it, its stamp naming the commit that last wrote it; `KEEP` in `faults.py` adds
  one. Counting all eight would take hours a push (13-73 min a line on 4 cores, line O's sensitivity about
  4 h) for records no reader computes from.
- While a kept record predates a file it was counted from, `kpi/rover_cell.py`'s `faults_per_1000` note opens
  `STALE counted at <commit> before <file> changed`, until the re-count lands.
- Still the branch's: a new layout's own first record (`count_faults <layout> --write`), and any count the
  branch's own report quotes (`--out`, not the committed file).
- Times on the runner (`ubuntu-24.04-arm`, 4 cores; dry runs on a throwaway branch, task 506): nothing stale
  22 s (Bazel not set up); line Q-dock counted again 23.3 min for the job (cache restore 1.2 min, build from
  the CI's cache and count 21.4-21.8 min), 13 % of its 180 min. With no input changed the count gave the
  committed record byte for byte (GCC 13.3 on the runner, 14.2 in the slot that counted it).

## The score cards: computed again on main (task 509)

**A branch that moves cards (a planner, checker, verifier, torque, motor, mass-row, bound, physics-record or
rates edit) does not compute the existing cards again** (`score_layout --all --refresh`, `<name> --write`).
`.github/workflows/scores.yml` (workflow "Scores", its own concurrency group, never cancelled) does it on
`main` when someone starts it (`gh workflow run Scores`; no push or schedule does), the shape of the faults job
above:

- `python3 tools/publish/scores.py status` (seconds, no Bazel) holds each **kept** card to its stamp in
  `rover_cell/scores_stamps.json`: the hash of every file it was computed from (the source closure of
  `//layout:score_layout` by `bazel query`, its BUILD and `.bzl` files, `MODULE.bazel`, `.bazelrc`,
  `rover_cell/mass/rows.csv`, the models; and the card's own layout, plan, physics record, bound file, mixed
  run, `rates.json`, and its bay-of-8 twin's layout, plan, bound file and card, as strace shows
  `score_layout <name> --write` opening them) and of the card that computation wrote. A card is stale when one
  of them moved, or when it has no stamp yet.
- Only then is Bazel set up (the CI's disk cache, read only) and `scores.py run` computes each stale kept card
  again with `score_layout <name> --write`, the runner's 4 cores side by side, the bays of 8 first (a
  9-module card's mix holds its twin's torque gate). `push.sh ... rover_cell/scores rover_cell/scores_stamps.json`
  commits only the cards whose bytes changed, and the stamp, as `Publish: scores <layouts> at <short sha>`,
  rebasing onto `main` when it moved (never forced). `-f force=true` computes every kept card whatever
  the stamps say (the only way a file a card reads that the stamp misses is caught).
- **Kept** (44 when task 509 landed): the cards `//layout:scorecard_test` compared on every push before 509, every
  layout's but the weekly ones (`rover_cell_v1`, `WEEKLY_ONE_POSTURE_LAYOUTS`, `SCORECARD_CANDIDATE_LAYOUTS`):
  the lines and the reference v17_legs pair. **Frozen** (30): the weekly layouts' cards, superseded versions
  and candidates no reader computes from; `scorecard_weekly_test` still holds them each Sunday, and when it is
  red `gh workflow run Scores -f all=true` computes every card again on `main`.
- The push no longer compares any card with the program: `scorecard_test` runs its other cases; the fast
  tests that read a card (`cell_mass_test`, `scorecard_mix_test`, `torque_gate_test`, `physics_record_test`)
  print a stale card's name instead of failing.
- While a chosen version's card predates a file it was computed from, `kpi/rover_cell.py`'s notes on
  `s_per_module`, `assumed_s` and `torque_ratio` open `STALE <layout> computed at <commit> before <file>
  changed`, until the job's computation lands. A card the job writes is an input of the chosen version's
  fault record and of the pages: start Faults after it, and the Publish run of the next push takes the pages up.
- Still the branch's: a new layout's first card (`score_layout <layout> --write`, `tools/evolution/add.sh`);
  `score_layout_test` fails a committed plan without one.
