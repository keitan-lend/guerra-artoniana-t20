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
def read_source(src):
    """Lê os blocos de uma fonte {pdf, pages, skip, creatures}; [nome, token, {"copy": i}] reaproveita o bloco i da mesma fonte."""
    B = sb.blocks(src['pdf'], src['pages'][0], src['pages'][1], loose=src.get('loose', False))
    skip = set(src.get('skip', []))
    B = [b for i, b in enumerate(B) if i not in skip]
    real = [c for c in src['creatures'] if not (len(c) > 2 and isinstance(c[2], dict) and 'copy' in c[2])]
    if len(B) != len(real):
        print('ATENÇÃO: blocos encontrados', len(B), '!= criaturas na especificação', len(real), '| fonte', Path(src['pdf']).name, src['pages'])
        for i, (p_, n_, nd_, L_) in enumerate(B): print('  ', i, p_, repr(n_), 'ND', nd_, len(L_))
        sys.exit(1)
    res = []; idx = 0
    for c in src['creatures']:
        name, tok = c[0], c[1]
        if len(c) > 2 and isinstance(c[2], dict) and 'copy' in c[2]:
            p_, n_, nd_, L_ = B[c[2]['copy']]
        else:
            p_, n_, nd_, L_ = B[idx]; idx += 1
        txt = clean_block(L_, name, nd_)
        meta = c[2] if len(c) > 2 and isinstance(c[2], dict) else {}
        if 'drop_between' in meta:               # remove trecho de narrativa que entrou no meio da ficha
            ls = txt.split('\n'); a_ = next(i for i, l in enumerate(ls) if re.search(meta['drop_between'][0], l)); b_ = next(i for i, l in enumerate(ls) if i > a_ and re.search(meta['drop_between'][1], l))
            txt = '\n'.join(ls[:a_] + ls[b_:])
        for a_, b_ in meta.get('subs', []): txt = txt.replace(a_, b_)       # correções pontuais de grafia do livro
        res.append({'name': name, 'token': tok, 'page': p_, 'nd': nd_, 'text': txt})
    return res
def clean_block(L, name, nd):
    lines = []
    for l in L:
        l = re.sub(r'^\s+', '', l); l = re.sub(r'^[A-Za-zÀ-ú0-9]\s{3,}', '', l)
        if re.fullmatch(r'Aventura \d+[abc]?|\d{2,3}|[Cc]?riaturas?|[Cc]riatura', l.strip()) and lines: continue   # rodapé/cabeçalho de página
        l = re.sub(r'\s{3,}[A-Za-z•]$', '', l)                      # letra solta da coluna vizinha no fim da linha
        if re.fullmatch(r'[\W\d]{0,2}|[A-Za-z]', l.strip()) and lines: continue      # ruído de coluna: ',' '1' soltos
        lines.append(l)
    lines[0] = f'{name} ND {nd}'
    # fichas do livro básico trazem parágrafos de texto antes da linha de tipo: descartar o que vem entre o cabeçalho e o tipo
    for i, l in enumerate(lines[1:], 1):
        if re.match(r'^(Humanoide|Monstro|Animal|Morto-vivo|Construto|Espírito)\b', l.strip()):
            del lines[1:i]; break
    # títulos de habilidade sem parênteses (ex.: "Bando A falange...", "Duas Mentes Bossk/Vassk faz...") -> acrescenta "(Passiva)" para o parser reconhecer
    STARTERS = {'A','O','As','Os','Um','Uma','Se','Ao','Quando','Cada','Sempre','Seus','Suas','Esta','Este','Todo','Toda','Qualquer','Sofre','Recebe','Dobra','Faz','Pode','Ganha','Não','Em','Por','Seu','Sua','Esse','Essa','Enquanto','No','Na','Nas','Nos','Como'}
    LAB = r'(Iniciativa|Defesa|Pontos|Deslocamento|Corpo|À|For|Perícias|Equipamento|Tesouro|Imunidades|Magias|Humanoide|Monstro|Animal|Morto|Construto|Espírito)\b'
    TIT = re.compile(r"^([A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú'’-]+(?: [A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú'’-]+){0,2}) (?=(?:A|O|As|Os|Um|Uma|Se|Ao|Quando|Cada|Sempre|Seus|Suas|Esta|Este|Todo|Toda|Qualquer|Sofre|Recebe|Dobra|Faz|Pode|Ganha|Não|Em|Por|Seu|Sua|Esse|Essa|Enquanto|Uma|No|Na|Nas|Nos|Como|Se)\b|" + re.escape(name.split(',')[0]) + r")")
    for j in range(2, len(lines)):
        l = lines[j]; prev = lines[j - 1].rstrip()
        if re.match(LAB, l) or '(' in l.split(' ')[0] or not re.search(r'[.)!:]$', prev) or re.match(r'^For\b', prev): continue
        if re.search(r'\((?:Movimento|Padrão|Reação|Livre|Completa|Passiva|Especial|\d)', l[:80]): continue      # já tem o tipo de ação
        m = TIT.match(l)
        if m and not re.match(r'^\(', l[m.end():]):
            words = m.group(1).split(' ')
            while len(words) > 1 and words[-1] in STARTERS: words.pop()      # "Estampido Ensurdecedor Quando..." -> título só "Estampido Ensurdecedor"
            end = len(' '.join(words))
            lines[j] = l[:end] + ' (Passiva)' + l[end:]
    for j, l in enumerate(lines):             # texto de outra ficha que escapa depois do Tesouro é descartado
        if re.search(r'\bTesouro\s+\S', l) or l.rstrip().endswith('Tesouro'):
            lines = lines[:j + 1 + (1 if l.rstrip().endswith('Tesouro') else 0)]; break
    return '\n'.join(lines)
out = read_source(spec) if spec.get('creatures') else []
for src in spec.get('sources', []):          # fichas de outras fontes (ex.: livro básico do Tormenta20)
    out += read_source(src)
for n_ in spec.get('npcs', []):              # NPC sem ficha no livro: só nome e imagem
    out.append({'name': n_[0], 'token': n_[1], 'page': 0, 'nd': '', 'text': '', 'npc': True})
for t_ in spec.get('tabela', []):            # inimigo de quadro resumido: só Def, resistências e ataque
    out.append({'name': t_['name'], 'token': t_.get('token'), 'page': 0, 'nd': '', 'tabela': True,
                'text': f"{t_['name']} ND\nDefesa {t_['def']}, Fort {t_['fort']}, Ref {t_['ref']}, Von {t_['von']}\nCorpo a Corpo {t_['atk']}."})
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
