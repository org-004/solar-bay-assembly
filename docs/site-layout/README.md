# Site layout: the land the row-end corridors take, and how narrow they can be (task 479)

Task 479's study (branch `org/479-find-how-much-land-the`, d4a2f226), kept on `main` since task 482 as the source of
the reference's corridor widths (`corridor_widths_m` in `site/reference_site.json`: its `layout_two_lanes`) and of
Bomen's land as built (`bomen_as_built.json`, written by `land_479.py --bomen`; `site/site_land.py` writes the
reference's land on `main` from it, `site/README.md` "The reference site"). Every figure below, `land_479.txt` and
`runs/` are as task 479 ran them, at `main` c6efeef1's inputs (v58), when the reference had 20 m corridors
throughout: its "reference" is that layout. "Ours" marks our arithmetic or assumption, a URL a published source.

## Commands

    python3 -I docs/site-layout/land_479.py . WORKDIR > docs/site-layout/land_479.txt   # ~20 s; curl, pdftocairo
    python3 site/site_run.py --site docs/site-layout/sites/<layout>.json --record R.jsonl.gz   # ~25 s each
    python3 site/site_check.py R.jsonl.gz ; python3 -I docs/site-layout/where_479.py R.jsonl.gz
    python3 kpi/site.py --kpi modules_per_day --site docs/site-layout/sites/<layout>.json .

