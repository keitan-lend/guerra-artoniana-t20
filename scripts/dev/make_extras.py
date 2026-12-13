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

def tok(adv, slug): return f'{MOD}/assets/aventura-{adv}/tokens/{slug}.webp'
def parceiro(nome, tipo, img, fonte, extra='', effects=(), sort=0):
    d = (f'<p>{nome.split(" (")[0]} é um <strong>parceiro {tipo}</strong> (Tormenta20, p. 260).</p>' + (f'<p>{extra}</p>' if extra else ''))
    return poder(nome, d, fonte, 'geral', 'Parceiros', fp, img, effects=effects, sort=sort)
def ef(nome, img, changes): return [(nome, img, changes)]
PARC = [
 parceiro('Almuth (Parceiro)', 'atirador veterano', tok('01', 'almuth-benkhart'), 'Guerra Artoniana, Aventura 6', 'Almuth, a Taverneira, torna-se parceira se o personagem passar em um teste de perícia social (CD 25; exceto Intimidação) ao beber com ela nas ruínas de Karst.', sort=400000),
 parceiro('Loras (Parceiro)', 'ajudante veterano', f'{MOD}/assets/aventura-03/tokens/p051-03.webp', 'Guerra Artoniana, Aventura 6', 'Loras, a Castelã, fornece +2 em Iniciativa, Reflexos e Vontade (um teste de Atuação ou Diplomacia para animá-la, nas ruínas de Karst).',
          effects=ef('Loras (Parceiro)', 'icons/svg/mystery-man.svg', [('system.pericias.inic.bonus', 2), ('system.pericias.refl.bonus', 2), ('system.pericias.vont.bonus', 2)]), sort=410000),
 parceiro('Isilgro (Parceiro)', 'médico veterano', tok('01', 'isilgro-coracao-de-ouro'), 'Guerra Artoniana, Aventura 6', 'O tesoureiro torna-se parceiro se, depois de ajudá-lo a cavar, o personagem recusar o dinheiro (Diplomacia ou Enganação CD 25).', sort=420000),
 parceiro('Phryxos (Parceiro)', 'guardião veterano', tok('01', 'phryxos-filho-de-goblin'), 'Guerra Artoniana, Aventura 6', 'Phryxos, o Guarda-Costas, torna-se parceiro se o personagem treinar com ele sobre os muros do castelo e passar em Luta ou Pontaria (CD 25).', sort=430000),
 parceiro('Lasus (Parceiro)', 'destruidor veterano', tok('01', 'lasus-de-gallien'), 'Guerra Artoniana, Aventura 6', 'Lasus, o Alquimista, torna-se parceiro se o personagem pescar com ele no barco e passar em Sobrevivência ou Conhecimento (CD 25).', sort=440000),
 parceiro('Nargom (Parceiro)', 'veterano', tok('06', 'nargom-mandibula'), 'Guerra Artoniana, p. 94',
          'Fornece +2 em Enganação, Pilotagem e testes de resistência (por seu famoso instinto de preservação). Sempre que os personagens entram em combate, há 50% de chance de ele sumir misteriosamente e voltar depois com alguma desculpa.',
          effects=ef('Nargom (Parceiro)', tok('06', 'nargom-mandibula'), [('system.pericias.enga.bonus', 2), ('system.pericias.pilo.bonus', 2), ('system.pericias.fort.bonus', 2), ('system.pericias.refl.bonus', 2), ('system.pericias.vont.bonus', 2)]), sort=450000),
 parceiro('Lothar (Parceiro)', 'escudeiro', tok('06', 'lothar'), 'Guerra Artoniana, p. 99',
          'Fornece +2 na Defesa e permite que o personagem use o poder Golpe Divino como um paladino de 1º nível; se o personagem já possui esse poder, o custo para ativá-lo diminui em 1 PM. Só se torna parceiro após o tratamento prestado pelo grupo (teste estendido de Cura CD 25).',
          effects=ef('Lothar (Parceiro)', tok('06', 'lothar'), [('system.attributes.defesa.bonus', 2)]), sort=460000),
 parceiro('Senhor Porrada (Parceiro)', 'fortão mestre', tok('06', 'senhor-porrada'), 'Guerra Artoniana, Aventura 6', 'O orc clérigo acompanha o grupo se convencido (Diplomacia CD 20 quando o grupo já tem mais de dois parceiros).', sort=470000),
 parceiro('Iskandor (Parceiro)', 'parrudo veterano', tok('10', 'iskandor'), 'Guerra Artoniana, p. 134', 'Apenas durante a aventura A Trinca: +2 em todos os testes de perícias baseadas em Força e +1d12 em uma rolagem de dano corpo a corpo por rodada (o +1d12 não é automático).',
          effects=ef('Iskandor (Parceiro)', tok('10', 'iskandor'), [('system.pericias.atle.bonus', 2), ('system.pericias.luta.bonus', 2)]), sort=480000),
]
docs += PARC
for old in list(OUT.glob('item-*.json')) + list(OUT.glob('pasta-*.json')): old.unlink()
for d in docs:
    p = ('pasta-' if d['_key'].startswith('!folders!') else 'item-') + slug(d['name']) + f"_{d['_id']}.json"
    (OUT / p).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(docs), 'documentos em', OUT)
