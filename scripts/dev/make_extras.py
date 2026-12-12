"""Gera os Extras (itens do compêndio extras-itens) da Guerra Artoniana em packs-src/extras-itens/.
Uso: python scripts/dev/make_extras.py   (reescreve os arquivos item-*.json e pasta-*.json)"""
import hashlib, json, re, unicodedata
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent.parent / 'packs-src' / 'extras-itens'
MOD = 'modules/guerra-artoniana-t20'
def sid(*parts):
    h = hashlib.sha256('|'.join(parts).encode()).digest(); a = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    return ''.join(a[b % 62] for b in h[:16])
def slug(t): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t.lower()).encode('ascii', 'ignore').decode()).strip('-')
STATS = {'coreVersion': '14.370', 'systemId': 'tormenta20', 'systemVersion': '1.6.7', 'createdTime': None, 'modifiedTime': None, 'lastModifiedBy': None, 'compendiumSource': None, 'duplicateSource': None, 'exportSource': None}
def folder(name, sort):
    i = sid('pasta', name)
    return i, {'_key': f'!folders!{i}', 'type': 'Item', 'folder': None, 'name': name, 'color': '#6b0606', 'sorting': 'a', 'description': '', 'flags': {}, '_stats': dict(STATS), '_id': i, 'sort': sort}
def effect(item_id, name, img, changes, disabled=False):
    eid = sid('efeito', item_id, name)
    return {'origin': f'Item.{item_id}', 'tint': '#ffffff', 'flags': {'tormenta20': {}}, 'duration': {'value': None, 'units': 'seconds', 'expiry': None, 'expired': False},
            'disabled': disabled, '_id': eid, 'transfer': True, '_stats': dict(STATS), 'name': name, 'img': img, 'type': 'base',
            'system': {'changes': [{'key': k, 'value': v, 'priority': None, 'type': 'add', 'phase': 'initial'} for k, v in changes], 'targets': [], 'status': None, 'onuse': False,
                       'abilityUse': {'description': '', 'automatic': False, 'aumenta': False, 'custo': 0, 'names': [], 'types': ['self']}, 'aura': {'isAura': False, 'range': 0}, 'identifier': '', 'upgrade': {'type': None, 'itemType': []}},
            'description': '', 'statuses': [], 'sort': 0, 'start': None, 'showIcon': 1, 'folder': None, '_key': f'!items.effects!{item_id}.{eid}'}
def poder(name, desc, source, tipo, subtipo, folder_id, img, effects=(), execucao='passive', custo=0, units='inst', sort=0):
    i = sid('item', name)
    return {'name': name, 'type': 'poder', 'img': img, 'effects': [effect(i, *e) if len(e) == 3 else effect(i, *e) for e in effects], 'flags': {},
            'system': {'description': {'value': desc, 'unidentified': ''}, 'source': source,
                       'ativacao': {'execucao': execucao, 'custo': custo, 'qtd': '', 'condicao': '', 'special': ''}, 'duracao': {'value': 0, 'units': units, 'special': ''},
                       'range': {'value': None, 'units': ''}, 'efeito': '', 'alcance': 'none', 'area': '', 'resistencia': {'pericia': '', 'atributo': '', 'bonus': 0, 'txt': ''}, 'rolls': [],
                       'tipo': tipo, 'subtipo': subtipo, 'chatFlavor': '', 'origin': '', 'tags': [], 'chatGif': '', 'rolltags': [], 'automationtags': []},
            '_stats': dict(STATS), 'folder': folder_id, 'ownership': {'default': 0}, 'sort': sort, '_id': i, '_key': f'!items!{i}'}
fp, pasta_parc = folder('Parceiros', 500000); fq, pasta_pod = folder('Poderes', 0)
KADEEN_IMG = f'{MOD}/assets/aventura-05/tokens/kadeen.webp'
docs = [pasta_parc, pasta_pod,
 poder('Kadeen (Parceiro)',
  '<p>Kadeen, o Menino Mágico, é um jovem qareen bardo e inventor da "Orquestra Vazia". É um <strong>parceiro veterano</strong> (Tormenta20, p. 260) que fornece <strong>+2 em Atuação e Conhecimento</strong> e <strong>+2 pontos de mana</strong>.</p>'
  '<p>Ele evolui junto com o grupo: quando os heróis alcançarem o 11º nível, torna-se um parceiro mestre e os bônus sobem para +4 (edite o efeito passivo).</p>'
  '<p><em>Como recrutar:</em> o personagem que acompanhou Lady Ayleth no dueto faz um teste de Atuação (CD 20) contando de forma épica a jornada do grupo.</p>',
  'Guerra Artoniana, p. 81', 'geral', 'Parceiros', fp, KADEEN_IMG,
  effects=[('Kadeen (Parceiro)', KADEEN_IMG, [('system.pericias.atua.bonus', 2), ('system.pericias.conh.bonus', 2), ('system.attributes.pm.bonus.total', 2)])], sort=100000),
 poder('Miyashi-Do',
  '<p>Depois de uma aventura inteira lidando com artistas marciais e brigas de rua e do treinamento de Kasumi, o personagem aprende movimentos novos e técnicas de proteção.</p>'
  '<p><strong>Escolha um</strong> dos bônus abaixo e ative apenas o efeito correspondente (os quatro vêm desativados):</p>'
  '<ul><li>+2 na Defesa (apenas se estiver sem armadura);</li><li>+2 em Acrobacia;</li><li>+2 em Iniciativa;</li><li>+2 em Reflexos.</li></ul>'
  '<p>Além disso, se atender aos pré-requisitos, o personagem pode adquirir o poder Caminho da Mão Vazia.</p>',
  'Guerra Artoniana, p. 85', 'geral', 'Kasumi', fq, 'icons/svg/combat.svg',
  effects=[('Miyashi-Do: +2 na Defesa (sem armadura)', 'icons/svg/shield.svg', [('system.attributes.defesa.bonus', 2)], True),
           ('Miyashi-Do: +2 em Acrobacia', 'icons/svg/combat.svg', [('system.pericias.acro.bonus', 2)], True),
           ('Miyashi-Do: +2 em Iniciativa', 'icons/svg/combat.svg', [('system.pericias.inic.bonus', 2)], True),
           ('Miyashi-Do: +2 em Reflexos', 'icons/svg/combat.svg', [('system.pericias.refl.bonus', 2)], True)], sort=200000),
 poder('Caminho da Mão Vazia',
  '<p>Você pode gastar uma ação de movimento e 1 PM para fazer uma coreografia que parece uma dança, mas esconde técnicas que o preparam para a luta. Até o fim da cena, sempre que faz um teste de ataque desarmado, você rola dois dados e usa o melhor resultado.</p>'
  '<p><strong>Pré-requisitos:</strong> habilidade Briga ou Estilo Desarmado, Sab 1, ser treinado por Kasumi.</p>',
  'Guerra Artoniana, p. 85', 'combate', '', fq, 'icons/svg/combat.svg', execucao='move', custo=1, units='scene', sort=300000)]
for old in list(OUT.glob('item-*.json')) + list(OUT.glob('pasta-*.json')): old.unlink()
for d in docs:
    p = ('pasta-' if d['_key'].startswith('!folders!') else 'item-') + slug(d['name']) + f"_{d['_id']}.json"
    (OUT / p).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(docs), 'documentos em', OUT)
