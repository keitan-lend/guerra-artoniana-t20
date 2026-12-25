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
 parceiro('Shivara I (Parceira)', 'mestra especial', 'icons/svg/mystery-man.svg', 'Guerra Artoniana, p. 148',
          'A Rainha-Imperatriz Shivara I do Reinado. Você recebe Defesa +4 e, ao fazer um teste de Diplomacia, Guerra, Nobreza ou Vontade, rola dois dados e usa o melhor. Soma o Carisma dela (9) ao seu e, uma vez por rodada, ao fazer a ação agredir, pode gastar 3 PM para fazer um ataque adicional. No início de cada cena de combate, você e seus aliados em alcance médio recebem +5 em testes de perícia e 2d6 PM temporários.',
          effects=ef('Shivara I (Parceira)', 'icons/svg/mystery-man.svg', [('system.attributes.defesa.bonus', 4)]), sort=500000),
 parceiro('Dondala (Parceira)', 'veterana especial', tok('11', 'dondala'), 'Guerra Artoniana, p. 149',
          'Você recebe +4 em testes de Percepção e Sobrevivência no subterrâneo (efeito desativado; ative no subterrâneo) e 20 PM adicionais, e pode lançar Armadura Arcana, Flecha Ácida e Controlar Terra (use o atributo-chave; se não tiver, Sabedoria).',
          effects=[('Dondala (Parceira): +20 PM', tok('11', 'dondala'), [('system.attributes.pm.bonus.total', 20)]),
                   ('Dondala (Parceira): +4 Percepção e Sobrevivência (subterrâneo)', tok('11', 'dondala'), [('system.pericias.perc.bonus', 4), ('system.pericias.sobr.bonus', 4)], True)], sort=510000),
 parceiro('Aeripharian (Parceiro)', 'magivocador e ajudante (Conhecimento, Misticismo e Ofício [alquimista]) veterano', tok('17', 'aeripharian'), 'Guerra Artoniana, p. 290', 'Elfo sábio e professor de magia da Academia Arcana, que acompanha o grupo para resgatar Shivara.', sort=520000),
 parceiro('Drannor Divinauta (Parceiro)', 'médico mestre e atirador veterano', tok('18', 'drannor-divinauta'), 'Guerra Artoniana, p. 307', 'Expande a magia de suspensão cronomântica ao personagem aliado, dispensando o escafandro. Se sobreviver ao ataque do Fantasma de Aço e o braço for curado, torna-se também atirador mestre.', sort=530000),
 parceiro('Iskandor (Parceiro)', 'parrudo veterano', tok('10', 'iskandor'), 'Guerra Artoniana, p. 134', 'Apenas durante a aventura A Trinca: +2 em todos os testes de perícias baseadas em Força e +1d12 em uma rolagem de dano corpo a corpo por rodada (o +1d12 não é automático).',
          effects=ef('Iskandor (Parceiro)', tok('10', 'iskandor'), [('system.pericias.atle.bonus', 2), ('system.pericias.luta.bonus', 2)]), sort=480000),
]
docs += PARC
fi, pasta_itens = folder('Itens', 700000); docs.append(pasta_itens)
def equip(name, desc, source, img, espacos=1, effects=(), sort=0, tipo='acessorio'):
    i = sid('item', name)
    return {'folder': fi, 'name': name, 'type': 'equipamento', '_id': i, 'img': img, 'effects': [effect(i, *e) for e in effects],
            'system': {'description': {'value': desc, 'unidentified': ''}, 'source': source, 'equipado': False, 'equipado2': {'slot': 0, 'type': 'body'}, 'carregado': True, 'peso': 0, 'espacos': espacos, 'qtd': 1, 'preco': 0,
                       'pv': {'value': 3, 'min': 0, 'max': 3}, 'rd': 0, 'tipo': tipo, 'armadura': {'value': 0, 'penalidade': 0, 'maxAtr': 0}, 'origin': '', 'tags': [], 'rolltags': [], 'chatFlavor': '', 'chatGif': '',
                       'ativacao': {'custo': 0, 'condicao': '', 'execucao': '', 'qtd': '', 'special': ''}, 'upgrades': {'melhoria1': '', 'melhoria2': '', 'melhoria3': '', 'melhoria4': '', 'material': '', 'encanto1': '', 'encanto2': '', 'encanto3': ''},
                       'melhorias': {}, 'encantos': {}, 'enableAutoUpgrades': False, 'rolls': []},
            '_stats': dict(STATS), 'sort': sort, 'ownership': {'default': 0}, 'flags': {}, '_key': f'!items!{i}'}
