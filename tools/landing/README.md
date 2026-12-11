# tools/landing/

The project's public landing page, for solar builders and funders (task 341): what the system
is, the headline figures of one working system on the reference site, how it works, how the
cell improves version by version, and what is assumed and not yet shown. Every number on it is
read from committed files or computed by the site model when the page is built; the page says at
the top and beside each figure that it is a simulation and names the commit it was built from.

```
python3 tools/landing/build.py --out DIR      # about 45 s; prints the files and their sizes
python3 tools/landing/landing_test.py         # or bazel test //tools/landing:landing_test
python3 tools/landing/approved.py             # or bazel test //tools/landing:approved_test
```

**What may change without the owner (C18, the owner, 2026-12-10; task 495).** The page's figures
follow `main`: every number on it is read again at each build. Its films and posters
(`docs/landing/`), pictures, animations, layout and styling (`page.html`, `style.css`,
`drawing.py`, `fonts/`, the icons) change only on the owner's word. `docs/landing/approved.json`
holds the sha256 of each as the owner last approved them, with the date and their words;
`approved.py` (the fast tier's `approved_test`) fails when one differs. An approved change is
recorded with it: `OWNER_WORDS="..." tools/video/landing_films.sh cell|module|site` records a
film and writes the words, or `python3 tools/landing/approved.py record --words "..." PATH...`.
No job records the page's films: the publish job remakes the README's only.

| File | What |
|---|---|
| `build.py` | Writes `index.html`, `style.css` (also under the content-named file the page links), `figures.json` (every figure with its source) and `media/` to DIR from the tree it runs in |
| `drawing.py` | The site from above, drawn to scale from the site model's record in the page's own colours; three schematics of a module's joint in three steps (below) |
| `page.html` | The template: words only, each gap filled by `build.py`; a digit in it fails the test |
| `style.css` | A light blueprint, one theme, from a phone of 360 px up; no scripts, nothing from outside; a recording is a silent looping `<video>` or a GIF; the three schematics move by its keyframes |
| `fonts/` | Archivo and IBM Plex Mono (SIL Open Font License, texts beside them), served with the page |
| `landing_test.py` | Builds the page beside `kpi/site.py` and `site/site_run.py` and holds each figure to its source, and the page to its four films |
| `approved.py` | The record of what the owner approved (`docs/landing/approved.json`): its test, and `record` for an approved change |

## What it reads

- The site model (`site/site_run.py`'s reference case, run at build time): modules and MWdc a
  day, days for the site and for a gigawatt, the fleet, hours, moves, the crew, the row-end
  share, and the picture of the site half built, drawn from the run's record.
- The cell's version the site model reads (`rover_cell/versions.json`), its scorecard (seconds
  a module over the mix, mass in transit, process seconds, faults, physics share) and its
  recording; seconds a module of every version that was chosen, for the chart.
- `field_placement/recording.json`: the rover's placement recording and its seconds.
- The chosen version's scorecard gates, for the verification table.
- `docs/landing/films.json`: the page's four videos (30 frames a second, 1,280 px, with a poster
  frame) and what each is a recording of. All four are shown whatever version is chosen, whatever
  `recording.json` names and whatever the site model's figures are; nothing falls back to another
  recording (C18). A film that is not of the page's design or figures says so: the cell's two
  name the version they are of (`pinned`, `VERSION=vNN`), with that version's cycle and arms,
  and say whose the page's figures are; the placement's names its commit and seconds beside
  `recording.json`'s; the site's names the commit, version and the figures burned into its frames
  (modules a day, days) beside the page's. `OWNER_WORDS=... tools/video/landing_films.sh`
  records the cell's two or the site's; the placement's entry holds its commands.
- `site/reference_site.json`: the assumptions shown, with their value and basis. The page is a
  summary: it shows the few that move the figure most with one line of why each (`SHOWN` in
  `build.py`) and links to the file for the full reasons.

## Three pictures that are not computed

The joint's section opens with three schematics, two on the page at a time: the project's on the
left and, on the right, one of the two others, chosen by a pair of tabs above it (State of the
art, shown first, or Traditional; the tabs are radio buttons and their labels, styled by
`style.css`, no script; the owner, 2026-12-10). Each is one loop of twelve seconds in three steps
and moved by `style.css` alone (still, at its second step, for a reader who asks for less
motion):

- **The rivet that needs no clip** (`drawing.rivet_guide()`; the owner, 2026-12-10): the
  project's concept of a blind rivet with a tapered nose that the module lands on and ribs that
  ground the frame. Nothing in it is calculated; the page marks it "Concept, not calculated"
  and says what its price supposes. When a design is calculated, the drawing takes its
  dimensions from that design.
- **A clip and a rivet** (`drawing.rivet_clip()`): the retaining clip of another maker's
  published patent application, the state of the art, for contrast. `CLIP_PATENT` in `build.py`
  holds its number, where it is read and its publication date; the page cites it (class `cite`:
  the one number that is not a figure, and the test requires it to be a link), and says the
  drawing is ours, not to scale, and that the project is not affiliated with the maker.
- **A lockbolt placed by hand** (`drawing.lockbolt()`): a generic two-piece lockbolt, no
  maker's part, as the traditional way.

Each carries a boxed price: one joint's parts in US dollars, the high end of an estimate
(`JOINT_PRICE` in `build.py`). None is a quote; the page calls them our high estimates. They rest on resellers'
list prices for boxes of zinc-plated steel parts, read on 2026-12-10, and on our own estimates:

| Box | What it adds up | Found | Estimated |
|---|---|---|---|
| Lockbolt, 0.34 | a 1/4 in pin and its collar | pin 0.21 in a box of 1,500 (MGPB-R8-10G); collar 0.13 in a box of 6,000 (MGC-F8) | nothing |
| Clip and rivet, 0.88 | a 1/4 in structural blind rivet and one clip (one clip holds one rivet) | rivet 0.38 in a box of 2,000 (VC-MGLP-R8-6) | the clip, 0.15 to 0.50, as a stamped stainless part; no price is published |
| The rivet alone, 0.60 | one rivet made specially, by cold heading | the same catalogue rivet, 0.38 | 0.50 to 0.60 for the special; the charge for its dies is not counted |

A stainless rivet costs more than these and no price for one at volume was found. A price at
a site's volume is lower than a box price. A maker's quote replaces a row when there is one.

The still drawing of the joint with a clip plate under each rivet, and the figures of its
checks, were taken off the page on 2026-12-10 (the owner): the rail's design is still
`docs/rover-cell-rail-790/rail.py`.

A new chosen version, a new placement recording or a change of the site model reaches the page's
figures when it is rebuilt (the workflow does that on every push to `main`); never its films.

## Adding a picture from a later task

A task that records something for outsiders (an aerial timelapse of the site, the cell stowed on
its trucks) commits, beside its recording, a `landing.json` under `site/`, `rover_cell/`,
`field_placement/` or `docs/`:

```
{"picture": "site/timelapse.gif", "title": "The site from the air",
 "caption": "written by the recording's own command", "kind": "Simulation", "order": 10}
```

`build.py` adds it to "How it works", in `order`, with its caption marked as quoted from that
file; nothing in `tools/landing/` changes. Keep the whole site under 8 MB (the test's limit).

## Publishing

`.github/workflows/landing.yml` builds the site after every push to `main`, from the tree the publish job
(`publish.yml`, task 450) has just published, runs the test and
deploys with the official Pages actions when the repository's Pages source is "GitHub Actions";
otherwise it skips the deploy with a notice and stays green. A `CNAME` is written only when the
repository variable `LANDING_DOMAIN` is set.
