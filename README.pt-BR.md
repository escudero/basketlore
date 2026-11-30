# basketlore: quem compra fralda também compra cerveja?

🌐 [English](README.md) · **Português (Brasil)**

**A história mais famosa da ciência de dados no varejo, conferida em 420 mil cestas reais.**
Todo curso de dados conta: uma loja descobriu que quem compra fralda também compra cerveja. Este estudo procura o par em dois datasets públicos, mostra o que de fato vai junto com a fralda e confere se as regras de "comprado junto" do primeiro semestre ainda valem no fim do ano.

> Um estudo pessoal de **Claudio Escudero** ([claudioescudero.com](https://claudioescudero.com) · [linkedin.com/in/claudioescudero](https://www.linkedin.com/in/claudioescudero/)). Não é um produto nem uma biblioteca.

<p align="center"><img src="docs/media/hero.png" width="760" alt="Gráfico de barras: o que vai com a fralda. Lenço umedecido e cuidados do bebê 10 vezes mais que o acaso, cuidados infantis 9,3, fórmula infantil 7,0, papinha 7,0, recarga de celular 3,5 ... cerveja 0,8 vez, posição 133 de 185"></p>
<sub>O que há nas 2.618 cestas com fralda, comparado com cestas do mesmo tamanho sem ela. A cerveja fica na posição 133 de 185, abaixo do acaso. Dados: The Complete Journey (84.51°), um ano, 2.467 casas.</sub>

## Em resumo

**A pergunta.** Diz a lenda que uma rede encontrou cerveja e fralda na mesma cesta, entre 17h e 19h, e pôs as duas lado a lado. O par aparece em dados reais de compra? E o que os dados dizem que se compra junto de verdade?

- ❌ **A lenda não apareceu.** No The Complete Journey, 144 cestas tinham as duas, onde o acaso dá **177**: **0,81×** (intervalo de 95% de 0,63 a 1,01). No Instacart, 13 contra 19. Também não apareceu entre 17h e 19h (22 contra 23) nem nas casas com crianças (48 contra 54).
- ✅ **As mesmas casas compram as duas, em idas diferentes.** 66% das casas que compram fralda também compram cerveja ao longo do ano, contra 49% das outras. O par é da família, não da cesta.
- ✅ **O que vai com a fralda é o corredor do bebê:** lenço umedecido 10×, cuidados infantis 9×, fórmula e papinha 7×. A cerveja vai com vinho, destilados e charuto.
- ✅ **As regras mais fortes são reais.** As 50 regras de maior lift de janeiro a junho se repetiram todas de outubro a dezembro (**100%**, ainda 5,7× acima do acaso), e as 50 do Instacart também. O baseline, uma regra escolhida ao acaso, se repete 24% das vezes.
- ❌ **Duas medidas de livro enganam.** Ordenando pela **confiança**, só **16%** do top 50 se repetiu; sem um mínimo de cestas, o lift escolhe coincidências: dos 50 pares de maior lift vistos em pelo menos 2 cestas, **42%** se repetiram.
- ❌ **O lift comum diz que tudo tem relação:** 99,8% das 337.890 regras têm lift acima de 1, porque a compra grande da semana tem um pouco de tudo.

**Palavras usadas aqui:** o estudo é uma **market basket analysis** com **regras de associação**. Uma **cesta** é uma ida à loja (ou um pedido do Instacart), vista como o conjunto de **categorias** de produto que tem (cerveja, fralda, ração de gato...). Uma **regra** "A → B" diz que as cestas com A costumam ter B. **Suporte** é a fração das cestas com A e B; **confiança** é a fração das cestas com A que também têm B; **lift** é quantas vezes A e B aparecem juntos a mais do que se fossem independentes (1 = acaso). O **lift corrigido pelo tamanho** compara as cestas com A só com cestas que têm o mesmo número de outros itens, para que a compra grande não conte como relação. Uma regra **se repetiu** se, três meses depois (um **holdout temporal**), ainda estava acima do acaso com 95% de confiança. A **validação** (julho a setembro) é onde se escolheram a medida e o suporte mínimo; o **teste** (outubro a dezembro, que não entrou em nenhuma escolha) mede os resultados mostrados aqui.

## Como funciona

```mermaid
flowchart LR
    D["The Complete Journey<br/>Instacart"] --> P["Cestas de<br/>categorias"]
    P --> L["A lenda<br/>cerveja + fralda vs acaso"]
    P --> M["jan-jun<br/>Apriori / FP-Growth / Eclat"]
    M --> R["Regras A → B<br/>suporte, confiança, lift..."]
    R --> V["jul-set<br/>escolhe medida e suporte"]
    V --> T["out-dez<br/>o top 50 se repetiu?"]
```

1. **Baixar.** O The Complete Journey (2.469 casas, um ano de uma rede de supermercados dos EUA, com hora da compra e dados da casa) e uma amostra do Instacart (282 mil pedidos), cerca de 170 MB.
2. **Cestas.** Cada ida vira um conjunto de categorias (297 no The Complete Journey, 132 corredores no Instacart). Cupons, combustível e depósito de garrafa ficam de fora. Cada cesta ganha um período: janeiro a junho para achar as regras, julho a setembro para a validação, outubro a dezembro para o teste. O Instacart não tem datas, então as regras saem dos pedidos antigos e são conferidas no último pedido de cada cliente, metade para validação e metade para teste.
3. **A lenda.** Contar as cestas com fralda, com cerveja e com as duas e comparar com o acaso, no ano todo, entre 17h e 19h e por tipo de casa. Os intervalos vêm de um **bootstrap por casa** (cluster bootstrap), que sorteia casas inteiras, porque uma família compra as mesmas coisas toda semana.
4. **Achar as regras.** **Apriori**, **FP-Growth** e **Eclat** acham todo itemset de até 3 categorias presente em pelo menos 0,1% das cestas de janeiro a junho (116.221 itemsets frequentes), e cada itemset vira regras de associação "A → B" com as medidas de costume (suporte, confiança, lift, leverage, conviction e Zhang), mais o lift corrigido pelo tamanho.
5. **Holdout temporal.** Cada medida faz o ranking das regras; a fração do top 50 que se repetiu é medida na validação, para escolher, e uma vez no teste, contra um baseline aleatório.

## A lenda

| Recorte | Cestas | Com fralda | Com as duas | Pelo acaso (mesmo tamanho) | Lift corrigido [95%] | Lift comum [95%] |
|---|---|---|---|---|---|---|
| Complete Journey, todas | 141.079 | 2.618 | **144** | **177** | **0,81** [0,63–1,01] | 0,90 [0,69–1,13] |
| 17h às 19h | 19.218 | 323 | 22 | 23 | 0,94 [0,57–1,36] | 1,16 [0,69–1,73] |
| casas com crianças | 26.174 | 763 | 48 | 54 | 0,89 [0,54–1,35] | 1,25 [0,76–1,86] |
| casas com crianças, 17h às 19h | 3.840 | 128 | 13 | 11 | 1,20 [0,56–1,90] | 1,72 [0,79–2,94] |
| casas sem crianças | 46.719 | 677 | 44 | 50 | 0,88 [0,55–1,25] | 1,00 [0,59–1,49] |
| Instacart, todos | 281.732 | 2.030 | 13 | 19 | 0,70 [0,36–1,09] | 0,73 [0,38–1,13] |
| Instacart, 17h às 19h | 34.925 | 248 | 0 | 3 | 0 | 0 |

<p align="center"><img src="docs/media/legend.png" width="760" alt="Gráfico de pontos: lift corrigido de cerveja e fralda com intervalos de 95%, todos perto de 1 ou abaixo"></p>

- **Nenhum recorte mostra o par.** Todo intervalo inclui o 1 ou fica abaixo dele. O mais perto da lenda é "casas com crianças, 17h às 19h": 13 cestas contra 11, poucas demais para dizer algo.
- **O lift comum aponta para o lado errado nas casas com crianças** (1,25): as cestas delas são maiores, e cesta grande tem as duas. Comparado com cestas do mesmo tamanho, cai para 0,89.
- **Mesma casa, idas diferentes.** Das 480 casas que compraram fralda, 317 compraram cerveja em algum momento (66%), contra 49% das outras: lift de 1,26 [1,18–1,33] no nível da casa. A loja que enxerga a família (o cartão fidelidade) vê o par; a cesta, não.
- **De onde veio.** A história vem de uma análise de 1992 da equipe de Thomas Blischok, na Teradata, para a Osco Drug, em cerca de 25 lojas: cerveja e fralda vendidas juntas entre 17h e 19h. A Osco nunca aproximou os produtos ([Power, *DSS News*, 2002](http://dssresources.com/faq/article.php?id=41)). Os "pais jovens" e a mudança na gôndola vieram em versões posteriores.
- Os dados de casa cobrem 801 das 2.469 casas, então as linhas de "crianças" se apoiam em 288 casas.

## O que vai junto de verdade

<p align="center"><img src="docs/media/network.png" width="720" alt="Dois grupos separados: fralda com lenço umedecido, cuidados infantis, fórmula, papinha, recarga de celular e bebidas sem lactose; cerveja com charuto, vinhos, destilados e jardinagem. Uma linha tracejada entre fralda e cerveja diz 0,81 vez, menos que o acaso"></p>

Os pares mais fortes de janeiro a junho no The Complete Journey (em pelo menos 0,1% das cestas) e a força que ainda tinham de outubro a dezembro:

| Par | Cestas com os dois, jan–jun | Lift | Lift corrigido | Corrigido, out–dez |
|---|---|---|---|---|
| peixe fresco → molhos e empanados para peixe | 101 | 20,1 | 8,9 | 9,5 |
| naturais refrigerados → naturais congelados | 163 | 18,9 | 8,3 | 9,2 |
| cuidados infantis → papinha | 105 | 18,7 | 12,7 | 11,0 |
| papinha → fórmula infantil | 212 | 17,4 | 16,3 | 11,6 |
| ração de gato → areia de gato | 343 | 16,4 | 10,3 | 9,9 |
| lenço umedecido e cuidados do bebê → fralda | 288 | 14,6 | 9,3 | 9,2 |
| limpeza da casa → vassouras e rodos | 277 | 12,6 | 4,4 | 4,2 |
| sabão em pó → aditivos de lavanderia | 539 | 12,4 | 4,9 | 4,8 |
| molho de tomate → macarrão | 1.730 | 10,0 | 2,9 | 2,8 |

Nada de surpreendente, e é justamente esse o ponto: as regras fortes são coisas que se usam juntas. No Instacart, o topo é vinho com vinho, cerveja e destilados (no aplicativo, bebida alcoólica é vendida por lojas à parte, então chega em pedidos próprios), depois limpeza, lavanderia e saco de lixo.

## As regras se repetem três meses depois?

<p align="center"><img src="docs/media/holdout.png" width="800" alt="Gráficos de barras: fração do top 50 de cada medida que se repetiu depois. Complete Journey: lift 100%, lift corrigido 100%, Zhang 100%, leverage 88%, suporte 72%, conviction 28%, confiança 16%, baseline aleatório 24%. Instacart: 100, 100, 100, 100, 78, 94, 86, baseline aleatório 40"></p>

O top 50 de janeiro a junho (suporte mínimo de 0,1%), conferido de outubro a dezembro:

| Ordenadas por | Se repetiram | Força em out–dez (lift corrigido mediano) |
|---|---|---|
| **lift** (escolhido na validação) | **100%** | **5,7×** |
| lift corrigido pelo tamanho | 100% | 6,9× |
| métrica de Zhang | 100% | 5,7× |
| leverage | 88% | 1,14× |
| suporte (os pares mais frequentes) | 72% | 1,10× |
| conviction | 28% | 1,14× |
| confiança | **16%** | 1,10× |
| baseline (regra aleatória) | 24% | 1,09× |

- **O lift funciona, com um suporte mínimo.** O top 50 se repetiu todo, nos dois datasets, em todos os suportes testados (0,1% a 2%).
- **A confiança escolhe os itens populares.** As primeiras regras dela são "salsicha + pasta de dente → pão" (86% de confiança): o pão está em um quarto de todas as cestas e na maioria das cestas com salsicha, e a pasta de dente não acrescenta nada. Ela melhora com um suporte mínimo maior (58% com 0,5%, 90% com 2%), que tira o item raro da esquerda. No Instacart, o topo é "ervas frescas + qualquer coisa → legumes frescos", e as ervas sozinhas seguram a regra (86%).
- **O suporte escolhe a compra grande:** leite com pão, queijo com leite. É verdade, mas quase não passa do acaso quando se leva em conta o tamanho da cesta (1,10×).
- **A escolha na validação:** lift, lift corrigido e Zhang empataram em 100% em quase todos os suportes; o desempate foi para o menor suporte (mais regras para usar, e o caso mais difícil para o lift) e depois para o lift comum, a medida dos livros.

## Cesta grande faz tudo parecer relacionado

<p align="center"><img src="docs/media/illusion.png" width="720" alt="Dois histogramas de 337.890 regras: o lift comum fica em torno de 4, com 99,8% acima de 1; o lift corrigido fica em torno de 1, com 60% acima de 1"></p>

O lift comum compara A e B com a independência em todas as cestas. Mas uma compra da semana com 30 categorias tem quase tudo, e uma passada rápida com 3 quase nada, então quaisquer dois produtos "andam juntos" mais do que a independência prevê. 99,8% das regras têm lift acima de 1, e conferir "ainda acima do acaso três meses depois" com o lift comum aprova 98% de todas as regras, inclusive as sorteadas. O lift corrigido compara as cestas com A só com cestas que têm o mesmo número de outros itens; aí 60% das regras ficam acima de 1, e a conferência aprova 16% delas.

## Itens raros: lift sem um mínimo de cestas escolhe coincidências

<p align="center">
  <img src="docs/media/rare_pairs.png" width="460" alt="Gráfico de linhas: fração dos 50 pares de maior lift que se repetiram, pelo mínimo de cestas. Complete Journey: 42% com pelo menos 2 cestas, 54% com 3, 60% com 5, 88% com 10, 100% a partir de 20. Instacart: 96% até 10, depois 100%">
  <img src="docs/media/error_rare.png" width="400" alt="Tabela: pares com lift altíssimo e 2 a 5 cestas de janeiro a junho, como papinha natural com itens não alimentícios naturais, lift 258, zero cestas de outubro a dezembro">
</p>

Só com pares e sem suporte mínimo, o topo do lift se enche de pares vistos em 2 ou 3 cestas: um lift de 258 vindo de 2 cestas, que some de outubro a dezembro. A partir de umas 20 cestas, todo par do topo se repetiu. A amostra do Instacart é maior por categoria e quase não mostra o problema (96%).

## A escolha do algoritmo

Os três algoritmos têm de achar exatamente os mesmos itemsets, e acharam (116.221 no The Complete Journey, 32.108 no Instacart). Só o tempo muda:

| Algoritmo | Complete Journey (68.012 cestas) | Instacart (150.573 pedidos) |
|---|---|---|
| Apriori (mlxtend, `low_memory=True`) | 4,0 s | 2,3 s |
| FP-Growth (mlxtend) | 49,2 s | 17,0 s |
| **Eclat** (bitsets, escrito aqui, 30 linhas) | **2,5 s** | **1,1 s** |

Na teoria o FP-Growth é o mais rápido, mas o do mlxtend é Python puro. Com umas 300 categorias, os bitsets do Eclat cabem na memória e ganham. O Apriori padrão do mlxtend não terminou: estourou os 12 GB de RAM.

## O que deu errado no caminho

| Problema | O que foi feito |
|---|---|
| O Apriori do mlxtend foi morto por falta de memória (12 GB) na primeira rodada | `low_memory=True`; passou a levar 4 s |
| 99,8% das regras tinham lift acima de 1: todo par parecia "comprado junto" | O lift corrigido pelo tamanho, que compara cestas do mesmo tamanho |
| A primeira conferência ("lift comum ainda acima do acaso depois") aprovou 98% de todas as regras, até as do baseline aleatório | A conferência usa o lift corrigido |
| Com 0,5% de suporte mínimo, toda ordenação por lift se repetiu 100%, e o problema dos itens raros que o plano esperava não apareceu | Suportes até 0,1% e uma conferência só com pares, sem mínimo: abaixo de ~10 cestas, 42% a 60% se repetiram |
| Muitos empates em 100% na validação. A primeira regra de desempate (maior suporte) escolheu 2%, que esconde o problema da confiança; ela foi trocada pelo menor suporte depois de ver as duas tabelas | A medida escolhida é o lift nos dois casos; o `holdout.json` guarda a tabela de teste de todos os suportes |
| Cerveja + fralda era rara demais para entrar nas regras mineradas (menos de 0,1% das cestas de janeiro a junho) | Uma etapa à parte para a lenda, no ano todo, com contagem exata |
| O intervalo de Poisson trata as cestas como independentes, e as mesmas famílias compram toda semana | Os intervalos da lenda usam bootstrap por casa (2.000 reamostragens) |
| O piloto usou tipos de produto (lift 1,01); o estudo usa categorias, em que a cerveja inclui 20 produtos sem álcool (lift 0,90) | Categorias em tudo, para medir cerveja e fralda como qualquer outro item |
| Só 801 das 2.469 casas têm dados da casa | As linhas de "crianças" se apoiam em 288 casas, e o README diz isso |
| Instacart: a cerveja está em menos de 1% dos pedidos e chega com vinho e destilados, de lojas à parte | Reportado como é; o Instacart é a réplica, o The Complete Journey é o dataset principal |

## Os dados

| Dataset | O que tem | Usado |
|---|---|---|
| **The Complete Journey** (84.51° / dunnhumby), do pacote R [`completejourney`](https://github.com/bradleyboehmke/completejourney), commit `5b5d061` | Um ano (2017) de 2.469 casas de uma rede de supermercados dos EUA: 1,47 milhão de linhas de item, 92.331 produtos em 303 categorias, hora da compra e dados da casa (idade, renda, crianças) de 801 casas | `transactions.rds` (12,8 MB), `products.rda`, `demographics.rda`; 141.079 cestas |
| **Instacart Online Grocery Shopping 2017**, cópia livre [`attik/Instacart-Market-Basket-Analysis`](https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis), revisão `ff7fd35` | 3,4 milhões de pedidos de 206 mil clientes, 50 mil produtos em 134 corredores, hora e dia de cada pedido | `order_products__train.csv` (131.209 últimos pedidos), os primeiros 25 MB do `order_products__prior.csv` (150.573 pedidos antigos, uma amostra ao acaso, já que o número do pedido não segue a ordem do tempo), `orders.csv`, produtos e corredores; ~160 MB |

## Os algoritmos

Nenhum modelo pré-treinado, nenhuma GPU: tudo roda na CPU de um notebook.

| Peça | Onde | Papel |
|---|---|---|
| **Apriori**, **FP-Growth** | [mlxtend](https://github.com/rasbt/mlxtend) 0.25.0 | Itemsets frequentes de categorias |
| **Eclat** | `scripts/04_mine.py` | Os mesmos itemsets, com bitsets |
| `association_rules` | mlxtend | Suporte, confiança, lift, leverage, conviction, métrica de Zhang |
| **Lift corrigido pelo tamanho** | `scripts/common.py` | Lift contra cestas do mesmo tamanho |
| Bootstrap por casa, intervalo exato de Poisson | `scripts/03_legend.py`, `scripts/common.py` | Incerteza da lenda e da conferência de cada regra |

## Como reproduzir

Linux ou macOS, Python 3.12 e [uv](https://docs.astral.sh/uv/). Cerca de 1 GB de RAM.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/01_fetch.py       # os dois datasets, ~170 MB (~1 min)
python scripts/02_prepare.py     # cestas e períodos (5 s)
python scripts/03_legend.py      # cerveja e fralda, parceiros, casas (20 s)
python scripts/04_mine.py        # Apriori, FP-Growth, Eclat e as regras (4 min)
python scripts/05_holdout.py     # holdout: escolhas na validação, resultado no teste (25 s)
python scripts/06_figures.py     # as imagens deste README e os dados do vídeo (3 s)
```

Cada script tem os parâmetros no topo. O `05_holdout.py` grava o `data/output/holdout.json` com a grade da validação e a tabela de teste de cada medida e suporte.

## Teste nas suas cestas

O [`scripts/basketlore.py`](scripts/basketlore.py) lê qualquer CSV com uma linha por item de cesta (colunas `basket` e `item`):

```bash
python scripts/basketlore.py pair minhas_cestas.csv "cerveja" "fralda"   # passa do acaso?
python scripts/basketlore.py partners minhas_cestas.csv "fralda"         # o que vai com ela
python scripts/basketlore.py top minhas_cestas.csv --min-baskets 20      # os pares mais fortes
```

```
baskets with 'DIAPERS & DISPOSABLES': 2,618; with both: 144; by chance: 177.5
size-adjusted lift 0.81 (95%: 0.68 to 0.96)  -> less than chance
```

O intervalo dele trata as cestas como independentes, então é mais estreito que o bootstrap por casa usado acima.

## Organização do repositório

Cada script faz uma etapa e só lê o que a etapa anterior gravou.

| Script | O que faz | Algoritmos e técnicas | Grava |
|---|---|---|---|
| [`01_fetch.py`](scripts/01_fetch.py) | Baixa os dois datasets em revisões fixas. Do arquivo de 578 MB de pedidos antigos do Instacart, baixa só os primeiros 25 MB, que são uma amostra aleatória de pedidos. | HTTP Range request | `data/raw/` |
| [`02_prepare.py`](scripts/02_prepare.py) | Monta as cestas: cada compra vira um conjunto de categorias (The Complete Journey) ou de corredores (Instacart), sem combustível, cupons e depósito de garrafa. Marca em cada cesta o período (mineração, validação, teste), o horário, o tamanho e os dados demográficos da casa. | Split temporal (CJ) e split por cliente com seed fixa (Instacart) | `data/output/*_items.parquet`, `*_baskets.parquet` |
| [`03_legend.py`](scripts/03_legend.py) | Testa a lenda no geral e por recorte (17h–19h, casas com crianças). Faz o ranking dos parceiros reais da fralda e da cerveja e mede o par no nível da casa. | Lift, lift corrigido pelo tamanho, bootstrap por casa (cluster bootstrap, 2.000 reamostragens) | `data/output/legend.json` |
| [`04_mine.py`](scripts/04_mine.py) | Acha os itemsets frequentes do período de mineração, confere que os três algoritmos dão os mesmos itemsets, mede o tempo de cada um e gera as regras de associação. | **Apriori** e **FP-Growth** (mlxtend), **Eclat** (bitsets, escrito aqui), `association_rules`; suporte, confiança, lift, leverage, conviction, Zhang e lift corrigido | `data/output/rules_*.parquet`, `mining.json` |
| [`05_holdout.py`](scripts/05_holdout.py) | Faz o ranking das regras por cada medida e confere quantas do top 50 se repetiram. Escolhe a medida e o suporte mínimo na validação e mede uma vez no teste. Também confere pares raros sem suporte mínimo. | Holdout temporal, intervalo exato de Poisson do lift corrigido, baseline aleatório | `data/output/holdout.json`, `rules_*_checked.parquet` |
| [`06_figures.py`](scripts/06_figures.py) | Gera as imagens deste README e o material do vídeo: a rede de produtos com posições fixas e todos os números que o vídeo mostra. | matplotlib, networkx | `docs/media/*.png`, `data/output/video/` |
| [`common.py`](scripts/common.py) | Código compartilhado: caminhos, os nomes de cerveja e fralda em cada dataset, a classe `Baskets` e o intervalo de Poisson. | Matriz one-hot cesta × item, contagem esperada por tamanho de cesta (lift corrigido), intervalo exato de Poisson | — |
| [`basketlore.py`](scripts/basketlore.py) | A ferramenta para o seu CSV: `partners`, `pair` e `top` (veja acima). | Lift corrigido, intervalo de Poisson | imprime na tela |

A pasta `data/` fica fora do git: rodar as etapas recria tudo.

## Limitações

- **Categorias, não produtos.** "Cerveja" é a categoria cerveja, "fralda" a categoria fralda. Uma lenda no nível da marca pode se comportar diferente.
- **Dois datasets, ambos dos EUA** e recentes: uma rede de supermercados de 2017 e um aplicativo. A história original era uma drogaria em 1992, em que a passada rápida para comprar fralda pesa mais nas visitas.
- **Não se sabe quem fez a compra.** Nenhum dos dois datasets diz quem estava comprando, então os "pais" não podem ser testados.
- **Recortes pequenos.** Os recortes da noite e das "crianças" têm de 13 a 48 cestas com as duas; os intervalos são largos.
- **A conferência é estatística.** "Se repetiu" quer dizer que continuou acima do acaso com 95% de confiança; com menos cestas num trimestre, regras fracas mas reais podem não passar.
- **O Instacart é uma amostra**: os primeiros 25 MB dos pedidos antigos e o último pedido de cada cliente, sem datas.

## Créditos e licenças

- **Código:** © 2026 Claudio Escudero, [CC BY-NC 4.0](LICENSE), só para uso não comercial.
- **Dados:** *The Complete Journey*, © 84.51° (dunnhumby), pelo pacote R `completejourney` de Bradley Boehmke e Justin Ellis. *The Instacart Online Grocery Shopping Dataset 2017*, acessado em https://www.instacart.com/datasets/grocery-shopping-2017, pela cópia de `attik` na Hugging Face; uso não comercial. Os dados são baixados das fontes, não redistribuídos.
- **Algoritmos:** Apriori (Agrawal e Srikant, VLDB 1994), FP-Growth (Han, Pei e Yin, SIGMOD 2000), Eclat (Zaki, IEEE TKDE 2000), métrica de Zhang (Zhang, PAKDD 2000), pelo [mlxtend](https://github.com/rasbt/mlxtend) (Raschka, *JOSS*, 2018).
- **A lenda:** Daniel J. Power, *What is the "true story" about data mining, beer and diapers?*, DSS News 3(23), 2002.
- **Estudos irmãos:** [tillscope](https://github.com/escudero/tillscope) e [skuscope](https://github.com/escudero/skuscope), que leem a cesta e a gôndola com uma câmera.
