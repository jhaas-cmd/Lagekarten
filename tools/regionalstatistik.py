#!/usr/bin/env python3
"""Tabellen der Regionaldatenbank Deutschland (Flat-CSV) → daten/regional/<Tabelle>.json

Aufruf aus dem Repo-Stamm:  python3 -I tools/regionalstatistik.py [weitere Quelldateien …]
(sehr große Quellen – z. B. 33111-02-01-5, 21 MB gepackt – liegen nicht im Repo und werden als Argument übergeben)
Liest alle Dateien daten/regional/quelle/<Tabellencode>_flat.csv[.gz] (Latin-1, Semikolon, Kopf statistics_code;…).
Mehrere Dateien derselben Tabelle (z. B. verschiedene Jahre) werden zusammengeführt.

Merkmale: Untergliederungen nach Geschlecht und Nationalität werden verworfen (nur „Insgesamt“);
alle übrigen Gliederungen (Wirtschaftszweig, Größenklasse, Verfahrensart …) bilden zusammen mit dem
Wertmerkmal den Schlüssel, z. B. „ERW032|WZ08-J“. Leere Gliederung („Insgesamt“) erscheint nicht im Schlüssel.

Ausgabe: {code, titel, stand, jahre, m: {Schlüssel: Bezeichnung}, k: {AGS5: {Jahr: {Schlüssel: Wert}}}, gl: [Länder] – Gemeindewerte {AGS8: {Jahr: …}} in <Tabelle>/<LL>.json,
          land: {LL: {…}}, de: {Jahr: {…}}}
Werte: „-“ = 0, „.“/„x“/„…“ (geheim/unbekannt) = fehlt.
"""
import csv, glob, gzip, io, json, os, re, sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(BASE, 'daten/regional/quelle')
DROP = {'GES', 'NAT'}                    # nur „Insgesamt“ behalten
# Gemeindewerte verkleinern: nur diese Merkmale und Jahre (Fläche ändert sich langsam)
GKEEP = {'33111-02-01-5': ({'FLC005A', 'FLC005A|ADVN09-1', 'FLC005A|ADVN09-11', 'FLC005A|ADVN09-12', 'FLC005A|ADVN09-16',
                            'FLC005A|ADVN09-18', 'FLC005A|ADVN09-184'}, {'2016', '2019', '2022'})}


def num(v):
    v = (v or '').strip()
    if v == '-':
        return 0
    if v in ('', '.', 'x', '...', '/', '–'):
        return None
    try:
        f = float(v.replace(',', '.'))
        return int(f) if f.is_integer() else f
    except ValueError:
        return None


def main():
    tabs = {}
    files = sorted(glob.glob(os.path.join(SRC, '*_flat.csv')) + glob.glob(os.path.join(SRC, '*_flat.csv.gz'))) + sys.argv[1:]
    for fn in files:
        code = re.match(r'(\d{5}-\d\d-\d\d-\d)', os.path.basename(fn)).group(1)
        raw = gzip.open(fn, 'rb').read() if fn.endswith('.gz') else open(fn, 'rb').read()
        rd = csv.reader(io.StringIO(raw.decode('latin-1')), delimiter=';')
        h = next(rd); h[0] = h[0].lstrip('﻿'); ix = {k: i for i, k in enumerate(h)}
        dims = sorted(int(m.group(1)) for k in h if (m := re.match(r'(\d+)_variable_code$', k)) and m.group(1) != '1')
        T = tabs.setdefault(code, {'code': code, 'titel': '', 'm': {}, 'k': {}, 'g': {}, 'land': {}, 'de': {}})
        for r in rd:
            if len(r) < len(h):
                continue
            T['titel'] = r[ix['statistics_label']]
            key, lab, skip = [r[ix['value_variable_code']]], [r[ix['value_variable_label']]], False
            for d in dims:
                vc, ac, al = r[ix[f'{d}_variable_code']], r[ix[f'{d}_variable_attribute_code']], r[ix[f'{d}_variable_attribute_label']]
                if vc in DROP:
                    skip = skip or ac != ''
                elif ac:
                    key.append(ac); lab.append(al)
            if skip:
                continue
            v = num(r[ix['value']])
            if v is None:
                continue
            k = '|'.join(key); T['m'][k] = ' · '.join(lab)
            y, ags, lvl = r[ix['time']][:4], r[ix['1_variable_attribute_code']], r[ix['1_variable_code']]
            if lvl == 'DINSG' or ags == 'DG':
                tgt = T['de'].setdefault(y, {})
            elif lvl == 'DLAND' or len(ags) == 2:
                tgt = T['land'].setdefault(ags, {}).setdefault(y, {})
            elif len(ags) == 5:
                tgt = T['k'].setdefault(ags, {}).setdefault(y, {})
            elif len(ags) == 8 and lvl == 'GEMEIN':   # Gemeinden (Tabellen mit Endung -5)
                tgt = T['g'].setdefault(ags, {}).setdefault(y, {})
            else:
                continue                 # Regierungsbezirke u. a.
            tgt[k] = v
    os.makedirs(os.path.join(BASE, 'daten/regional'), exist_ok=True)
    for code, T in tabs.items():
        T['jahre'] = sorted({y for ys in list(T['k'].values()) + list(T['g'].values()) for y in ys})
        if not T['g']:
            del T['g']
        T['quelle'] = 'Statistische Ämter des Bundes und der Länder, Regionaldatenbank Deutschland, Tabelle ' + code
        T['lizenz'] = 'Datenlizenz Deutschland – Namensnennung – Version 2.0'
        G = T.pop('g', None)
        if G and code in GKEEP:
            ks, ys = GKEEP[code]
            G = {a: {y: {k: v for k, v in d.items() if k in ks and v} for y, d in yv.items() if y in ys} for a, yv in G.items()}
        if G:                            # Gemeindewerte je Bundesland in eigene Dateien: daten/regional/<code>/<LL>.json
            T['gl'] = sorted({a[:2] for a in G})
            os.makedirs(os.path.join(BASE, 'daten/regional', code), exist_ok=True)
            for ll in T['gl']:
                json.dump({a: v for a, v in G.items() if a[:2] == ll}, open(os.path.join(BASE, 'daten/regional', code, ll + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        out = os.path.join(BASE, 'daten/regional', code + '.json')
        json.dump(T, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(code, T['titel'][:50], '·', len(T['k']), 'Kreise ·', len(G or {}), 'Gemeinden ·', len(T['m']), 'Merkmale · Jahre', T['jahre'], '·', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    main()
