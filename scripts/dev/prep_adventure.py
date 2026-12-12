"""Prepara uma aventura: extrai os blocos de estatística do PDF e mede a grade dos mapas.
Uso: python prep_adventure.py spec.json  -> grava blocksNN.json e cfgNN.json na pasta de trabalho.
spec: {"number":13,"title":"Ninho Cálido","pdf":"...","pages":[16,27],"work":"/tmp/sbh",
       "creatures":[["Nome","slug-do-token"],...],
       "handouts":[["Nome","slug"],...],
       "maps":[{"name":"Corredor","slug":"corredor","file":"/caminho/Corredor.jpg"}]}"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import statblocks as sb
import gridtools as gt
from PIL import Image
spec = json.load(open(sys.argv[1], encoding='utf-8'))
N = str(spec.get('code') or spec['number']); work = Path(spec.get('work', '/tmp/sbh'))
B = sb.blocks(spec['pdf'], spec['pages'][0], spec['pages'][1])
skip = set(spec.get('skip', []))
B = [b for i, b in enumerate(B) if i not in skip]
# criaturas: [nome, token] segue a ordem dos blocos; [nome, token, {"copy": i}] reaproveita o bloco i (ex.: gêmeos)
real = [c for c in spec['creatures'] if not (len(c) > 2 and isinstance(c[2], dict) and 'copy' in c[2])]
if len(B) != len(real):
    print('ATENÇÃO: blocos encontrados', len(B), '!= criaturas na especificação', len(real))
    for i, (p_, n_, nd_, L_) in enumerate(B): print('  ', i, p_, repr(n_), 'ND', nd_, len(L_))
    sys.exit(1)
def clean_block(L, name, nd):
    lines = []
    for l in L:
        l = re.sub(r'^\s+', '', l); l = re.sub(r'^[a-zA-Z0-9]\s{3,}', '', l)
        if re.fullmatch(r'[\W\d]{0,2}', l.strip()) and lines: continue      # ruído de coluna: ',' '1' soltos
        lines.append(l)
    lines[0] = f'{name} ND {nd}'
    return '\n'.join(lines)
out = []; idx = 0
for c in spec['creatures']:
    name, tok = c[0], c[1]
    if len(c) > 2 and isinstance(c[2], dict) and 'copy' in c[2]:
        p_, n_, nd_, L_ = B[c[2]['copy']]
    else:
        p_, n_, nd_, L_ = B[idx]; idx += 1
    out.append({'name': name, 'token': tok, 'page': p_, 'nd': nd_, 'text': clean_block(L_, name, nd_)})
json.dump(out, open(work / f'blocks{N}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
maps = []
for m in spec['maps']:
    if not m.get('file'):          # cena vazia: o mestre adiciona o mapa depois (grade padrão de 300 px)
        maps.append({'name': m['name'], 'slug': m.get('slug', ''), 'w': m.get('w', 4200), 'h': m.get('h', 3000), 'ox': 0, 'oy': 0, 'size': 300, 'empty': True}); continue
    im = Image.open(m['file']).convert('RGB'); g = gt.detect(im)
    if re.search(r'rol{2,3}20', m['file'], re.I):          # versão reduzida do Roll20: 70 px por quadrado, sem grade impressa
        maps.append({'name': m['name'], 'slug': m['slug'], 'w': im.width, 'h': im.height, 'ox': 0.5, 'oy': 0.5, 'size': 70}); continue
    d = {'name': m['name'], 'slug': m['slug'], 'w': im.width, 'h': im.height, 'ox': g['offset_x'] if g else 0, 'oy': g['offset_y'] if g else 0, 'size': g['size'] if g else 300, 'detected': bool(g)}
    if not g: print('  sem grade detectada em', m['file'], '(usando 300 px sem deslocamento)')
    maps.append(d)
import statistics
det=[m for m in maps if m.get('detected')]  # (cenas vazias não entram)
if det:
    for m in maps:
        if not m.get('detected') and m['size'] != 70:        # herda dos mapas irmãos (mesmo modelo de página)
            m['ox']=round(statistics.median(x['ox'] for x in det),1); m['oy']=round(statistics.median(x['oy'] for x in det),1); m['size']=round(statistics.median(x['size'] for x in det),1)
for m in maps: m.pop('detected', None)
handouts = spec['handouts']
if spec.get('auto_handouts'):      # uma página de diário por ilustração extraída do PDF (nome provisório: página impressa)
    idx = json.load(open(Path(__file__).resolve().parent.parent.parent / 'assets' / 'index.json', encoding='utf-8'))
    handouts = [[f"Ilustração (p. {x['page'] - 4})", Path(x['file']).stem] for x in sorted(idx, key=lambda x: x['page']) if x['cap'] == N and x['kind'] == 'handouts']
cfg = {'code': N, 'number': N, 'title': spec['title'], 'actors': str(work / f'actors{N}.json'), 'seed': f'ga-{N}', 'handouts': handouts, 'maps': maps}
json.dump(cfg, open(work / f'cfg{N}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(out)} blocos | mapas:', [(m['name'], m['size'], m['ox'], m['oy']) for m in maps])
