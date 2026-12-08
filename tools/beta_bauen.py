# Beta aus dem Entwurf erzeugen: Kennung BETA, eigener leerer Speicherbereich (keine Projekte/Anpassungen aus Live/Entwurf)
import sys
s = open('entwurf/index.html', encoding='utf-8').read()
import re
s, n = re.subn(r'<b class="draft"[^>]*>ENTWURF[^<]*</b>', '<b class="draft">BETA</b>', s)
assert n == 1, 'Kennung ENTWURF'
a, b = "const LSP = 'gieag-lk-';", "const LSP = 'atlas-beta-';"
assert s.count(a) == 1, a
s = s.replace(a, b)
open('beta/index.html', 'w', encoding='utf-8').write(s)
if len(sys.argv) > 1: open(sys.argv[1], 'w', encoding='utf-8').write(s)
print('beta/index.html geschrieben')
