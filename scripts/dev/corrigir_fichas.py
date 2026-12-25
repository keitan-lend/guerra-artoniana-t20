#!/usr/bin/env python3
"""Corrige em packs-src/aventuras o que o parser deixa errado, usando o texto das fichas do livro.
Rodar depois de make_adventure.py (os blocksNN.json vêm de prep_adventure.py). Pode rodar mais de uma vez.
Uso: python scripts/dev/corrigir_fichas.py [pasta_dos_blocks]"""
import collections, copy, glob, hashlib, json, re, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sbh'
TIPOS = {'Humanoide': 'hum', 'Monstro': 'mon', 'Animal': 'ani', 'Morto-vivo': 'mor', 'Construto': 'con', 'Espírito': 'esp'}
TAM = {'Minúsculo': 'min', 'Pequeno': 'peq', 'Médio': 'med', 'Grande': 'gra', 'Enorme': 'eno', 'Colossal': 'col'}
DIM = {'min': .5, 'peq': .8, 'med': 1, 'gra': 2, 'eno': 3, 'col': 6}          # Tabela 1-21
LINHA = re.compile(r'(Humanoide|Monstro|Animal|Morto-vivo|Construto|Espírito)(?: \(([^)]*)\))? (Minúscul[oa]|Pequen[oa]|Médi[oa]|Grande|Enorme|Colossal)\b')
# conferidas na página: a linha de tipo se perde na extração do PDF
A_MAO = {'Typhonn, Sacerdote Sahuagin': ('Humanoide', 'sahuagin', 'Médio'), 'Hermann Von Krauser': ('Humanoide', 'humano', 'Médio')}
IMUNES = {'con': ['cansaco', 'metabolismo', 'veneno'], 'mor': ['cansaco', 'metabolismo', 'trevas', 'veneno']}
ATAQUE = re.compile(r'\s*([^+()]+?)\s*\+(\d+)\s*\(([^)]*)\)')
feito = collections.Counter(); avisos = []

def chave(n):
    n = unicodedata.normalize('NFKD', n.lower()).encode('ascii', 'ignore').decode()
    n = re.sub(r'\[.*?\]|\(.*|\+.*|\bx\s*\d+\b', ' ', n)
    n = re.sub(r'^[\s,]*((e|ou|um|uma|dois|duas|tres|quatro|cinco|seis|\d+d\d+(\+\d+)?)\s+)+', '', n.strip())
    return ' '.join(re.sub('oe$', 'ao', w.rstrip('s')) for w in n.split())

def ataques(texto):
    """Lê as linhas de ataque: {'luta': [(nome, bônus, dano)], 'pont': [...]}."""
    res = {'luta': [], 'pont': []}
    texto = re.sub(r'\n[-.,!]\s{2,}', '\n', texto)          # ruído da coluna vizinha
    plano = ' '.join(texto.split('\n'))
    for rotulo, pericia in (('Corpo a Corpo', 'luta'), ('À Distância', 'pont')):
        m = re.search(r'(?:^|\n)\W*%s\s' % rotulo, texto, re.I)
        if not m: continue
        resto = ' '.join(texto[m.end():].split('\n'))
        pos = 0
        while True:
            a = ATAQUE.match(resto, pos)
            if not a: break
            nome = re.sub(r'^[\s,]*(e|ou)\s+', '', a[1]).strip(' -,')
            res[pericia].append((nome, int(a[2]), a[3]))
            pos = a.end()
            if resto[pos:pos + 1] == '.': break
    return res

def nivel(nd):
    return 20 if nd.startswith('S') else 1 if nd in ('', '0', '1/2', '1/4') else int(nd)

