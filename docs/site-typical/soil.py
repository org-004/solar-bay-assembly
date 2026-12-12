"""Task 492: each sampled plant's topsoil, read from the public soil maps (no key); writes soil.json (committed).

    python3 -I docs/site-typical/soil.py

US (SSURGO by NRCS Soil Data Access, as site/weather/era5_site.py --ssurgo): the map unit at the plant's USPVDB point;
its major components by share; the first whose top horizon (from 0 cm) has a representative Unified class, bulk
density at 1/3 bar and water at 1/3 and 15 bar. AU (SLGA, the Soil and Landscape Grid of Australia, 90 m, by TERN's
public WMS GetFeatureInfo, as task 466's slga_drill.sh): 0-5 cm clay, silt (2-20 um), sand (20 um-2 mm), bulk density,
drained upper limit and 15 bar lower limit (volumetric %). SLGA has no Unified class: typical.py gives one by the rule
in its docstring (the US topsoils' modal class of the texture).
"""

import csv
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SDA = "https://SDMDataAccess.sc.egov.usda.gov/Tabular/post.rest"
WMS = (
    "https://geoserver.tern.org.au/geoserver/wms?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&SRS=EPSG:4326"
    "&WIDTH=3&HEIGHT=3&X=1&Y=1&INFO_FORMAT=application/json"
)
SLGA = dict(
    clay="cly_ev_n_p_au_trn_n_20210902",
    sand="snd_ev_n_p_au_trn_n_20210902",
    silt="slt_ev_n_p_au_trn_n_20210902",
    bd="bdw_ev_n_p_au_trn_n_20230607",
    dul="dul_ev_n_p_au_trn_n_20210614",
    l15="l15_ev_n_p_au_trn_n_20210614",
)


def sda(sql):
    req = urllib.request.Request(
        SDA,
        data=json.dumps({"query": sql, "format": "JSON+COLUMNNAME"}).encode(),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=180)).get("Table", [])


def ssurgo(lat, lon):
    mu = sda(
        "SELECT mukey, musym, muname FROM mapunit WHERE mukey IN (SELECT * FROM "
        "SDA_Get_Mukey_from_intersection_with_WktWgs84('point(%s %s)'))" % (lon, lat)
    )[1:]
    if not mu:
        return dict(status="no SSURGO map unit at the point")
    mukey, musym, muname = mu[0]
    rows = sda(
        "SELECT c.compname, c.comppct_r, h.hzname, h.hzdept_r, h.hzdepb_r, h.dbthirdbar_r, h.wthirdbar_r, "
        "h.wfifteenbar_r, (SELECT TOP 1 u.unifiedcl FROM chunified u WHERE u.chkey = h.chkey "
        "ORDER BY CASE WHEN u.rvindicator = 'Yes' THEN 0 ELSE 1 END, u.unifiedcl), "
        "(SELECT TOP 1 g.texture FROM chtexturegrp g WHERE g.chkey = h.chkey AND g.rvindicator = 'Yes'), "
        "h.claytotal_r, h.sandtotal_r FROM component c JOIN chorizon h ON h.cokey = c.cokey "
        "WHERE c.mukey = '%s' AND c.majcompflag = 'Yes' AND h.hzdept_r = 0 ORDER BY c.comppct_r DESC"
        % mukey
    )[1:]
    base = dict(map_unit="%s (%s): %s" % (mukey, musym, muname))
    for r in rows:
        if r[8] and r[5] and r[6] and r[7]:
            return dict(
                base,
                status="ok",
                component="%s, %s %% of the map unit (major)" % (r[0], r[1]),
                horizon="%s %s-%s cm" % (r[2] or "H1", r[3], r[4]),
                uscs=r[8],
                texture=r[9],
                bulk_density_g_cm3=float(r[5]),
                field_capacity_pct=float(r[6]),
                wilting_point_pct=float(r[7]),
                clay_pct=r[10],
                sand_pct=r[11],
                source="USDA NRCS SSURGO by Soil Data Access (no key) at %.4f, %.4f" % (lat, lon),
            )
    return dict(
        base,
        status="no major component with a top horizon of Unified class, bulk density and water at 1/3 and 15 bar",
        components=[r[:2] + r[8:10] for r in rows],
    )


def slga(lat, lon):
    out = {}
    for k, layer in SLGA.items():
        u = "%s&LAYERS=slga:%s&QUERY_LAYERS=slga:%s&BBOX=%.4f,%.4f,%.4f,%.4f&DIM_DEPTH=000_005" % (
            WMS,
            layer,
            layer,
            lon - 0.001,
            lat - 0.001,
            lon + 0.001,
            lat + 0.001,
        )
        for attempt in range(3):
            try:
                d = json.load(urllib.request.urlopen(u, timeout=90))
                out[k] = round(float(list(d["features"][0]["properties"].values())[0]), 3)
                break
            except Exception as e:  # noqa: BLE001  a busy server: try again
                err = e
                time.sleep(3)
        else:
            return dict(status="SLGA read failed: %s" % err)
    return dict(
        out,
        status="ok",
        source="SLGA v2 (TERN GeoServer WMS GetFeatureInfo, 0-5 cm, estimate layers %s) at "
        "%.4f, %.4f" % (", ".join(SLGA.values()), lat, lon),
    )


def main():
    pts = {r["id"]: r for r in csv.DictReader(open(os.path.join(HERE, "au_points.csv")))}
    res = {}
    for r in csv.DictReader(open(os.path.join(HERE, "sample.csv"))):
        if r["id"] in res:
            continue
        if r["country"] == "US":
            res[r["id"]] = ssurgo(float(r["lat"]), float(r["lon"]))
        else:
            p = pts[r["id"]]
            res[r["id"]] = slga(float(p["lat"]), float(p["lon"]))
        print(r["id"], json.dumps(res[r["id"]])[:300])
    p = pts["AU-BOMENSF1"]
    res["AU-BOMENSF1"] = slga(float(p["lat"]), float(p["lon"]))
    print("AU-BOMENSF1", res["AU-BOMENSF1"])
    with open(os.path.join(HERE, "soil.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
