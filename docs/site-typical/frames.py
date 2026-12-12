"""Task 492: the two sampling frames, written from the lists as downloaded (run once; the frames are committed).

    python3 -I docs/site-typical/frames.py USPVDB_JSON AEMO_XLSX

USPVDB_JSON: https://energy.usgs.gov/api/uspvdb/v1/projects?p_cap_ac=gte.50&p_year=gte.2019 (USGS/LBNL USPVDB,
open API): every ground PV plant of 50 MWac or more first in operation 2019 or later (the API holds none after 2025).
AEMO_XLSX: AEMO NEM Generation Information, October 2025 (nem-generation-information-oct-2025.xlsx), sheet
ExistingGeneration&NewDevs: the rows of fuel 'Solar - Solar', technology 'Solar PV ...', asset type 'Existing Plant'
(in service or in commissioning), summed by site name over their DUIDs (aggregated upper nameplate, MW), kept when the
sum is 50 MW or more and the earliest full commercial use date is in 2019-2025. Needs openpyxl.
"""

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv):
    d = json.load(open(argv[0]))
    us = sorted(
        (
            x
            for x in d
            if x["p_cap_ac"] >= 50 and 2019 <= x["p_year"] <= 2025 and x["p_tech_pri"] == "PV"
        ),
        key=lambda x: (x["p_state"], x["case_id"]),
    )
    with open(os.path.join(HERE, "us_frame.csv"), "w", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "name", "state", "lat", "lon", "mw_ac", "year", "axis", "source"])
        for x in us:
            w.writerow(
                [
                    "US-%d" % x["case_id"],
                    x["p_name"],
                    x["p_state"],
                    x["ylat"],
                    x["xlong"],
                    x["p_cap_ac"],
                    x["p_year"],
                    x["p_axis"] or "",
                    "USPVDB case %d (EIA %s)" % (x["case_id"], x["eia_id"]),
                ]
            )
    import openpyxl

    ws = openpyxl.load_workbook(argv[1], read_only=True)["ExistingGeneration&NewDevs"]
    sites = {}
    for r in ws.iter_rows(min_row=3, values_only=True):
        if (
            r[5] != "Solar - Solar"
            or not str(r[4]).startswith("Solar PV")
            or r[1] != "Existing Plant"
        ):
            continue
        s = sites.setdefault(r[2], dict(region=r[0], mw=0.0, dates=[], tech=set(), duid=[]))
        s["mw"] += r[11] or 0.0
        s["tech"].add(r[4].replace("Solar PV - ", ""))
        s["duid"].append(r[6] or "")
        if r[16]:
            s["dates"].append(r[16])
    au = sorted(
        (
            (n, s)
            for n, s in sites.items()
            if s["mw"] >= 50 and s["dates"] and 2019 <= min(s["dates"]).year <= 2025
        ),
        key=lambda t: (t[1]["region"], t[0]),
    )
    with open(os.path.join(HERE, "au_frame.csv"), "w", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "name", "region", "mw", "full_commercial_use", "tech", "source"])
        for n, s in au:
            w.writerow(
                [
                    "AU-" + s["duid"][0],
                    n,
                    s["region"],
                    round(s["mw"], 2),
                    min(s["dates"]).strftime("%Y-%m"),
                    "/".join(sorted(s["tech"])),
                    "AEMO NEM Generation Information Oct 2025, DUID %s"
                    % " ".join(sorted(set(s["duid"]))),
                ]
            )
    print(
        "frames: US %d plants %.0f MWac; AU %d plants %.0f MW"
        % (len(us), sum(x["p_cap_ac"] for x in us), len(au), sum(s["mw"] for _, s in au))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
