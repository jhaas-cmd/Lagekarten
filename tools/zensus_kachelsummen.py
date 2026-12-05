# Einwohner je 10-km-Zensuskachel (für „Einwohner in Lkw-Reichweite“): daten/zensus/kacheln_ew.json {tx_ty: Einwohner}
import json, os, glob
D = os.path.join(os.path.dirname(__file__), '..', 'daten', 'zensus')
out = {}
for f in glob.glob(os.path.join(D, '[0-9]*_[0-9]*.json')):
    k = os.path.basename(f)[:-5]
    p = json.load(open(f)).get('p', [])
    s = sum(v for v in p if isinstance(v, (int, float)) and v > 0)
    if s: out[k] = int(s)
json.dump(out, open(os.path.join(D, 'kacheln_ew.json'), 'w'), separators=(',', ':'))
print(len(out), 'Kacheln,', sum(out.values()), 'EW')
