"""R5 of task 487: the share of hours and the working hours a year above a gust limit at the
reference site, from the count's wind_gust row (Weibull shape 2.06, scale 7.63 m/s at 10 m, fitted
to docs/site-weather/report.md table A1) and the site's 20 working hours a day. Stdlib only.

    python3 -I docs/rover-cell-pallet-wind/hours.py
"""

import math

SHAPE, SCALE = 2.06, 7.63  # rover_cell/faults/disturbances.csv, wind_gust
WORK_H = 20 * 365  # docs/site-weather/report.md: 20 working hours a day


def over(v):
    return math.exp(-((v / SCALE) ** SHAPE))


print("limit m/s  share of hours over  working h a year over  more than the 12 m/s stop")
for v in (2.0, 3.0, 4.0, 10.0, 12.0):
    print(
        f"{v:9.1f}  {over(v):19.3f}  {over(v) * WORK_H:21.0f}  {(over(v) - over(12.0)) * WORK_H:25.0f}"
    )
