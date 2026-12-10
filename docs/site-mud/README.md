# Site mud studies (scripts only; nothing here is read by the model)

Tasks 465, 466 and 469 left their scripts on their branches (`org/465-...`, `org/466-...`,
`org/469-find-the-ground-strength`, `docs/site-mud/`). This branch adds task 470's study and the one input it shares
with them, `slga_bomen.txt` (466's SLGA drill at Bomen, copied unchanged from `org/469-find-the-ground-strength`).

## Task 470: what would win back the hours mud costs the site

    git worktree add MAIN 5364a7eb                      # main at task 467's commit
    site/weather/weather.sh DIR                         # hours.json + sm.json (ERA5-Land 0-7 cm), ~2 min
    python3 -I docs/site-mud/mud_470.py MAIN DIR > docs/site-mud/mud_470.txt    # ~13 min, writes mud_470.json

`--cache FILE` keeps the site runs between calls. The script reads `interfaces/rover_envelope.json`,
`site/weather/weather.py` and `site/reference_site.json` at MAIN. It runs `site/site_run.py` one case at a time:
`--hours H` for each lever, `--record` for the pass count, and `site_cell_window.run_case` once for the fleet alone.

- **R1, passes on an aisle.** The record gives 10 bays a row. A laden rover enters its row by one aisle and leaves
  empty by the other, so each aisle's corridor end takes 10 laden and 10 empty passes, all within about 1.5 working
  hours. The published VCI is for 1 pass and for 50 (WES TR M-71-4 ANAMOB, 1971, fig. A1; WES TM 3-240 18th Supp.).
  Between them we use our own log-linear interpolation: at 20 passes, VCI 65.8 psi gives a threshold of 0.303,
  33.6 % of hours lost and **906 a day** (main: 843 at VCI50).
- **R2, running gear.** Each variant is run at R1's count. Ranked: wide tracks (0.30 m) 1,283; 300 mm tyres
  1,107; 250 mm tyres 1,042; lower pressure 983-1,036; six wheels 1,020; narrow tracks 1,014; 1.0 m wheels 995;
  0.9 m wheels 966; the 8-module bay 865.
- **R3, a stock of bays.** Five wet spells of more than 50 working days hold 44 % of the mud days. A stock of 0.5 / 1 /
  2 / 5 cell-days gives 872 / 895 / 929 / 982 a day.

The report is in the run directory of task 470.

## Task 474: are the corridors all-weather? (the decision on 470's pass count)

    git worktree add MAIN c6efeef1                     # main when task 474 ran (unchanged by it)
    python3 -I docs/site-mud/mud_474.py MAIN DIR > docs/site-mud/mud_474.txt   # ~40 s; curl and pdftocairo

- **The model:** the cell stands at one station all site long, so the corridor lanes a rover drives to an aisle carry
  a median 380 passes at the aisle's mouth (over 50 at 92.4 % of mouths). VCI at 20 passes applies only if the
  corridors are all-weather.
- **Bomen as built** (Work As Executed drawing, SSD-8835-PA-4): about 14 km of 4 m all-weather track. It crosses
  14.4 % of the gaps between tracker ends. The other gaps are 2-7 m of soil, and no gap is 10-25 m wide like the
  model's 20 m corridors.
- **Decision (474 R3):** the corridors are not all-weather at every row end, so `main` keeps VCI50 (0.293). The
  report is in the run directory of task 474.