def arma_modelo(name, desc, source, img, dano, critm, critx, alcance, preco, sort):
    import copy
    w = copy.deepcopy(json.load(open(Path(__file__).resolve().parent / 'modelo-arma.json', encoding='utf-8')))
    i = sid('item', name); s_ = w['system']
    w.update({'_id': i, 'name': name, 'img': img, 'folder': fi, 'sort': sort, '_key': f'!items!{i}', 'effects': [], 'ownership': {'default': 0}, '_stats': dict(STATS)})
    s_.update({'description': {'value': desc, 'unidentified': ''}, 'source': source, 'criticoM': critm, 'criticoX': critx, 'alcance': alcance, 'proficiencia': 'fogo', 'preco': preco, 'espacos': 1, 'equipado': False})
    for r in s_['rolls']:
        if r['type'] == 'dano': r['parts'][0][0] = dano
    return w
docs += [
 arma_modelo('Pistola-Tambor', '<p>Arma de fogo com um tambor giratório que armazena 4 munições. O tambor é parte de um mecanismo complexo e conta como uma melhoria para a arma. Recarregar uma pistola-tambor é uma ação completa. Arma de Fogo, à distância, uma mão, perfuração.</p>', 'Guerra Artoniana, p. 277', 'icons/svg/sword.svg', '2d6', 19, 3, 'short', 2100, 730000),
 equip('Vassoura do Contra', '<p>Vassoura voadora que sempre voa para o lado oposto ao pretendido por quem a usa. Um teste de Misticismo (CD 25) revela o segredo e permite controlá-la normalmente; mesmo sem ele, é possível enganá-la movendo-se na direção oposta (Enganação CD 25).</p>', 'Guerra Artoniana, p. 237', 'icons/svg/item-bag.svg', tipo='esoterico', sort=740000),
 parceiro('Knox Quíron (Parceiro)', 'veterano', 'icons/svg/mystery-man.svg', 'Guerra Artoniana, Aventura 13b',
          'Ginete eleghariano, campeão da Grande Final das Corridas de Cavalo. Fornece +2 em Cavalgar, Percepção e Sobrevivência e +2 em testes de resistência de um personagem montado (o bônus de resistência só vale montado; ative-o manualmente).',
          effects=ef('Knox Quíron (Parceiro)', 'icons/svg/mystery-man.svg', [('system.pericias.cava.bonus', 2), ('system.pericias.perc.bonus', 2), ('system.pericias.sobr.bonus', 2)]), sort=490000),
 poder('Hippion (Parceiro)', '<p>Hippion, o Deus Menor dos Cavalos, é um <strong>parceiro montaria Grande mestre</strong> (Tormenta20, p. 260). Só aceita ser montado por personagens que julgue dignos e que tenham o poder Ginete (quem o alcança na corrida recebe o poder concedido Ginete Altivo, que cumpre o pré-requisito).</p>'
  '<p>Seu deslocamento muda para 24m, o personagem recebe duas ações de movimento extras por turno (apenas para se deslocar) e soma a Força de Hippion (+10) à sua.</p>',
  'Guerra Artoniana, Aventura 13b', 'geral', 'Montaria', fp, f'{MOD}/assets/aventura-13b/tokens/hippion.webp', sort=495000),
 poder('Ginete Altivo (Dádiva de Hippion)', '<p>Enquanto está montado sobre um cavalo, você recebe +2 em testes de ataque e em Cavalgar. Além disso, passa automaticamente em testes de Cavalgar para não cair do cavalo ao sofrer dano e não sofre penalidades para atacar à distância ou lançar magias quando montado em cavalos.</p><p>Este poder conta como o poder Ginete para efeitos de pré-requisitos de outras habilidades.</p>',
  'Guerra Artoniana, p. 192', 'concedido', '', fq, 'icons/svg/combat.svg', effects=[('Ginete Altivo: +2 em Cavalgar', 'icons/svg/combat.svg', [('system.pericias.cava.bonus', 2)])], sort=350000),
 equip('Madeixa de Hippion', '<p>Esta madeixa pode ser vestida junto ao corpo, presa em um colar ou pulseira, ou amarrada a uma peça de roupa. Fornece +5 em Adestramento, Atletismo e Cavalgar. 1 espaço. <strong>Artefato.</strong></p>', 'Guerra Artoniana, p. 192', 'icons/svg/item-bag.svg',
       effects=[('Madeixa de Hippion', 'icons/svg/item-bag.svg', [('system.pericias.ades.bonus', 5), ('system.pericias.atle.bonus', 5), ('system.pericias.cava.bonus', 5)])], sort=710000),
 equip('Braço Metálico de Ivan Zogarov', '<p>Prótese mágica que pode substituir o braço esquerdo de um personagem, por meio de uma cirurgia (teste de Cura, ou Ofício [artesão] para um recipiente golem, CD 30). Concede redução de dano 5, +2 em testes de ataque e rolagens de dano corpo a corpo e aumenta o dano desarmado em um passo. É um item vestido e ocupa 2 espaços.</p>'
  '<p><strong>Sinergia Braçal:</strong> se o mesmo personagem tiver também o braço de gelo eterno do Coronel Reggar Wortric (direito), o bônus em Força do braço de gelo sobe para +4 e o aumento do dano desarmado passa a dois passos.</p>', 'Guerra Artoniana, p. 184', 'icons/svg/item-bag.svg', espacos=2, sort=720000),
]
def keenn(nome, texto, sort, **kw):
    return poder(nome, texto, 'Guerra Artoniana, p. 12', 'concedido', '', fq, 'icons/svg/combat.svg', sort=sort, **kw)
