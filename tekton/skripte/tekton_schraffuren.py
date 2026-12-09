#!/usr/bin/env python3
"""TEKTON · Schraffuren und Umrandungen zusammenführen (DXF)

Problem: In DWG/DXF ist eine Schraffur nur eine Füllung ohne eigene Linie; die sichtbare
Umrandung ist ein zweites Objekt (meist eine Polylinie) genau auf dem Schraffurrand.
In Vectorworks entstehen daraus zwei deckungsgleiche Objekte.

Das Skript macht daraus je Fläche EIN Objekt – die geschlossene Umrandung:
  1. Schraffur + deckungsgleiche Umrandung  → Schraffur wird gelöscht, Umrandung bleibt
  2. Schraffur ohne Umrandung               → Umrandung wird aus dem Schraffurrand erzeugt
                                              (auf der Ebene der Schraffur), Schraffur gelöscht
  3. Linien ohne Schraffur                  → unverändert
Die Füllung kommt danach in Vectorworks aus der Klasse („Attribute nach Klasse“).
Welche Muster auf welcher Ebene lagen, steht im Bericht – daraus die Klassenfüllung festlegen.

Aufruf:
  python3 tekton_schraffuren.py plan.dxf                 → plan_ohne_doppelungen.dxf + plan_schraffuren.txt
  python3 tekton_schraffuren.py plan.dxf --toleranz 2    → Toleranz in mm (Standard 5 mm)
  python3 tekton_schraffuren.py plan.dxf --nur-pruefen   → nur Bericht, keine neue Datei

Als Regel in der TEKTON-Konvertierung (vor dem Sortieren in den Klassenbaum):
  from tekton_schraffuren import schraffuren_zusammenfuehren
  bericht = schraffuren_zusammenfuehren(doc)        # doc = geöffnete ezdxf-Zeichnung

Benötigt: Python 3, ezdxf (pip install ezdxf). DWG vorher als DXF speichern.
"""
import argparse, math, sys
from collections import defaultdict
from pathlib import Path

import ezdxf
from ezdxf import path as ezpath

# Zeichnungseinheit → Millimeter ($INSUNITS)
UNIT_MM = {0: 1.0, 1: 25.4, 2: 304.8, 4: 1.0, 5: 10.0, 6: 1000.0, 14: 100.0}
OUTLINE_TYPES = ('LWPOLYLINE', 'POLYLINE', 'CIRCLE', 'ELLIPSE', 'SPLINE')


def pts_of(p, flat):
    """Pfad → Punktliste (Bögen in Sehnen zerlegt), ohne doppelten Schlusspunkt."""
    pts = [(v.x, v.y) for v in p.flattening(flat)]
    out = []
    for q in pts:
        if not out or math.dist(out[-1], q) > flat * 0.1:
            out.append(q)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= flat:
        out.pop()
    return out


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def on_ring(p, ring):
    n = len(ring)
    return min(seg_dist(p, ring[i], ring[(i + 1) % n]) for i in range(n))


def same_shape(a, b, tol):
    """Deckungsgleich: gleiche Hülle und jeder Punkt der einen Kontur liegt auf der anderen (beidseitig)."""
    ba, bb = bbox(a), bbox(b)
    if any(abs(x - y) > tol for x, y in zip(ba, bb)):
        return False
    return all(on_ring(p, b) <= tol for p in a) and all(on_ring(p, a) <= tol for p in b)


def area(r):
    return abs(sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))) / 2


