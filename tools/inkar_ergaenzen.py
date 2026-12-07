# Ergänzt einzelne INKAR-Indikatoren in daten/inkar/kreise.json, ohne den Bestand neu aufzubauen.
# Aufruf: python3 -I tools/inkar_ergaenzen.py <INKAR_Auswahl.csv[.gz]>   (aus dem Repo-Stamm)
import sys, json, gzip, collections, datetime
ADD = {  # Kürzel: (id, Einheit, Nachkommastellen)
    'a_sva_mAbschluss': ('berufao', '%', 1),   # Beschäftigte am Arbeitsort mit anerkanntem Berufsabschluss
    'a_svw_mAbschluss': ('berufwo', '%', 1),   # Beschäftigte am Wohnort mit anerkanntem Berufsabschluss
    'a_azubi': ('azubi', 'je 1.000 SvB', 1),    # Auszubildende
    'q_azubi_1525': ('azubi1525', 'je 100 EW 15–25 J.', 1),
}
def num(x):
    x = (x or '').strip()
    if not x or x in ('-', '.', '–'): return None
    try: return float(x.replace('.', '').replace(',', '.')) if ',' in x else float(x)
    except ValueError: return None
src = sys.argv[1]
f = gzip.open(src, 'rt', encoding='utf-8-sig') if src.endswith('.gz') else open(src, encoding='utf-8-sig')
next(f)
KR, LA, BU, RO = (collections.defaultdict(dict) for _ in range(4)); title = {}
for line in f:
    c = line.rstrip('\n').split(';')
    if len(c) < 9 or c[2] not in ADD: continue
    i = ADD[c[2]][0]; rb = c[4]
    try: y = int(c[7])
    except ValueError: continue
    v = num(c[8])
    if v is None or y < 2005: continue
    title[i] = c[3]; k = c[5].strip()
    if rb == 'Kreise': KR[(i, k.zfill(8)[:5])][y] = v
    elif rb == 'Bundesländer': LA[(i, k.zfill(2)[:2])][y] = v
    elif rb == 'Bund': BU[i][y] = v
    elif rb == 'Raumordnungsregionen': RO[(i, k.zfill(4))][y] = v
D = {a[0]: a[2] for a in ADD.values()}; U = {a[0]: a[1] for a in ADD.values()}
ser = lambda s, d: {str(y): round(w, d) for y, w in sorted(s.items())}
p = 'daten/inkar/kreise.json'; out = json.load(open(p))
for i in sorted({i for i, _ in KR}):
    ys = sorted({y for (j, _), s in KR.items() if j == i for y in s})
    out['ind'][i] = {'n': title[i], 'u': U[i], 'd': D[i], 'j': ys[-1], 'jahre': ys, 'gem': False}
    out['v'][i] = {a: ser(s, D[i]) for (j, a), s in KR.items() if j == i}
    out['land'][i] = {l: ser(s, D[i]) for (j, l), s in LA.items() if j == i}
    if i in BU: out['de'][i] = ser(BU[i], D[i])
    if 'ror' in out: out['ror'][i] = {r: ser(s, D[i]) for (j, r), s in RO.items() if j == i}
    print(f"  {i:10} {ys[0]}–{ys[-1]}  {len(out['v'][i])} Kreise  {len(out['ror'].get(i, {}))} Regionen  {title[i]}")
json.dump(out, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
m = json.load(open('daten/inkar/meta.json')); m['indikatoren'] = len(out['ind']); m['ergaenzt'] = datetime.date.today().isoformat()
json.dump(m, open('daten/inkar/meta.json', 'w'), ensure_ascii=False, indent=1)
