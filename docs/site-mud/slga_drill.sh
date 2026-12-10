#!/bin/sh
# Task 466: point values of the Soil and Landscape Grid of Australia (90 m) at Bomen, by WMS GetFeatureInfo on
# TERN's public GeoServer (the COGs on data.tern.org.au need a TERN key). 9 points: the model's site point
# (-35.06, 147.42) and a 3x3 grid +-0.008 deg (~0.8 km). Output: layer depth v1..v9
G="https://geoserver.tern.org.au/geoserver/wms?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&SRS=EPSG:4326&WIDTH=3&HEIGHT=3&X=1&Y=1&INFO_FORMAT=application/json"
for base in cly_%s_n_p_au_trn_n_20210902 snd_%s_n_p_au_trn_n_20210902 slt_%s_n_p_au_trn_n_20210902 bdw_%s_n_p_au_trn_n_20230607 dul_%s_n_p_au_trn_n_20210614 l15_%s_n_p_au_trn_n_20210614 awc_%s_n_p_au_trn_n_20210614; do
 for q in ev 05 95; do L=slga:$(printf $base $q)
  for z in 000_005 005_015 ${EXTRA}; do vals=""
   for la in -35.052 -35.060 -35.068; do for lo in 147.412 147.420 147.428; do
    v=$(curl -s -m 60 "$G&LAYERS=$L&QUERY_LAYERS=$L&BBOX=$(echo "$lo $la" | awk '{printf "%.4f,%.4f,%.4f,%.4f",$1-.001,$2-.001,$1+.001,$2+.001}')&DIM_DEPTH=$z" | python3 -c "import json,sys;print(list(json.load(sys.stdin)['features'][0]['properties'].values())[0])" 2>/dev/null)
    vals="$vals ${v:-NA}"; done; done
   echo "$L $z$vals"; done; done; done
