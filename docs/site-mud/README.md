# Task 465: mud loss from ERA5-Land soil moisture (study only; not used by the model)

Data: `site/weather/weather.sh DIR` (hours.json), then
`curl -o DIR/sm.json "https://archive-api.open-meteo.com/v1/archive?latitude=-35.06&longitude=147.42&start_date=2014-12-01&end_date=2024-12-31&hourly=soil_moisture_0_to_7cm,soil_moisture_7_to_28cm,precipitation,et0_fao_evapotranspiration&timezone=GMT&models=era5_land"`.

    python3 -I mud_sm.py    site/weather/weather.py DIR/hours.json DIR/sm.json   # share at f x theta_fc, hourly/daily, both layers
    python3 -I mud_map.py   site/weather/weather.py DIR/hours.json DIR/sm.json   # cone-index chain, sweep, days after >= 10 mm
    python3 -I mud_month.py site/weather/weather.py DIR/hours.json DIR/sm.json 0.3518   # by month

The scripts run weather.py's own code, so the hours the weather stops are those of the model and are not counted twice.
The report is in the run directory of task 465.

## Task 466: Bomen's topsoil retention and ERA5-Land against the ground

    sh slga_drill.sh > slga_bomen.txt          # SLGA 90 m grid at Bomen, 9 points, by TERN GeoServer WMS (no key)
    python3 -I apsoil_near.py 20               # APSoil measured profiles nearest Bomen  -> apsoil_near.txt
    python3 -I slga_vs_apsoil.py 20            # SLGA against APSoil's measured top layer -> slga_vs_apsoil.txt
    python3 -I oz_era5.py OZ_XLS_DIR CACHE     # OzNet K14/K12 0-5 cm against ERA5-Land; chain check -> oz_era5.json
    python3 -I mud_466.py site/weather/weather.py DIR/hours.json DIR/sm.json 0.5 1.0   # chain per source, site mean

OzNet seasonal .xls: URLs in https://www.oznet.org.au/mdbdata/jsonData.json (needs python3-xlrd).
Result: site-mean threshold 0.296 (0.275-0.316) on ERA5-Land 0-7 cm, 37.1 % (46.2-28.0) of hours worked; report in
the run directory of task 466.

## Task 469: the ground strength the rover needs (NRMM VCI) and a check against Bomen's boreholes

    python3 -I docs/site-mud/mud_469.py interfaces/rover_envelope.json site/weather/weather.py DIR/hours.json DIR/sm.json \
        --site MAIN_TREE > docs/site-mud/mud_469.txt     # ~3 min with --site (11 site runs at MAIN_TREE)

VCI from WES TM 3-240 18th Supp. (revised wheeled MI formula, Table A1), the rover's inputs read from `interfaces/`.
Laden (9-module bay, 2,867.8 kg): MI 111.2, VCI50 75.7 psi = 0.522 MPa (71.3-80.5 over ranged inputs), VCI1 33.4 psi;
empty VCI50 65.8. At VCI50 laden: ERA5-Land threshold 0.293 (0.313-0.271), loss 38.5 % (29.4-47.6) of hours worked,
840 modules a day (962-717) at main 5fc5034 (466 at 0.5 MPa: 0.296, 37.1 %, 859). Observed check: boreholes of
15/07/2024 log Bomen's topsoil "soft"; ERA5 0.302-0.304 that day, called mud by 0.293 and 0.296, firm by 0.3518 and
0.383. Output `mud_469.txt`, `mud_469.json`; report in the run directory of task 469.
