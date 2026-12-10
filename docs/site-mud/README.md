# Task 477: dated ground records near Bomen against the mud threshold (study only; changes nothing on main)

    site/weather/weather.sh DIR                     # hours.json and ERA5-Land sm.json (about 2 min)
    python3 -I docs/site-mud/ground_477.py CACHE site/weather/weather.py DIR/hours.json MAIN_TREE > docs/site-mud/ground_477.txt
    python3 -I docs/site-mud/ground_477.py CACHE    # the calls only (R1 and the fit), about 10 s

One command reads ERA5-Land 0-7 cm soil moisture (Open-Meteo archive, no key) at each dated observation's place and day
(07:00-18:00 local) and prints its call at 0.271 / 0.293 / 0.303 / 0.313 against what was observed, the threshold
range each kind of observation supports, and (with the optional arguments) the mud share and modules a day at the ends
of that range, `site_run.py --hours H` one run at a time (about 2 min). The observations, their sources (URLs) and the
rules for calling them wet or dry are in the script's header and table; the report is in the run directory of task 477.

Result (`ground_477.txt`): 9 independent geotechnical logs of the top 0.3 m within 44 km of Bomen (2014-2024), 4 wet and
5 dry, all agree with main's 0.293; they bracket the threshold at 0.280-0.302 (766-899 modules a day; main 843). The
laboratory moisture of 0-0.3 m samples (8 days) is below the chain's own 23.7 % limit even where ERA5-Land reads 0.35:
the chain's moisture step does not hold, though the strength logs it was meant to predict agree with it.
Each edge of 0.280-0.302 rests on two observations: without the two wet days inside the band (S1, S7) the top moves to
0.369; without the two dry days (S6, S9) the bottom is unconstrained (the script prints both).
