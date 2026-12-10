# Task 465: mud loss from ERA5-Land soil moisture (study only; not used by the model)

Data: `site/weather/weather.sh DIR` (hours.json), then
`curl -o DIR/sm.json "https://archive-api.open-meteo.com/v1/archive?latitude=-35.06&longitude=147.42&start_date=2014-12-01&end_date=2024-12-31&hourly=soil_moisture_0_to_7cm,soil_moisture_7_to_28cm,precipitation,et0_fao_evapotranspiration&timezone=GMT&models=era5_land"`.

    python3 -I mud_sm.py    site/weather/weather.py DIR/hours.json DIR/sm.json   # share at f x theta_fc, hourly/daily, both layers
    python3 -I mud_map.py   site/weather/weather.py DIR/hours.json DIR/sm.json   # cone-index chain, sweep, days after >= 10 mm
    python3 -I mud_month.py site/weather/weather.py DIR/hours.json DIR/sm.json 0.3518   # by month

The scripts run weather.py's own code, so the hours the weather stops are those of the model and are not counted twice.
The report is in the run directory of task 465.
