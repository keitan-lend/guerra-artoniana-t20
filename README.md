# Guerra Artoniana (Jornada Heroica Tormenta20) para Foundry VTT

![Foundry v14](https://img.shields.io/badge/foundry-v14-green)

Módulo para o sistema [Tormenta20](https://gitlab.com/vizael/Tormenta20/) no [Foundry Virtual Tabletop](https://foundryvtt.com/) com o material de apoio da campanha **Guerra Artoniana**, publicada pela Jambô no livro *Jornada Heroica: Guerra Artoniana*: atores (NPCs e criaturas), tokens, cenas e handouts, organizados por aventura.

> [!IMPORTANT]
> **Projeto de fã, sem fins lucrativos e sem vínculo com a editora.**
> Tormenta 20 é propriedade da [Jambô Editora](https://jamboeditora.com.br/).
> Este módulo não substitui o livro.
>
> **Caso solicitado pela editora esse módulo será tirado do ar imediatamente!**

## Versão
Versão atual: **0.6.2** (veja o `CHANGELOG.md`).

## Instalação

1. Na tela inicial do Foundry, abra **Add-on Modules** e clique em **Install Module**.
2. Cole a URL do manifesto no campo **Manifest URL**:

   ```
   https://github.com/keitan-lend/guerra-artoniana-t20/releases/latest/download/module.json
   ```

3. Clique em **Install**, abra o seu mundo de Tormenta20 e ative o módulo em **Manage Modules**.

Instalação manual: baixe o `module.zip` da [última release](https://github.com/keitan-lend/guerra-artoniana-t20/releases/latest) e descompacte em `Data/modules/guerra-artoniana-t20/`.

## Compatibilidade

- Foundry VTT: v14.
- Sistema: Tormenta20 1.6.7 (que também só roda no Foundry v14).

## O que tem aqui

O módulo traz três compêndios, agrupados na pasta **Guerra Artoniana** da barra de compêndios:

| Compêndio | Tipo | Conteúdo |
|---|---|---|
| Guerra Artoniana - Aventuras | Adventure | uma entrada por aventura, com atores, cenas e handouts |
| Extras: Raças, Distinções, Poderes, Itens, Magias e Parceiros | Item | o que o livro traz para os jogadores usarem (parceiros, poderes, acessórios e armas) |
| Extras: Melhorias e Materiais | Efeito | reservado para melhorias de arma e materiais especiais (ainda vazio) |

### Como fica depois de importar uma aventura

As pastas do Foundry são separadas por tipo de documento, então a mesma árvore aparece em cada aba:

- **Atores:** Guerra Artoniana / 01 - Olhos na Escuridão / *(fichas)*
- **Cenas:** Guerra Artoniana / 01 - Olhos na Escuridão / *(uma cena por local de batalha)*
- **Diários:** Guerra Artoniana / 01 - Olhos na Escuridão / *(ilustrações do livro)*

Os tokens ficam nos arquivos do módulo (`assets/aventura-NN/tokens/`) e são usados pelas fichas.

As **cenas vêm vazias**, sem imagem de fundo e com a grade padrão de 300 px: o livro não traz mapas de batalha como imagem, então o mestre adiciona o fundo depois. As fichas de criaturas e NPCs do livro básico do Tormenta20 citadas pelas aventuras (Troll das Cavernas, Soldado Purista, Ogro etc.) também estão incluídas. NPCs sem ficha no livro entram só com nome e imagem.

### Extras para quem mestra outras aventuras

Os Extras são compêndios independentes das aventuras. Para usar só eles, abra o compêndio, arraste o que quiser para a ficha ou use **Importar tudo**, e não importe nenhuma aventura. Subpastas: Parceiros, Poderes e Itens.

### Aventuras

A campanha tem 20 aventuras, em 23 capítulos (13a, 13b, 13c, 19a e 19b são variantes). As aventuras 08, 09 e 10 fazem parte do Interlúdio e a 10 reúne as três histórias de *A Trinca*.

| # | Aventura | Situação |
|---|---|---|
| 01 | Olhos na Escuridão | 9 atores, 3 cenas, 2 handouts |
| 02 | O Gabinete do Coronel Wortric | 4 atores, 2 cenas, 2 handouts |
| 03 | A Batalha de Karst | 9 atores, 5 cenas, 1 handouts |
| 04 | O Torneio dos Lordes | 10 atores, 3 cenas, 2 handouts |
| 05 | Confusão na Grande Valkaria | 13 atores, 4 cenas, 2 handouts |
| 06 | O Retorno da Rainha | 8 atores, 3 cenas, 2 handouts |
| 07 | O Castelo do Leão | 7 atores, 4 cenas, 3 handouts |
| 08 | Nós Somos os Campeões | 0 atores, 0 cenas, 1 handouts |
| 09 | Viva Svalas Livre! | 0 atores, 0 cenas, 2 handouts |
| 10 | A Trinca | 16 atores, 6 cenas, 0 handouts |
| 11 | A Queda de Shivara | 7 atores, 5 cenas, 2 handouts |
| 12 | A Batalha de Svalas | 9 atores, 4 cenas, 1 handouts |
| 13a | A Batalha de Norm | 16 atores, 5 cenas, 1 handouts |
| 13b | A Batalha de Hippiontar | 17 atores, 6 cenas, 1 handouts |
| 13c | A Batalha de Zakharin | 13 atores, 4 cenas, 1 handouts |
| 14 | Entre o Cetro e a Fogueira | 10 atores, 8 cenas, 1 handouts |
| 15 | Malditos Nobres! | 8 atores, 3 cenas, 3 handouts |
| 16 | A Batalha do Iörvaen | 9 atores, 5 cenas, 3 handouts |
| 17 | Ecos do Passado | 6 atores, 4 cenas, 1 handouts |
| 18 | Fantasma de Aço | 2 atores, 2 cenas, 1 handouts |
| 19a | Reino dos Monstros | 6 atores, 5 cenas, 2 handouts |
| 19b | Reino Sombrio | 8 atores, 7 cenas, 1 handouts |
| 20 | O Cerco de Valkaria | 4 atores, 5 cenas, 2 handouts |

Total: 191 atores, 93 cenas, 37 handouts.

## O que NÃO tem aqui

O texto das aventuras. Este módulo é só o apoio de VTT: **é necessário ter o livro** *Jornada Heroica: Guerra Artoniana* para mestrar a campanha. Considere apoiar a [Jambô Editora](https://jamboeditora.com.br/), e é preciso ter o Livro Básico de Tormenta20.

Tokens e ilustrações são extraídos do livro da Jambô Editora. Este é um projeto independente de fãs, não afiliado à Jambô nem à equipe do sistema Tormenta20 para Foundry.

## Créditos

Estrutura, scripts e processo de criação derivados do módulo [duelo-de-dragoes-t20](https://github.com/keitan-lend/duelo-de-dragoes-t20). O processo está descrito em `docs/GUIA-CRIACAO-DE-CAMPANHAS.md`.

## Desenvolvimento

```bash
python scripts/extract-images.py livro.pdf docs/capitulos-blocos-detectados.json assets   # tokens e ilustrações do PDF; requer poppler e pillow
python scripts/dev/prep_adventure.py scripts/dev/specs/specNN.json                        # recorta as fichas do PDF (blocksNN.json, cfgNN.json)
node scripts/dev/statblock-harness/build.mjs blocksNN.json actorsNN.json NN               # fichas pelo parser do Tormenta20 1.6.7 (ajuste SYS em env.mjs)
python scripts/dev/make_adventure.py cfgNN.json && python scripts/dev/normalize_ids.py    # documento Adventure e ids únicos
python scripts/dev/corrigir_fichas.py    # ataques, CD, tamanho, tipo, visão e imunidades conforme o texto do livro (usa os blocksNN.json)
python scripts/dev/make_extras.py                                                         # parceiros, poderes e itens (Extras)
python scripts/build-packs.py   # packs-src/  ->  packs/   (compila os compêndios; sem Node)
# alternativa com a CLI oficial:  npm install && npm run pack
python scripts/check-assets.py   # confere se todas as imagens usadas pelas aventuras existem em assets/
python scripts/dev/revisar.py    # revisão: integridade, imagens, ids e cobertura dos encontros
npm run unpack    # packs/      ->  packs-src/   (extrai depois de editar no Foundry)
```

- `packs-src/` guarda o compêndio em JSON, para o Git mostrar o que mudou.
- `assets/` guarda tokens e ilustrações em WebP.
- `docs/REVISAR.md` lista o que ficou para conferir; `docs/CONTEUDO.md` e `docs/TOKENS-SEM-USO.md` resumem o conteúdo.
- `originais/` é para o PDF do livro e está no `.gitignore`: **não deve ir para o Git**.
- Para publicar: `git tag v0.5.1 && git push --tags`. O GitHub Actions compila o compêndio e cria a release com `module.json` e `module.zip`.
