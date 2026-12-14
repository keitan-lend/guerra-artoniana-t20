"""Revisão automática do módulo: integridade, imagens, ids e consistência de números das fichas."""
import json, glob, re, os, collections
from pathlib import Path
R = Path(__file__).resolve().parent.parent.parent
adv = {}
for f in sorted(glob.glob(str(R / 'packs-src/aventuras/[0-9]*.json'))):
    d = json.load(open(f, encoding='utf-8')); adv[re.match(r'(\d+[abc]?)-', Path(f).name).group(1)] = d
probs = []
ids = collections.Counter()
for code, d in adv.items():
    for kind in ('actors', 'scenes', 'journal', 'folders'):
        for x in d.get(kind, []): ids[(kind, x['_id'])] += 1
    for a in d['actors']:
        s = a['system']; at = s['attributes']
        img = a.get('img', '')
        if img.startswith('modules/guerra-artoniana-t20/') and not (R / img.replace('modules/guerra-artoniana-t20/', '')).exists(): probs.append((code, a['name'], 'imagem inexistente', img))
        tk = a.get('prototypeToken', {}).get('texture', {}).get('src', '')
        if tk.startswith('modules/guerra-artoniana-t20/') and not (R / tk.replace('modules/guerra-artoniana-t20/', '')).exists(): probs.append((code, a['name'], 'token inexistente', tk))
        n_arm = [i for i in a['items'] if i['type'] == 'arma']
        pv = at['pv']['value'] if isinstance(at['pv'], dict) else at['pv']
        if pv in (0, None) and a['items']: probs.append((code, a['name'], 'PV zero com itens', ''))
        if not a['items'] and not str(at.get('nd', '')) in ('0', ''): probs.append((code, a['name'], 'sem itens', ''))
    for sc in d['scenes']:
        if not sc.get('levels'): probs.append((code, sc['name'], 'cena sem levels', ''))
    names = collections.Counter(a['name'] for a in d['actors'])
    for n, c in names.items():
        if c > 1: probs.append((code, n, 'ator duplicado', c))
for k, c in ids.items():
    if c > 1: probs.append(('-', k, 'id duplicado', c))
print(len(adv), 'aventuras;', sum(len(d['actors']) for d in adv.values()), 'atores;', sum(len(d['scenes']) for d in adv.values()), 'cenas')
for p in probs: print('PROBLEMA', p)
if not probs: print('integridade: sem problemas')

# --- consistência de números: ficha gerada x texto do bloco ---
print('\n== números (PV, ND, ataques) ==')
bad = 0
for code, d in adv.items():
    bf = Path(f'/tmp/sbh/blocks{code}.json')
    if not bf.exists(): print('sem blocks para', code); continue
    blocks = {b['name']: b for b in json.load(open(bf, encoding='utf-8'))}
    for a in d['actors']:
        b = blocks.get(a['name'])
        if not b or not b['text'] or b.get('tabela'): continue
        t = b['text']
        m = re.search(r'Pontos de Vida\s+([\d.]+)', t); pv_txt = int(m.group(1).replace('.', '')) if m else None
        at = a['system']['attributes']; pv = at['pv']['max'] if isinstance(at['pv'], dict) else at['pv']
        nd_txt = b['nd']; nd = str(at.get('nd'))
        atk_txt = len(re.findall(r'(?:Corpo a Corpo|À Distância)[^\n]*?\+\d+ \(', t)) + len(re.findall(r'\bou [A-Za-zÀ-ú ]+? \+\d+ \(', t))
        n_arma = len([i for i in a['items'] if i['type'] == 'arma'])
        msg = []
        if pv_txt is not None and pv_txt != pv: msg.append(f'PV livro {pv_txt} x ficha {pv}')
        if nd_txt and nd_txt != nd and not (nd_txt == 'S'): msg.append(f'ND livro {nd_txt} x ficha {nd}')
        if atk_txt and n_arma < 1: msg.append('sem arma gerada')
        if not re.search(r'Defesa\s+\d+', t): msg.append('sem Defesa no texto')
        if msg: bad += 1; print(code, a['name'], '|', '; '.join(msg))