def process(container, tol, flat, rep, dry):
    """Ein Modellbereich bzw. eine Blockdefinition."""
    outl = []  # (entity, ring)
    for e in container:
        if e.dxftype() not in OUTLINE_TYPES:
            continue
        if e.dxftype() in ('LWPOLYLINE', 'POLYLINE') and not e.is_closed:
            continue
        try:
            r = pts_of(ezpath.make_path(e), flat)
        except Exception:
            continue
        if len(r) >= 3 or e.dxftype() == 'CIRCLE':
            outl.append((e, r))
    grid = defaultdict(list)          # grobes Raster über die Hüllen-Mitte, damit große Pläne schnell bleiben
    cell = max(tol * 200, 1e-9)
    for o in outl:
        x0, y0, x1, y1 = bbox(o[1])
        grid[(round((x0 + x1) / 2 / cell), round((y0 + y1) / 2 / cell))].append(o)
    used = set()

    for h in [e for e in container if e.dxftype() == 'HATCH']:
        layer, pat = h.dxf.layer, ('SOLID' if h.dxf.solid_fill else h.dxf.pattern_name or '?')
        rep['muster'][(layer, pat)] += 1
        try:
            rings = [pts_of(p, flat) for p in ezpath.from_hatch(h)]
        except Exception as err:
            rep['fehler'].append(f'Schraffur {h.dxf.handle} auf „{layer}“ nicht lesbar: {err}')
            continue
        rings = [r for r in rings if len(r) >= 3 and area(r) > tol * tol]
        if not rings:
            rep['leer'] += 1
            if not dry:
                container.delete_entity(h)
            continue
        new = 0
        for r in rings:
            x0, y0, x1, y1 = bbox(r)
            key = (round((x0 + x1) / 2 / cell), round((y0 + y1) / 2 / cell))
            hit = None
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for o in grid.get((key[0] + dx, key[1] + dy), ()):
                        if id(o[0]) not in used and same_shape(r, o[1], tol):
                            hit = o; break
                    if hit: break
                if hit: break
            if hit:
                used.add(id(hit[0]))
                rep['paare'] += 1
                rep['paar_ebenen'][(hit[0].dxf.layer, layer)] += 1
            else:
                new += 1
                if not dry:   # Umrandung aus dem Schraffurrand, Ebene und Farbe der Schraffur
                    container.add_lwpolyline(r, close=True, dxfattribs={'layer': layer, 'color': h.dxf.color})
        rep['neu'] += new
        if new:
            rep['ohne_rand'] += 1
        if not dry:
            container.delete_entity(h)
        rep['schraffuren'] += 1


def schraffuren_zusammenfuehren(doc, toleranz_mm=5.0, nur_pruefen=False):
    """Regel für die TEKTON-Konvertierung: vor dem Sortieren in den Klassenbaum aufrufen.
    Ändert das geöffnete ezdxf-Dokument direkt und gibt den Bericht (dict) zurück."""
    mm = UNIT_MM.get(doc.header.get('$INSUNITS', 0), 1.0)
    tol = toleranz_mm / mm
    rep = {'schraffuren': 0, 'paare': 0, 'neu': 0, 'ohne_rand': 0, 'leer': 0, 'fehler': [],
           'muster': defaultdict(int), 'paar_ebenen': defaultdict(int), 'mm': mm}
    process(doc.modelspace(), tol, tol / 2, rep, nur_pruefen)
    for blk in doc.blocks:
        if not blk.is_any_layout:
            process(blk, tol, tol / 2, rep, nur_pruefen)
    return rep


def main():
    ap = argparse.ArgumentParser(description='TEKTON: Schraffuren und deckungsgleiche Umrandungen zu einem Objekt zusammenführen')
    ap.add_argument('dxf'); ap.add_argument('--toleranz', type=float, default=5.0, help='mm, Standard 5')
    ap.add_argument('--nur-pruefen', action='store_true'); ap.add_argument('--ausgabe')
    a = ap.parse_args()
    src = Path(a.dxf)
    doc = ezdxf.readfile(src)
    rep = schraffuren_zusammenfuehren(doc, a.toleranz, a.nur_pruefen); mm = rep['mm']

    L = [f'TEKTON · Schraffuren und Umrandungen · {src.name}',
         f'Einheit: 1 = {mm:g} mm · Toleranz {a.toleranz:g} mm', '',
         f'Schraffuren gefunden:                 {rep["schraffuren"] + rep["leer"]}',
         f'  mit deckungsgleicher Umrandung:     {rep["paare"]} Konturen → Schraffur entfernt, Umrandung bleibt',
         f'  ohne Umrandung:                     {rep["ohne_rand"]} Schraffuren → {rep["neu"]} Umrandungen neu erzeugt',
         f'  leer / ohne Fläche (entfernt):      {rep["leer"]}', '',
         'Muster je Ebene (→ Klassenfüllung in Vectorworks festlegen):']
    for (lay, pat), n in sorted(rep['muster'].items()):
        L.append(f'  {lay:<40} {pat:<16} {n}')
    if rep['paar_ebenen']:
        L += ['', 'Paare auf verschiedenen Ebenen (Umrandung ← Schraffur):']
        for (lo, lh), n in sorted(rep['paar_ebenen'].items()):
            if lo != lh:
                L.append(f'  {lo:<40} ← {lh:<30} {n}')
    if rep['fehler']:
        L += ['', 'Nicht gelesen:'] + ['  ' + f for f in rep['fehler']]
    txt = '\n'.join(L)
    print(txt)
    src.with_name(src.stem + '_schraffuren.txt').write_text(txt + '\n', encoding='utf-8')
    if not a.nur_pruefen:
        out = Path(a.ausgabe) if a.ausgabe else src.with_name(src.stem + '_ohne_doppelungen.dxf')
        doc.saveas(out)
        print(f'\nGespeichert: {out}')


if __name__ == '__main__':
    sys.exit(main())
