#!/usr/bin/env python3
"""Ergänzt die Zensus-Kacheln (daten/zensus/*.json) um Wohnungen nach Raumzahl, Haushalte nach Größe
und die durchschnittliche Wohnungsgröße (Zensus 2022, 100-m-Raster, aus z22data).

Aufruf (aus dem Repo-Stamm):  python3 -I tools/zensus_wohnungen.py <Ordner mit den parquet-Dateien>
Benötigt: dwelling_rooms_1..7, household_size_group_1..6, age_long_1..9, building_size_1..10, building_heat_src_1..9, dwelling_space_0 (.parquet, Spalten x, y, value)

Neue Spalten je Kachel (-1 = kein Wert / Geheimhaltung):
  w1..w5  Wohnungen mit 1–2 · 3 · 4 · 5 · 6 und mehr Räumen
  g1..g5  Haushalte mit 1 · 2 · 3 · 4 · 5 und mehr Personen
  f       Ø Fläche je Wohnung in m² x10
  y1..y9  Einwohner nach Alter: unter 10, 10–19, …, 70–79, 80+
  t1..t8  Gebäude: EFH freistehend, EFH DHH, EFH Reihenhaus, ZFH, MFH 3–6, MFH 7–12, MFH 13+, andere
  k1..k7  Gebäude nach Heizenergie: Gas, Öl, Fernwärme, Wärmepumpe/Solar, Holz/Biomasse, Strom, Kohle/keine
"""
import sys, os, json, glob
import pyarrow.parquet as pq

src = sys.argv[1]
ZD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'daten', 'zensus')

def load(name):
    t = pq.read_table(os.path.join(src, name + '.parquet')).to_pydict()
    return {(x, y): v for x, y, v in zip(t['x'], t['y'], t['value']) if v is not None}

GROUPS = {
    'w1': ['dwelling_rooms_1', 'dwelling_rooms_2'], 'w2': ['dwelling_rooms_3'], 'w3': ['dwelling_rooms_4'],
    'w4': ['dwelling_rooms_5'], 'w5': ['dwelling_rooms_6', 'dwelling_rooms_7'],
    'g1': ['household_size_group_1'], 'g2': ['household_size_group_2'], 'g3': ['household_size_group_3'],
    'g4': ['household_size_group_4'], 'g5': ['household_size_group_5', 'household_size_group_6'],
}
# Einwohner nach Alter in 10er-Gruppen: unter 10, 10–19 … 70–79, 80 und älter
for k in range(1, 10): GROUPS['y%d' % k] = ['age_long_%d' % k]
# Gebäude nach Typ: EFH freistehend · EFH Doppelhaushälfte · EFH Reihenhaus · Zweifamilienhaus · MFH 3–6 · MFH 7–12 · MFH 13+ · andere
for k, codes in enumerate([[1], [2], [3], [4, 5, 6], [7], [8], [9], [10]], 1): GROUPS['t%d' % k] = ['building_size_%d' % c for c in codes]
# Gebäude nach Energieträger der Heizung: Gas · Heizöl · Fernwärme · Wärmepumpe/Solar/Geothermie · Holz/Biomasse · Strom · Kohle/keiner
for k, codes in enumerate([[1], [2], [8], [5], [3, 4], [6], [7, 9]], 1): GROUPS['k%d' % k] = ['building_heat_src_%d' % c for c in codes]
cells = {}          # (x, y) -> {col: wert}
for col, files in GROUPS.items():
    for f in files:
        for k, v in load(f).items():
            c = cells.setdefault(k, {}); c[col] = c.get(col, 0) + int(v)
        print('geladen', f, file=sys.stderr)
for k, v in load('dwelling_space_0').items():
    cells.setdefault(k, {})['f'] = int(round(v * 10))

# Bundeswerte
de_path = os.path.join(ZD, 'de.json'); DE = json.load(open(de_path))
DE['w'] = [sum(c.get('w%d' % i, 0) for c in cells.values()) for i in range(1, 6)]
DE['g'] = [sum(c.get('g%d' % i, 0) for c in cells.values()) for i in range(1, 6)]
DE['t'] = [sum(c.get('t%d' % i, 0) for c in cells.values()) for i in range(1, 9)]
DE['k'] = [sum(c.get('k%d' % i, 0) for c in cells.values()) for i in range(1, 8)]
DE['y'] = [sum(c.get('y%d' % i, 0) for c in cells.values()) for i in range(1, 10)]
# Ø Wohnungsgröße bundesweit: gewichtet mit Wohnungszahl (Summe der Raumklassen)
num = den = 0
for c in cells.values():
    if 'f' in c:
        wd = sum(c.get('w%d' % i, 0) for i in range(1, 6))
        if wd > 0: num += c['f'] * wd; den += wd
DE['f'] = num / den if den else None
json.dump(DE, open(de_path, 'w'), separators=(',', ':'))

# Kacheln
by_tile = {}
for (x, y), c in cells.items():
    by_tile.setdefault((x // 10000, y // 10000), {})[((y % 10000) // 100) * 100 + (x % 10000) // 100] = c
cols = list(GROUPS) + ['f']
n = 0
for path in glob.glob(os.path.join(ZD, '*_*.json')):
    base = os.path.basename(path)[:-5]
    try: tx, ty = map(int, base.split('_'))
    except ValueError: continue
    T = json.load(open(path)); M = by_tile.get((tx, ty), {})
    for col in cols:
        T[col] = [M.get(i, {}).get(col, -1) for i in T['i']]
    json.dump(T, open(path, 'w'), separators=(',', ':')); n += 1
print('Kacheln ergänzt:', n, '· Bund Ø Wohnungsgröße', DE['f'] and round(DE['f'] / 10, 1), 'm²', file=sys.stderr)
