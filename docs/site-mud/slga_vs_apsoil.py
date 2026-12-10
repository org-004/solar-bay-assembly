"""Task 466: the mapped grid (SLGA, 0-10 cm = mean of 0-5 and 5-15 cm) against APSoil's measured top layer at each of
the APSoil profiles nearest Bomen: clay, BD, LL15, DUL, and the gravimetric DUL (DUL/BD) that decides 465's chain.
Usage: python3 -I slga_vs_apsoil.py [N]"""
import sys, json, math, urllib.request, xml.etree.ElementTree as ET
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
G = ("https://geoserver.tern.org.au/geoserver/wms?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&SRS=EPSG:4326"
     "&WIDTH=3&HEIGHT=3&X=1&Y=1&INFO_FORMAT=application/json")
LAY = dict(clay='cly_ev_n_p_au_trn_n_20210902', bd='bdw_ev_n_p_au_trn_n_20230607', ll='l15_ev_n_p_au_trn_n_20210614',
           dul='dul_ev_n_p_au_trn_n_20210614')
def slga(lat, lon):
    o = {}
    for k, L in LAY.items():
        v = []
        for z in ('000_005', '005_015'):
            u = f"{G}&LAYERS=slga:{L}&QUERY_LAYERS=slga:{L}&BBOX={lon-.001},{lat-.001},{lon+.001},{lat+.001}&DIM_DEPTH={z}"
            v.append(float(list(json.load(urllib.request.urlopen(u, timeout=60))['features'][0]['properties'].values())[0]))
        o[k] = sum(v) / 2 / (100 if k in ('ll', 'dul') else 1)
    return o
x = ET.fromstring(urllib.request.urlopen(
    f'https://apsoil.apsim.info/search?latitude=-35.06&longitude=147.42&numToReturn={N}&output=FullSoil', timeout=120).read())
def first(el, tag):
    e = el.find('.//' + tag); return float(e[0].text) if e is not None and len(e) and e[0].text else float('nan')
rows = []
for s in x.iter('Soil'):
    if 'Generic' in s.get('name'): continue
    lat, lon = float(s.findtext('Latitude')), float(s.findtext('Longitude'))
    w = s.find('Water'); a = dict(clay=first(s, 'ParticleSizeClay'), bd=first(w, 'BD'), ll=first(w, 'LL15'), dul=first(w, 'DUL'), th=first(w, 'Thickness'))
    g = slga(lat, lon)
    rows.append((s.get('name'), a, g))
    print(f"{s.get('name')[:60]:60s} top {a['th']:.0f} mm | clay {a['clay']:5.1f} / {g['clay']:5.1f} | BD {a['bd']:.2f} / {g['bd']:.2f} | "
          f"LL15 {a['ll']:.3f} / {g['ll']:.3f} | DUL {a['dul']:.3f} / {g['dul']:.3f} | DUL/BD {a['dul']/a['bd']:.3f} / {g['dul']/g['bd']:.3f}   (APSoil / SLGA)")
d = [g['dul'] - a['dul'] for _, a, g in rows]; dw = [g['dul'] / g['bd'] - a['dul'] / a['bd'] for _, a, g in rows]
print(f'SLGA - APSoil DUL: mean {sum(d)/len(d):+.3f}, range {min(d):+.3f}..{max(d):+.3f} (n {len(d)}); DUL/BD mean {sum(dw)/len(dw):+.3f}')
