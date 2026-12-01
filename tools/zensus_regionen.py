#!/usr/bin/env python3
"""Zensus-Werte je Kreis und je Raumordnungsregion (ROR) aus den Zensus-Kacheln (daten/zensus/*.json).

Aufruf (aus dem Repo-Stamm):
  python3 -I tools/zensus_regionen.py <kreise.geo.json> <raumgliederungen-referenzen.xlsx>
  kreise.geo.json: Kreisgrenzen BKG VG250 (npm-Paket german-administrative-areas, UTM32/EPSG:25832, Eigenschaft AGS)
  Referenzdatei: BBSR „Raumgliederungen Referenzen“ (Blatt Kreisreferenz, Spalten KRS2023, KRO2023, KRO_NAME)

Ausgabe daten/zensus/regionen.json:
  {quelle, kro: {AGS5: ROR-Kennziffer (4-stellig, wie INKAR)}, rorN: {ROR: Name},
   kreise: {AGS5: Werte}, ror: {ROR: Werte}}
  Werte: p (Einwohner), d (Wohnungen), r (Ø Nettokaltmiete €/m², gewichtet mit Wohnungen), rq (Mietspanne 10/25/50/75/90 %),
         n (Haushalte), a/h/e/v/s/u/o (gewichtete Mittel, Rohwerte wie Kacheln: a Ø Alter ×10, e Eigentümerquote % ×10, s Wohnfläche je EW ×10, v Leerstand % ×10 …),
         ag[9] (Alter), wr[5] (Wohnungen nach Räumen), hg[5] (Haushaltsgrößen), gt[8] (Gebäudetypen), b[8] (Baujahre), he[7] (Heizenergie), f (Ø m² je Wohnung)
"""
import sys, os, json, glob, collections
import numpy as np, shapely, openpyxl
from shapely.geometry import shape, box
from shapely.strtree import STRtree
from pyproj import Transformer

geo, ref = sys.argv[1], sys.argv[2]
ZD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'daten', 'zensus')

# Kreisgrenzen → EPSG:3035
tr = Transformer.from_crs(25832, 3035, always_xy=True)
raw = json.load(open(geo)); feats = []
for fc in (raw if isinstance(raw, list) else [raw]):
    feats += fc['features'] if 'features' in fc else [fc]
polys, ags = [], []
for f in feats:
    a = str(f['properties']['AGS'])[:5]
    g = shapely.transform(shape(f['geometry']), lambda xy: np.column_stack(tr.transform(xy[:, 0], xy[:, 1])))
    polys.append(g); ags.append(a)
tree = STRtree(polys)
print(len(polys), 'Kreisflächen', file=sys.stderr)

# Zuordnung Kreis → Raumordnungsregion
ws = openpyxl.load_workbook(ref, read_only=True)['Kreisreferenz']
rows = list(ws.iter_rows(values_only=True)); h = rows[0]
iK, iR, iN = h.index('KRS2023'), h.index('KRO2023'), h.index('KRO_NAME')
kro, rorN = {}, {}
for r in rows[2:]:
    if r[iK] is None: continue
    a = str(r[iK]).zfill(8)[:5]; c = str(r[iR]).zfill(4); kro[a] = c; rorN[c] = r[iN]

N = {'ag': ('y', 9), 'wr': ('w', 5), 'hg': ('g', 5), 'gt': ('t', 8), 'b': ('b', 8), 'he': ('k', 7)}
WM = {'a': 'p', 'h': 'n', 'e': 'n', 'v': 'd', 's': 'p', 'u': 'p', 'o': 'p'}   # gewichtete Mittel wie zSum in der App (Rohwerte der Kacheln, z. B. e = Eigentümerquote % ×10)
def blank(): return {'p': 0, 'd': 0, 'n': 0, 'wm': {k: [0, 0] for k in WM}, 'rs': [0, 0], 'rv': [], 'fs': [0, 0], **{k: [0] * n for k, (_, n) in N.items()}}
K = collections.defaultdict(blank)

