# tools/landing/

The project's public landing page, for solar builders and funders (task 341): what the system
is, the headline figures of one working system on the reference site, how it works, how the
cell improves version by version, and what is assumed and not yet shown. Every number on it is
read from committed files or computed by the site model when the page is built; the page says at
the top and beside each figure that it is a simulation and names the commit it was built from.

```
python3 tools/landing/build.py --out DIR      # about 45 s; prints the files and their sizes
python3 tools/landing/landing_test.py         # or bazel test //tools/landing:landing_test
```

| File | What |
|---|---|
| `build.py` | Writes `index.html`, `style.css` (also under the content-named file the page links), `figures.json` (every figure with its source) and `media/` to DIR from the tree it runs in |
| `drawing.py` | The site from above, drawn to scale from the site model's record in the page's own colours; three schematics of a module's joint in three steps (below) |
| `page.html` | The template: words only, each gap filled by `build.py`; a digit in it fails the test |
| `style.css` | A light blueprint, one theme, from a phone of 360 px up; no scripts, nothing from outside; a recording is a silent looping `<video>` or a GIF; the three schematics move by its keyframes |
| `fonts/` | Archivo and IBM Plex Mono (SIL Open Font License, texts beside them), served with the page |
| `landing_test.py` | Builds the page beside `kpi/site.py` and `site/site_run.py` and holds each figure to its source |

## What it reads

- The site model (`site/site_run.py`'s reference case, run at build time): modules and MWdc a
  day, days for the site and for a gigawatt, the fleet, hours, moves, the crew, the row-end
  share, and the picture of the site half built, drawn from the run's record.
- The cell's version the site model reads (`rover_cell/versions.json`), its scorecard (seconds
  a module over the mix, mass in transit, process seconds, faults, physics share) and its
  recording; seconds a module of every version that was chosen, for the chart.
- `field_placement/recording.json`: the rover's placement recording and its seconds.
- The chosen version's scorecard gates, for the verification table.
- `docs/landing/films.json`: the page's videos (30 frames a second, 1,280 px, with a poster
  frame) and what each is a recording of. The cell's two are shown while their version is the
  chosen one, or whichever version is chosen while they are pinned
  (`pinned`: an earlier version recorded on the owner's word, `VERSION=vNN`); the page then
  names the version the recording is of, with that version's cycle and arms, and says whose the
  page's figures are. The placement's is shown while it is of the commit `recording.json` names.
  The site's, in the page's palette, is shown while the figures it carries are the page's
  (`tools/video/site_film.sh` records it again with the README's film).
  Otherwise the page falls back to the GIF the tree records. `tools/video/landing_films.sh`
  records the cell's two after a new version is chosen, with the close-up's words; the
  placement's entry holds its commands.
- `docs/rover-cell-line-k/module.gif` (shown only when there is no film of the joint) and
  `docs/site/site.gif`: the joint's close-up and the site's timelapse.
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

A new chosen version, a new placement recording or a change of the site model reaches the page
when it is rebuilt: the workflow does that on every push to `main`.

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
