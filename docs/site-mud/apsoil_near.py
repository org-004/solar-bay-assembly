"""Task 466: APSoil (CSIRO, apsoil.apsim.info) characterisations nearest Bomen (-35.06, 147.42): top two layers'
thickness (mm), BD, LL15, DUL, SAT (volumetric), particle-size clay % if given, distance, data source.
Usage: python3 -I apsoil_near.py [N]   (API: github.com/APSIMInitiative/APSoil API/README.md)"""
import sys, math, urllib.request, xml.etree.ElementTree as ET
LAT, LON = -35.06, 147.42
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
x = ET.fromstring(urllib.request.urlopen(
    f'https://apsoil.apsim.info/search?latitude={LAT}&longitude={LON}&numToReturn={N}&output=FullSoil', timeout=120).read())
def km(a, b, c, d):
    p = math.pi / 180; return 6371 * math.acos(min(1, math.sin(a*p)*math.sin(c*p) + math.cos(a*p)*math.cos(c*p)*math.cos((b-d)*p)))
def vals(el, tag):
    e = el.find('.//' + tag); return [float(v.text) for v in e if v.text] if e is not None else []
for s in x.iter('Soil'):
    lat, lon = float(s.findtext('Latitude')), float(s.findtext('Longitude'))
    w = s.find('Water')
    th, bd, ll, dul, sat = (vals(w, t) for t in ('Thickness', 'BD', 'LL15', 'DUL', 'SAT'))
    clay = vals(s, 'ParticleSizeClay')
    top = lambda a: '/'.join(f'{v:.3g}' for v in a[:2]) or '-'
    print(f"{s.get('name')} | {km(LAT, LON, lat, lon):.0f} km | {top(th)} | BD {top(bd)} | LL15 {top(ll)} | DUL {top(dul)} | SAT {top(sat)} | clay {top(clay)} | "
          f"{(s.findtext('SoilType') or '').strip()} | {(s.findtext('DataSource') or '').strip()[:100]} | {(s.findtext('Comments') or '').strip()[:80]}")