print('divergências de números:', bad)

# --- cobertura: encontros do livro ("Criaturas. X xN (p. N)") x atores e cenas ---
import subprocess, unicodedata
PDF = '/mnt/user-data/uploads/T20-Guerra-Artoniana-v1_2.pdf'
RNG = {'01': (22, 35), '02': (36, 47), '03': (48, 61), '04': (62, 75), '05': (76, 93), '06': (94, 107), '07': (108, 123), '10': (136, 145), '11': (148, 161), '12': (162, 171), '13a': (172, 189), '13b': (190, 211), '13c': (212, 227), '14': (228, 249), '15': (250, 265), '16': (266, 285), '17': (294, 307), '18': (308, 317), '19a': (318, 331), '19b': (332, 341), '20': (342, 359)}
def norm(x): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFKD', x.lower()).encode('ascii', 'ignore').decode()).strip()
def sing(x): return re.sub(r'(?<=[aeiou])s\b|(?<=r)es\b|(?<=m)ns\b', lambda m: 'n' if m.group(0) == 'ns' else '', x)
allactors = {norm(a['name']) for d in adv.values() for a in d['actors']}
print('\n== encontros do livro sem ator correspondente ==')
miss = 0
for code, (a, b) in RNG.items():
    t = subprocess.run(['pdftotext', '-f', str(a), '-l', str(b), '-raw', PDF, '-'], capture_output=True, text=True).stdout
    parts = re.split(r'\n(?=[Cc]ena \d+\n)', t)
    mine = {norm(x['name']) for x in adv[code]['actors']}
    for p_ in (parts[1:] if len(parts) > 1 else [t]):
        title = re.sub(r'\s+', ' ', ' '.join(p_.split('\n')[:3])) if len(parts) > 1 else code
        f = re.sub(r'\s+', ' ', p_)
        for m in re.finditer(r'Criaturas?\.\s+([^.]{3,260}?)(?:\.\s|$)', f):
            for part in re.split(r',| e (?=[a-zà-ú])', m.group(1)):
                nm = re.sub(r'\(.*?\)|\bx\s?\d+\b|\d+d\d+(\+\d+)?|\bp\.\s?\d+', '', part).strip(' .')
                n = norm(nm)
                if len(n) < 4: continue
                ok = any(sing(n) == sing(k) or sing(n) in sing(k) or sing(k) in sing(n) for k in mine)
                if not ok:
                    miss += 1; print(code, '|', title[:40], '|', nm, '| em outra aventura' if any(sing(n) in sing(k) or sing(k) in sing(n) for k in allactors) else '| SEM ATOR')
print('encontros sem ator na própria aventura:', miss)

print('\n== cenas do livro com encontro (Criaturas/Criatura/Perigo) sem cena criada ==')
STOP = {'para', 'como', 'contra', 'sobre', 'cena', 'dos', 'das', 'que'}
for code, (a, b) in RNG.items():
    t = subprocess.run(['pdftotext', '-f', str(a), '-l', str(b), '-raw', PDF, '-'], capture_output=True, text=True).stdout
    parts = re.split(r'\\n(?=[Cc]ena \\d+\\n)', t)
    scn = [norm(x['name']) for x in adv[code]['scenes']]
    for p_ in parts[1:]:
        L = p_.split('\\n'); f = re.sub(r'\\s+', ' ', p_)
        if not re.search(r'Criaturas?\\.', f): continue
        tit = norm(' '.join(L[1:3])).replace(' ', '')
        hit = False
        for s_ in scn:
            for w in s_.split():
                if len(w) >= 5 and w not in STOP and w in tit: hit = True
        if not hit: print(code, '|', L[0], ' '.join(L[1:3])[:50], '| cenas criadas:', [x['name'] for x in adv[code]['scenes']][:6])