def corrigir(a, bloco):
    s = a['system']; at = s['attributes']; tok = a['prototypeToken']; nome = a['name']
    texto = bloco['text'] if bloco else ''
    # tipo, subtipo e tamanho
    m = LINHA.search(' '.join(texto.split()))
    tipo_linha = A_MAO.get(nome) or (m.groups() if m else None)
    if tipo_linha:
        t, sub, tam = tipo_linha
        s['detalhes']['tipo'] = TIPOS[t]
        s['detalhes']['raca'] = (sub or '').capitalize()
        tam = TAM[re.sub(r'a$', 'o', tam) if tam in ('Média', 'Pequena', 'Minúscula') else tam]
    else:                       # quadro resumido e NPC sem ficha: o livro não informa
        tam = 'peq' if 'Goblin' in nome else 'med'
        if not a['items'] or (bloco and bloco.get('tabela')): s['detalhes']['tipo'] = 'hum'
        else: avisos.append(f'{nome}: sem linha de tipo')
    if s['tracos']['tamanho'] != tam: feito['tamanho'] += 1
    s['tracos']['tamanho'] = tam; tok['width'] = tok['height'] = DIM[tam]
    # perícias que sobraram da ficha-modelo (quadro resumido e NPC sem ficha)
    if not bloco or bloco.get('tabela'):
        for k, p in s['pericias'].items():
            if k in ('inic', 'perc', 'luta') or not a['items']: p['treinado'] = False; p['outros'] = 0
    # imunidades por tipo
    ic = s['tracos']['ic']['value']
    novas = [i for i in IMUNES.get(s['detalhes']['tipo'], []) if i not in ic]
    if novas:
        ic += novas; feito['imunidades'] += 1
        if s['detalhes']['tipo'] == 'mor': s['tracos']['resistencias']['trevas']['imunidade'] = True
    # visão do token
    sentidos = at['sentidos']['value']; vis = tok['sight']
    vis['range'], vis['visionMode'] = (9, 'darkvision') if 'escuro' in sentidos else (0, 'basic')
    tok['detectionModes'] = {'senseAll': {'enabled': True, 'range': 9}} if 'cegas' in sentidos else {}
    if 'escuro' in sentidos or 'cegas' in sentidos: feito['visao'] += 1
    if not a['items']: return
    # itens falsos e texto quebrado
    itens = []
    for it in a['items']:
        desc = it['system'].get('description', {}).get('value', '')
        puro = re.sub('<[^>]+>', '', desc).strip()
        if it['type'] == 'poder' and it['name'] in ('Humanoide', 'Morto-vivo') and puro in ('Média', 'Médio'):
            feito['itens falsos'] += 1; continue
        if it['type'] == 'poder' and it['name'] == 'Recarga' and puro == '.' and itens:
            acao = {'move': 'movimento', 'standard': 'padrão', 'full': 'completa', 'free': 'livre'}.get(it['system']['ativacao'].get('execucao'), 'padrão')
            d = itens[-1]['system']['description']; d['value'] = d['value'].replace('</p>', f' Recarga ({acao}).</p>')
            feito['itens falsos'] += 1; continue
        if it['type'] == 'poder' and it['name'] == 'Krauser' and puro == '.' and itens:
            d = itens[-1]['system']['description']; d['value'] = d['value'].replace('</p>', ' Krauser (usando todas as ações dele para isso).</p>')
            feito['itens falsos'] += 1; continue
        if it['name'] == 'Agarrar Aprimorado Pinças': it['name'] = 'Agarrar Aprimorado'; desc and it['system']['description'].update(value='<p>Pinças.</p>')
        itens.append(it)
    a['items'] = itens
    # CD de cada habilidade
    cds = []
    for it in itens:
        if it['type'] != 'poder': continue
        m = re.search(r'\b(Fort|Ref|Von)\w*\.? CD (\d+)([^).]*)', re.sub('<[^>]+>', ' ', it['system']['description']['value']))
        if m: cds.append((it, m))
    if cds:
        mag = re.search(r'Magias\b[^•]{0,90}?\(CD\s*(\d+)', ' '.join(texto.split()))
        base = int(mag[1]) if mag else collections.Counter(int(m[2]) for _, m in cds).most_common(1)[0][0]
        at['cd'] = base
        for it, m in cds:
            r = it['system'].setdefault('resistencia', {})
            r.update(pericia={'Fort': 'fort', 'Ref': 'refl', 'Von': 'vont'}[m[1]], atributo='', bonus=int(m[2]) - base,
                     txt=f'{m[1]} CD {m[2]}{m[3]}'.strip())
            it.setdefault('flags', {}).setdefault('tormenta20-correcoes', {})['cd'] = int(m[2])
            feito['cd'] += 1
    # ataques
    livro = ataques(texto)
    for per in livro:
        unicos = []
        for n, bonus, dano in livro[per]:
            if chave(n) not in [chave(x[0]) for x in unicos]: unicos.append((n, bonus, dano))
        livro[per] = unicos
    armas = [i for i in itens if i['type'] == 'arma']
    if not armas: return
    per_de = lambda w: w['system']['rolls'][0]['parts'][1][0]
    tem_linha = lambda w, per: chave(w['name']) in [chave(x[0]) for x in livro.get(per, [])]
    for w in armas:                                   # nome com o resto da linha de ataque grudado
        if '+' in w['name'] and '(' in w['name']: w['name'] = w['name'].split('+')[0].strip(); feito['nomes'] += 1
    pares = {}; usadas = set()
    for per in ('luta', 'pont'):
        for n, bonus, dano in livro[per]:
            alvo = [w for w in armas if chave(w['name']) == chave(n) and per_de(w) == per and w['_id'] not in usadas]
            if not alvo:                              # arma à distância que o parser pôs em Luta (ou o contrário)
                alvo = [w for w in armas if chave(w['name']) == chave(n) and w['_id'] not in usadas and not tem_linha(w, per_de(w))]
                if not alvo:                          # nome diferente: "Maça" x "Maças embutidas"
                    alvo = [w for w in armas if w['_id'] not in usadas and not tem_linha(w, per_de(w))
                            and chave(w['name']).split()[0] == chave(n).split()[0]]
                if alvo:
                    alvo = alvo[:1]; alvo[0]['system']['rolls'][0]['parts'][1][0] = per; alvo[0]['name'] = n; feito['pericia da arma'] += 1
                else:                                 # falta na ficha: cria a partir da arma equivalente
                    base = next((w for w in armas if chave(w['name']) == chave(n)), armas[0])
                    w = copy.deepcopy(base); w['name'] = n
                    w['_id'] = hashlib.sha256(f"{a['_id']}|{per}|{n}".encode()).hexdigest()[:16]
                    w['system']['rolls'][0]['parts'][1][0] = per; w['effects'] = []
                    itens.append(w); armas.append(w); alvo = [w]; feito['armas criadas'] += 1
            pares[per, n] = alvo, bonus, dano; usadas |= {w['_id'] for w in alvo}
    lv = nivel(str(at['nd']))
    for per in ('luta', 'pont'):
        if not livro[per]: continue
        primeiro = livro[per][0][1]
        p = s['pericias'][per]; p['treinado'] = True; p.pop('value', None)
        p['outros'] = primeiro - (lv // 2 + s['atributos'][p['atributo']]['base'] + (6 if lv > 14 else 4 if lv > 6 else 2))
        for n, bonus, dano in livro[per]:
            for w in pares[per, n][0]:
                partes = w['system']['rolls'][0]['parts']
                while len(partes) < 3: partes.append(['', '', ''])
                partes[2][0] = str(bonus - primeiro); feito['ataques'] += 1
                d = re.match(r'\s*(\d+d\d+(?:\s*[+-]\s*\d+)?)', dano)
                if d:
                    d = d[1].replace(' ', '')
                    if w['system']['rolls'][1]['parts'][0][0] != d: w['system']['rolls'][1]['parts'][0][0] = d; feito['dano'] += 1
                c = re.match(r'[^,]*,\s*(?:(\d\d)(?:\s*/\s*x(\d))?|x(\d))\b', dano)
                margem, mult = (int(c[1] or 20), int(c[2] or c[3] or 2)) if c else (20, 2)
                if (w['system'].get('criticoM'), w['system'].get('criticoX')) != (margem, mult):
                    w['system'].update(criticoM=margem, criticoX=mult); feito['critico'] += 1
    for w in armas:                                   # arma sem linha no livro (equipamento): só usa a perícia
        partes = w['system']['rolls'][0]['parts']
        if w['_id'] not in usadas:
            while len(partes) < 3: partes.append(['', '', ''])
            if partes[2][0] is None: partes[2][0] = '0'
            avisos.append(f"{nome}: arma sem linha de ataque no livro, mantida: {w['name']} [{per_de(w)}]")

blocos = {}
for f in glob.glob(f'{WORK}/blocks*.json'):
    cod = re.search(r'blocks(\w+)\.json', f)[1]
    for b in json.load(open(f, encoding='utf-8')):
        if b['text']: blocos[cod, b['name']] = b
if not blocos: sys.exit(f'nenhum blocks*.json em {WORK}: rode prep_adventure.py antes')
specs = {json.load(open(f, encoding='utf-8'))['title']: str(json.load(open(f, encoding='utf-8'))['code'])
         for f in glob.glob(str(ROOT / 'scripts/dev/specs/spec*.json'))}
for f in sorted(glob.glob(str(ROOT / 'packs-src/aventuras/*.json'))):
    doc = json.load(open(f, encoding='utf-8'))
    cod = next((c for t, c in specs.items() if doc['name'].endswith(t)), None) or Path(f).name.split('-')[0]
    for a in doc.get('actors', []):
        b = blocos.get((cod, a['name']))
        if a['items'] and not b: avisos.append(f"{doc['name']} / {a['name']}: sem bloco")
        corrigir(a, b)
    Path(f).write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding='utf-8')
print(dict(feito)); print(len(avisos), 'avisos'); print('\n'.join(sorted(set(avisos))))