for path in glob.glob(os.path.join(ZD, '*_*.json')):
    base = os.path.basename(path)[:-5]
    try: tx, ty = map(int, base.split('_'))
    except ValueError: continue
    T = json.load(open(path))
    if 'i' not in T or 'p' not in T: continue
    idx = np.array(T['i'])
    xs = tx * 1e4 + (idx % 100) * 100 + 50; ys = ty * 1e4 + (idx // 100) * 100 + 50
    cand = tree.query(box(tx * 1e4, ty * 1e4, tx * 1e4 + 1e4, ty * 1e4 + 1e4))
    taken = np.zeros(len(idx), bool)
    for c in cand:
        m = shapely.contains_xy(polys[c], xs, ys) & ~taken
        if not m.any(): continue
        taken |= m; A = K[ags[c]]
        for j in np.nonzero(m)[0]:
            p = T['p'][j]; d = T['d'][j] if 'd' in T else -1
            if p > 0: A['p'] += p
            if d > 0: A['d'] += d
            nn = T['n'][j] if 'n' in T else -1
            if nn > 0: A['n'] += nn
            for k, wk in WM.items():
                if k in T and wk in T and T[k][j] >= 0 and T[wk][j] > 0: A['wm'][k][0] += T[k][j] * T[wk][j]; A['wm'][k][1] += T[wk][j]
            r = T['r'][j] if 'r' in T else -1
            if r > 0 and d > 0: A['rs'][0] += r / 100 * d; A['rs'][1] += d; A['rv'].append((r / 100, d))
            for k, (col, n) in N.items():
                for q in range(n):
                    v = T.get(col + str(q + 1), [-1] * len(idx))[j]
                    if v > 0: A[k][q] += v
            f = T['f'][j] if 'f' in T else -1
            if f > 0:
                wd = sum(max(0, T['w%d' % (q + 1)][j]) for q in range(5))
                if wd > 0: A['fs'][0] += f / 10 * wd; A['fs'][1] += wd

def finish(A):
    o = {'p': A['p'], 'd': A['d'], 'n': A['n']}
    for k in WM:
        if A['wm'][k][1]: o[k] = round(A['wm'][k][0] / A['wm'][k][1], 1)
    if A['rs'][1]: o['r'] = round(A['rs'][0] / A['rs'][1], 2)
    if len(A['rv']) >= 5:
        v = sorted(A['rv']); tw = sum(w for _, w in v); out = []
        for q in (0.1, 0.25, 0.5, 0.75, 0.9):
            c = 0
            for x, w in v:
                c += w
                if c >= q * tw: out.append(round(x, 2)); break
        o['rq'] = out
    for k in N: o[k] = A[k]
    if A['fs'][1]: o['f'] = round(A['fs'][0] / A['fs'][1], 1)
    return o

R = collections.defaultdict(blank)
for a, A in K.items():
    c = kro.get(a)
    if not c: continue
    B = R[c]; B['p'] += A['p']; B['d'] += A['d']; B['n'] += A['n']
    for k in WM: B['wm'][k] = [B['wm'][k][0] + A['wm'][k][0], B['wm'][k][1] + A['wm'][k][1]]
    B['rs'][0] += A['rs'][0]; B['rs'][1] += A['rs'][1]; B['rv'] += A['rv']
    B['fs'][0] += A['fs'][0]; B['fs'][1] += A['fs'][1]
    for k in N: B[k] = [x + y for x, y in zip(B[k], A[k])]

out = {'quelle': 'Zensus 2022 (100-m-Raster) je Kreis/Raumordnungsregion; Kreisgrenzen © GeoBasis-DE / BKG (dl-de/by-2-0); Raumordnungsregionen BBSR (Referenz 2023)',
       'kro': kro, 'rorN': rorN, 'kreise': {a: finish(A) for a, A in K.items()}, 'ror': {c: finish(B) for c, B in R.items()}}
json.dump(out, open(os.path.join(ZD, 'regionen.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out['kreise']), 'Kreise,', len(out['ror']), 'Raumordnungsregionen', file=sys.stderr)