docs += [
 keenn('Aura Bélica', '<p>Gastando 2 PM, você cria uma aura de 9m de raio que dura até o fim da cena. Quem entra nela ou começa o turno dentro dela faz um teste de Vontade (CD Car; +5 para quem segue um código de não violência). Se falhar, deve fazer ao menos uma ação hostil, se puder, contra a criatura de atitude mais baixa em relação a ela (em empate, a mais próxima). Quem passa percebe o que houve e fica imune por um dia.</p>', 360000, custo=2, units='scene'),
 keenn('Cura Desafiadora', '<p>Ao lançar uma magia de cura, você pode gastar +2 PM para que isso não viole suas Obrigações &amp; Restrições.</p>', 370000),
 keenn('Desprezar Cura', '<p>Você recebe +2 em testes de ataque e rolagens de dano com armas e redução de dano 2; os valores aumentam em +1 a cada patamar acima de iniciante. Você não recupera PV por nenhum efeito, exceto descanso. Os bônus não são automáticos.</p>', 380000),
 keenn('Sede de Batalha', '<p>Em combate, você ganha 1 PM temporário no início de cada turno seu, até um máximo por cena igual ao seu nível. Combate é qualquer situação de violência real; luta controlada contra um amigo não conta.</p>', 390000),
]
for old in list(OUT.glob('item-*.json')) + list(OUT.glob('pasta-*.json')): old.unlink()
for d in docs:
    p = ('pasta-' if d['_key'].startswith('!folders!') else 'item-') + slug(d['name']) + f"_{d['_id']}.json"
    (OUT / p).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(docs), 'documentos em', OUT)