`land_479.py` (AC1) computes both layouts' land in one command (A the model, B Bomen as built from its Work As
Executed drawing, C compared, D the laden turn, E the narrow layouts, F the land's rent). `runs/` holds each layout's
`site_run.py` output and its checker line. `sites/` holds the layouts' site files (AC2).
`site/site_geometry.py` reads `corridor_widths_m` (one width a corridor; since task 482 the reference's); a site file
with one `corridor_width_m` (the second sites) gives the record it gave before.

## R1: land, the model against Bomen as built

| | model (reference) | Bomen as built |
|---|---|---|
| fence | 178.0 ha (ours: tracks + 10 m) | 211.1 ha (drawing's security fence, 2 loops) |
| row land (row length x pitch) | 138.4 ha | 158.6 ha (3,993 trackers x 4.89 m) |
| row-end corridors | 31.1 ha (12 x 20 m x 1,294 m) | 6.8 ha (gaps < 25 m between tracker ends x pitch) |
| north-south roads | 3.3 ha (5 x 6 m) | 2.5 ha (line spacing beyond a pitch) |
| corridors + roads / row land | 24.8 % | 5.9 % (9.4 % with all 5.6 ha of track added) |
| MWdc / ha of fence | 0.677 | 0.568 (120 MWdc, S2; voids and ~386 W modules) |

Extra land, at Bomen's ratio to row land: **26.2 ha** (21.3 ha with all of Bomen's track counted), **14.7 % of the
model's fence**. At a fixed footprint that land would hold **21.5 MWdc** (17.8 % of 120.6); at a fixed capacity it is
26.2 ha more fence. The two outer corridors (5.2 ha) carry no route of the model at all.

## R2: what sets each metre

- The laden rover (turning radius 3.29 m, bay of 9 10.616 x 2.382 m centred, run 166's driving error 0.193 m a side)
  turning into an aisle in one forward turn starts **8.33 m** from the row ends it turns towards and sweeps **3.93 m**
  beyond: a corridor turning rovers into **one band** needs **12.26 m** with one lane, **15.03 m** with two one-way
  lanes (2.77 m apart); turning into **both bands** 16.65 m (one lane) and **19.48 m** (two). Larger radii need more.
- **No manoeuvre** (reversing allowed) turns the bay in under **9.0 m** with rows on both sides: Bomen's 0-10 m gaps
  (96.8 % of them) take no laden rover as designed. A gap a rover only drives straight across needs no width.
- **The cell's door** (its corridor only): a laden rover crossing from the door to its lane spans 5.31 m; the other
  lane must be 6.88 m off the centre: **19.8 m** with the lanes 3 m in. The reference's 20 m leaves 0.12 m;
  `site_check` finds overlaps at the door, and only there, at 16, 14 and 12 m.
- **What each corridor serves** in the model: 9 turn rovers into one band, 1 (the cell's) into both, 2 (the outer)
  into none. The 20 m was sized for the cell's corridor and is applied to all twelve.
- Not run (needs code): bands paired back to back across Bomen-like 3.8 m gaps would save 3.3-5.5 ha more (ours).
  Task 491 ran and landed it: two-lane pairs 0/19.5/3.8/19.5/3.8/20/3.8/19.5/3.8/19.5/15.5/0 m (128.7 m against
  159.5 m), each band's corridor named in `site/reference_site.json` (`band_corridors`); extra land 15.8 -> 11.8 ha.
  The cell on a north-south road or in the laydown was not modelled.

## R3: narrower layouts (fleet 10, v58, `main` c6efeef1 inputs)

| layout (widths S to N) | modules a day | site days | mud | site_check | land extra |
|---|---|---|---|---|---|
| reference 20 m | 843 | 207.6 | 38.30 % | ok | 26.2 ha |
| `layout_two_lanes` 0 / 15.5 x 5 / 20 / 15.5 x 5 / 0 | **844** | 207.1 | 38.30 % | **ok** | 15.8 ha |
| `layout_one_lane` 0 / 12.5 x 5 / 20 / 12.5 x 5 / 0 | 843 | 207.5 | 38.30 % | ok | 12.3 ha |
| `corridor_16` | 845 | 207.1 | 38.30 % | 52 overlaps, all at the door | 20.0 ha |
| `corridor_14` | 843 | 207.6 | 38.30 % | 57, all at the door | 16.9 ha |
| `corridor_12` | 844 | 207.3 | 38.30 % | 321, all at the door | 13.8 ha |
| `corridor_08` (control, not workable) | 843 | 207.5 | 38.30 % | 900 (84 away from the door) | 7.5 ha |

The figure does not depend on the corridor (the cell binds; drives shorten by metres). The mud share is a weather
rule and the trips use the same lanes, so it is unchanged. **The narrowest the system works in as designed is
`layout_two_lanes`**; `layout_one_lane` needs one lane shared both ways by laden rovers, a traffic rule the model
does not have (its run keeps two one-way lanes, which the turn geometry does not support at 12.5 m).

## R4: what the land costs (internal)

Solar host payments $750-1,250/ha/yr (CEC and Farmers for Climate Action, *Billions in the Bush*, 2024,
https://cleanenergycouncil.org.au/getmedia/2f9d50cb-60d1-4bec-86f0-65d77ce998ec/Billions-in-the-Bush-November-2024-Final-compressed.pdf);
Darlington Point Solar Farm (Riverina) 539 ha at $582,209 a year, $1,080/ha
(https://www.lawd.com.au/opportunity-to-purchase-interest-in-darlington-point-solar-farm-rental/). Over 30 years the
reference's 26.2 ha cost AUD 0.59-0.98 M, **0.49-0.81 c/W**; `layout_two_lanes` 0.29-0.49 c/W. A consent footprint
binds: Wellington Solar Farm Mod 2 needed a modification to grow its footprint 282 -> 288 ha for 60,714 more panels
(https://lightsourcebp.com/app/uploads/2022/11/Mod-2-DPIE-Assessment-Report.pdf).

## R5: recommendation

Change the reference layout to `layout_two_lanes`: the same figure (844 against 843), a clean check, 10.6 ha less fence
(178.0 -> 167.5 ha), the extra over Bomen down from 26.2 to 15.8 ha. What builders are shown stays at 843 a day, on a
layout that takes 9 % more fenced land than a Bomen-like one rather than 15 %; the remaining gap is the laden rover's
turn with a 10.6 m bay and should be said. Landing it is a later task (`publish.py run` on a scratch worktree first).
