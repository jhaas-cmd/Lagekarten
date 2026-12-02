#!/usr/bin/env python3
"""Kaufwerte für Bauland (Regionaldatenbank, Tabelle 61511-01-03-4) → daten/bauland/kaufwerte.json

Aufruf aus dem Repo-Stamm:  python3 -I tools/bauland_kaufwerte.py
Liest alle CSV-Dateien (auch .csv.gz) in daten/bauland/quelle/ (Latin-1, Semikolon, Spalten
Jahr;AGS;Name;Merkmal;Einheit;Bauland insgesamt;baureifes Land) oder als Flat-CSV
(Kopf statistics_code;…) – auch mehrere Jahrgänge; spätere Dateien überschreiben gleiche Jahre.
Verwendet wird „baureifes Land“. Regionswerte (Raumordnungsregionen) = Summe Kaufsumme / Summe Fläche
der Kreise (Zuordnung `kro` aus daten/inkar/kreise.json).

Ausgabe: {quelle, lizenz, stand, jahre, k: {AGS5: {Jahr: [€/m², Fälle, Fläche 1000 m², Kaufsumme Tsd. €]}},
          land: {LL: {Jahr: €/m²}}, de: {Jahr: €/m²}, ror: {ROR: {Jahr: [€/m², Fälle]}}}
"""
import csv, glob, gzip, json, os, re

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MK = {'Veräußerungsfälle von Bauland': 1, 'Veräußerte Baulandfläche': 2, 'Kaufsumme': 3, 'Durchschnittlicher Kaufwert je qm': 0}
# Flat-CSV der Regionaldatenbank (Kopf beginnt mit statistics_code): Merkmal über value_variable_code
FK = {'BAU001': 1, 'BAU002': 2, 'BAU003': 3, 'BAU004': 0}


def rows(txt):
    """Liefert (Jahr, AGS, Merkmal-Index, Wert baureifes Land) aus beiden Formaten."""
    rd = list(csv.reader(txt.splitlines(), delimiter=';'))
    if rd and rd[0] and rd[0][0].strip().lstrip('\ufeff') == 'statistics_code':
        h = {k: i for i, k in enumerate(rd[0])}
        for r in rd[1:]:
            if len(r) < len(h) or r[h['2_variable_attribute_code']] != 'BAUNW101':
                continue
            i = FK.get(r[h['value_variable_code']])
            if i is None:
                continue
            yield r[h['time']].strip(), r[h['1_variable_attribute_code']].strip(), i, num(r[h['value']])
        return
    for r in rd:
        if len(r) < 7 or not r[0].strip().isdigit() or r[3].strip() not in MK:
            continue
        yield r[0].strip(), r[1].strip(), MK[r[3].strip()], num(r[6])


def num(v):
    v = (v or '').strip()
    if v in ('', '-', '.', 'x', '...', '/', '–'):
        return None
    try:
        return float(v.replace('.', '').replace(',', '.')) if ',' in v else float(v)
    except ValueError:
        return None


def main():
    K, L, D, stand = {}, {}, {}, ''
    for fn in sorted(glob.glob(os.path.join(BASE, 'daten/bauland/quelle/*.csv')) + glob.glob(os.path.join(BASE, 'daten/bauland/quelle/*.csv.gz'))):
        txt = (gzip.open(fn, 'rt', encoding='latin-1') if fn.endswith('.gz') else open(fn, encoding='latin-1')).read()
        m = re.search(r'Stand:\s*([0-9.]+)', txt)
        if m:
            stand = max(stand, m.group(1)[6:] + m.group(1)[3:5] + m.group(1)[:2]) if stand else m.group(1)[6:] + m.group(1)[3:5] + m.group(1)[:2]
        for y, ags, i, v in rows(txt):
            if ags == 'DG':
                tgt = D.setdefault(y, [None] * 4)
            elif len(ags) == 2:
                tgt = L.setdefault(ags, {}).setdefault(y, [None] * 4)
            elif len(ags) == 5:
                tgt = K.setdefault(ags, {}).setdefault(y, [None] * 4)
            else:
                continue
            tgt[i] = v
    kro = json.load(open(os.path.join(BASE, 'daten/inkar/kreise.json'), encoding='utf-8')).get('kro', {})
    R = {}
    for a, ys in K.items():
        c = kro.get(a)
        if not c:
            continue
        for y, (w, n, fl, su) in ys.items():
            if fl and su:
                t = R.setdefault(c, {}).setdefault(y, [0, 0, 0])
                t[0] += su; t[1] += fl; t[2] += n or 0
    out = {
        'quelle': 'Statistische Ämter des Bundes und der Länder, Regionaldatenbank Deutschland, Tabelle 61511-01-03-4 (Kaufwerte für Bauland, baureifes Land)',
        'lizenz': 'Datenlizenz Deutschland – Namensnennung – Version 2.0',
        'stand': stand,
        'jahre': sorted({y for ys in K.values() for y in ys}),
        'k': {a: {y: v for y, v in ys.items() if v[0] is not None or v[1]} for a, ys in K.items()},
        'land': {l: {y: v[0] for y, v in ys.items() if v[0] is not None} for l, ys in L.items()},
        'de': {y: v[0] for y, v in D.items() if v[0] is not None},
        'ror': {c: {y: [round(t[0] / t[1], 2), int(t[2])] for y, t in ys.items() if t[1]} for c, ys in R.items()},
    }
    out['k'] = {a: ys for a, ys in out['k'].items() if ys}
    os.makedirs(os.path.join(BASE, 'daten/bauland'), exist_ok=True)
    json.dump(out, open(os.path.join(BASE, 'daten/bauland/kaufwerte.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(out['k']), 'Kreise ·', len(out['ror']), 'Regionen · Jahre', out['jahre'], '· Stand', stand)


if __name__ == '__main__':
    main()
