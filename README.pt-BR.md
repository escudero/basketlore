# basketlore: quem compra fralda também compra cerveja?

🌐 [English](README.md) · **Português (Brasil)**

**A história mais famosa da ciência de dados no varejo, testada em 420 mil cestas reais.**

Todo curso de dados conta essa história: uma loja descobriu que quem compra fralda também compra cerveja. Eu quis ver se ela aparece em dados reais de compra. Procurei o par em dois datasets públicos, vi o que de fato vai junto com a fralda e testei se as regras de "comprado junto" que achei em janeiro–junho ainda valiam em outubro–dezembro.

> Um estudo pessoal de **Claudio Escudero** ([claudioescudero.com](https://claudioescudero.com) · [linkedin.com/in/claudioescudero](https://www.linkedin.com/in/claudioescudero/)). Não é um produto nem uma biblioteca.

<p align="center"><img src="docs/media/hero.png" width="760" alt="Gráfico de barras: o que vai com a fralda. Lenço umedecido e cuidados do bebê 10 vezes mais que o acaso, cuidados infantis 9,3, fórmula infantil 7,0, papinha 7,0, recarga de celular 3,5 ... cerveja 0,8 vez, posição 133 de 185"></p>
<sub>Os itens das 2.618 cestas com fralda, comparados com cestas do mesmo tamanho. 1× = acaso. A cerveja fica em 133º de 185, abaixo do acaso. Dados: The Complete Journey (84.51°), um ano de uma rede de supermercados dos EUA.</sub>

## Em resumo

**A pergunta.** A lenda diz que uma rede viu cerveja e fralda nas mesmas cestas entre 17h e 19h. Isso acontece em dados reais? E o que as pessoas compram junto de verdade?

- ❌ **Não achei a lenda.** No The Complete Journey, 144 cestas tinham as duas. Pelo acaso seriam **177**, então o par fica em **0,81×** o acaso (IC 95%: 0,63 a 1,01). No Instacart: 13 contra 19. Também não aparece entre 17h e 19h (22 contra 23) nem nos clientes com crianças (48 contra 54).
- ✅ **Os mesmos clientes compram as duas, só que em compras diferentes.** No ano, 66% dos clientes que compram fralda também compram cerveja, contra 49% dos outros clientes.
- ✅ **A fralda vai com outros itens de bebê:** lenço umedecido 10×, cuidados infantis 9×, fórmula e papinha 7×. A cerveja vai com vinho, destilados e charuto.
- ✅ **O lift acha regras que duram.** Todas as regras do top 50 por lift de janeiro–junho se mantiveram em outubro–dezembro, ainda 5,7× acima do acaso. No Instacart, também. Uma regra aleatória se mantém 24% das vezes.
- ❌ **A confiança, não.** Só **16%** do top 50 dela se manteve.
- ❌ **O lift falha com itens raros.** Se bastam 2 cestas para um par contar, só **42%** do top 50 se mantém.
- ❌ **O lift padrão diz que quase tudo tem relação:** 99,8% das 337.890 regras têm lift acima de 1, porque a compra de abastecimento, a compra grande da semana, tem um pouco de tudo.

### Termos

O estudo é uma **market basket analysis** com **regras de associação**.

| Termo | O que é |
|---|---|
| cesta | Uma compra, ou seja, um ticket de caixa (no Instacart, um pedido), vista como o conjunto de **categorias** de produto que ela tem |
| cliente | O *household* do The Complete Journey: a família ou pessoa identificada pelo cartão de fidelidade. No Instacart, o usuário do aplicativo |
| regra A → B | "Cestas com A costumam ter B" |
| suporte | Fração de todas as cestas que têm A e B |
| confiança | Fração das cestas com A que também têm B |
| lift | Quantas vezes A e B aparecem juntos a mais que o acaso. 1 = acaso |
| lift ajustado | Lift ajustado pelo tamanho da cesta: calculado só contra cestas com o mesmo número de outros itens. Criei para este estudo (veja [abaixo](#cesta-grande-faz-tudo-parecer-relacionado)) |
| se manteve | Três meses depois, a regra ainda estava acima do acaso com 95% de confiança |
| treino / validação / teste | Janeiro–junho (treino) é onde as regras são mineradas. Julho–setembro (validação) serve para escolher a medida e o suporte mínimo. Outubro–dezembro (teste) é usado uma vez só, para os resultados mostrados aqui |

## Como funciona

```mermaid
flowchart LR
    D["The Complete Journey<br/>Instacart"] --> P["Cestas de<br/>categorias"]
    P --> L["A lenda<br/>cerveja + fralda vs acaso"]
    P --> M["jan-jun<br/>Apriori / FP-Growth / Eclat"]
    M --> R["Regras A → B<br/>suporte, confiança, lift..."]
    R --> V["jul-set<br/>escolhe medida e suporte"]
    V --> T["out-dez<br/>o top 50 se manteve?"]
```

1. **Baixar** o The Complete Journey (2.469 clientes, um ano, com hora da compra e dados demográficos) e uma amostra do Instacart (282 mil pedidos). Cerca de 170 MB.
2. **Montar as cestas.** Cada compra vira um conjunto de categorias: 297 no The Complete Journey, 132 corredores no Instacart. Tirei cupons, combustível e depósito de garrafa. O The Complete Journey é dividido por data: janeiro–junho para treino (achar as regras), julho–setembro para validação, outubro–dezembro para teste. O Instacart não tem datas: as regras saem dos pedidos antigos, e o último pedido de cada cliente vai para a validação (metade dos clientes) ou para o teste (a outra metade).
3. **Testar a lenda** no ano todo, entre 17h e 19h e por perfil de cliente. Os intervalos de confiança vêm de um **bootstrap por cliente** (cluster bootstrap): sorteio clientes inteiros, com todas as compras deles, porque o mesmo cliente compra as mesmas coisas toda semana.
4. **Achar as regras.** **Apriori**, **FP-Growth** e **Eclat** acham todo itemset de até 3 categorias presente em pelo menos 0,1% das cestas de janeiro–junho (116.221 itemsets frequentes). Cada itemset vira regras de associação A → B, medidas por suporte, confiança, lift, leverage, conviction, métrica de Zhang e lift ajustado.
5. **Holdout temporal.** Cada medida faz o ranking das regras. Na validação, a fração do top 50 que se manteve decide a medida e o suporte mínimo. O teste é medido uma vez só, ao lado de um baseline aleatório.

## A lenda

| Segmento | Cestas | Com fralda | Com as duas | Esperado (mesmo tamanho) | Lift ajustado [IC 95%] | Lift padrão [IC 95%] |
|---|---|---|---|---|---|---|
| Complete Journey, todas | 141.079 | 2.618 | **144** | **177** | **0,81** [0,63–1,01] | 0,90 [0,69–1,13] |
| 17h às 19h | 19.218 | 323 | 22 | 23 | 0,94 [0,57–1,36] | 1,16 [0,69–1,73] |
| clientes com crianças | 26.174 | 763 | 48 | 54 | 0,89 [0,54–1,35] | 1,25 [0,76–1,86] |
| clientes com crianças, 17h às 19h | 3.840 | 128 | 13 | 11 | 1,20 [0,56–1,90] | 1,72 [0,79–2,94] |
| clientes sem crianças | 46.719 | 677 | 44 | 50 | 0,88 [0,55–1,25] | 1,00 [0,59–1,49] |
| Instacart, todos | 281.732 | 2.030 | 13 | 19 | 0,70 [0,36–1,09] | 0,73 [0,38–1,13] |
| Instacart, 17h às 19h | 34.925 | 248 | 0 | 3 | 0 | 0 |

<p align="center"><img src="docs/media/legend.png" width="760" alt="Gráfico de pontos: lift ajustado de cerveja e fralda com IC 95%, todos perto de 1 ou abaixo"></p>

- **Nenhum segmento mostra o par.** Todo IC inclui o 1 ou fica abaixo dele. O mais perto é "clientes com crianças, 17h às 19h": 13 cestas contra 11 esperadas, poucas demais para concluir alguma coisa.
- **O lift padrão engana nos clientes com crianças** (1,25). As cestas deles são maiores, e cesta maior tem mais chance de ter os dois itens. Contra cestas do mesmo tamanho, o lift cai para 0,89.
- **O par existe, mas no cliente.** Dos 480 clientes que compraram fralda, 317 (66%) compraram cerveja em algum momento do ano, contra 49% dos outros: lift de 1,26 [1,18–1,33]. Quem analisa por cliente, com o cartão de fidelidade, vê o par. Quem analisa só a cesta, não.
- **De onde veio a história.** Em 1992, a equipe de Thomas Blischok, na Teradata, analisou cerca de 25 lojas da Osco Drug e achou cerveja e fralda vendidas juntas entre 17h e 19h. A Osco nunca aproximou os produtos ([Power, *DSS News*, 2002](http://dssresources.com/faq/article.php?id=41)). Os "pais jovens" e a mudança na gôndola foram acrescentados depois, em quem recontou a história.
- Só 801 dos 2.469 clientes têm dados demográficos, então as linhas de "crianças" vêm de 288 clientes.

## O que vai junto de verdade

<p align="center"><img src="docs/media/network.png" width="720" alt="Dois grupos separados: fralda com lenço umedecido, cuidados infantis, fórmula, papinha, recarga de celular e bebidas sem lactose; cerveja com charuto, vinhos, destilados e jardinagem. Uma linha tracejada entre fralda e cerveja diz 0,81 vez, menos que o acaso"></p>

Os pares mais fortes do The Complete Journey em janeiro–junho (em pelo menos 0,1% das cestas) e a força deles em outubro–dezembro:

| Par | Cestas com os dois, jan–jun | Lift | Lift ajustado | Ajustado, out–dez |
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

São produtos que a gente usa juntos: ração com areia de gato, molho com macarrão. No Instacart, o topo é vinho, cerveja e destilados (no aplicativo, bebida alcoólica é vendida por lojas à parte e chega em pedidos próprios), depois limpeza, lavanderia e saco de lixo.

## As regras se mantêm três meses depois?

<p align="center"><img src="docs/media/holdout.png" width="800" alt="Gráficos de barras: fração do top 50 de cada medida que se manteve depois. Complete Journey: lift 100%, lift ajustado 100%, Zhang 100%, leverage 88%, suporte 72%, conviction 28%, confiança 16%, baseline aleatório 24%. Instacart: 100, 100, 100, 100, 78, 94, 86, baseline aleatório 40"></p>

Top 50 de janeiro–junho (suporte mínimo de 0,1%), testado em outubro–dezembro:

| Ranking por | Se mantiveram | Lift ajustado mediano em out–dez |
|---|---|---|
| **lift** (escolhido na validação) | **100%** | **5,7×** |
| lift ajustado | 100% | 6,9× |
| métrica de Zhang | 100% | 5,7× |
| leverage | 88% | 1,14× |
| suporte | 72% | 1,10× |
| conviction | 28% | 1,14× |
| confiança | **16%** | 1,10× |
| baseline aleatório | 24% | 1,09× |

- **O lift funciona quando há suporte mínimo.** O top 50 dele se manteve nos dois datasets, em todos os suportes mínimos que testei (0,1% a 2%).
- **A confiança favorece itens populares.** A regra do topo é "salsicha + pasta de dente → pão" (86% de confiança). O pão está em um quarto de todas as cestas, então aparece na maioria das cestas com salsicha de qualquer jeito, e a pasta de dente não acrescenta nada. Um suporte mínimo maior tira itens raros como a pasta de dente do lado esquerdo e ajuda: 58% se mantiveram com 0,5%, 90% com 2%. No Instacart, o topo é "ervas frescas + qualquer coisa → legumes frescos", que na prática é só ervas → legumes (86% se mantiveram).
- **O suporte favorece a compra de abastecimento:** leite com pão, queijo com leite. São pares comuns, mas contra cestas do mesmo tamanho mal passam do acaso (1,10×).
- **Como escolhi:** na validação, lift, lift ajustado e Zhang deram 100% em quase todos os suportes. Desempatei pelo menor suporte (mais regras para usar, e o caso mais difícil para o lift) e depois pelo lift padrão, a medida que todo mundo usa.

## Cesta grande faz tudo parecer relacionado

<p align="center"><img src="docs/media/illusion.png" width="720" alt="Dois histogramas de 337.890 regras: o lift padrão fica em torno de 4, com 99,8% acima de 1; o lift ajustado fica em torno de 1, com 60% acima de 1"></p>

Esse foi o problema que mais me surpreendeu. O lift padrão compara cada par com todas as cestas. Mas a compra de abastecimento, com 30 categorias, tem quase tudo, e a compra de reposição, com 3, quase nada. Então quaisquer dois produtos aparecem juntos mais do que o acaso prevê, só porque os dois costumam estar nas compras de abastecimento. Resultado: 99,8% das regras têm lift acima de 1, e um teste de "ainda acima do acaso três meses depois" com o lift padrão aprova 98% de todas as regras, até as aleatórias.

Para resolver, criei o lift ajustado: para cada cesta com A, a chance esperada de B vem de cestas com o mesmo número de outros itens. Com ele, 60% das regras ficam acima de 1, e o teste de três meses aprova 16% delas.

## Itens raros: sem um mínimo de cestas, o lift escolhe coincidências

<p align="center">
  <img src="docs/media/rare_pairs.png" width="460" alt="Gráfico de linhas: fração dos 50 pares de maior lift que se mantiveram, pelo mínimo de cestas. Complete Journey: 42% com pelo menos 2 cestas, 54% com 3, 60% com 5, 88% com 10, 100% a partir de 20. Instacart: 96% até 10, depois 100%">
  <img src="docs/media/error_rare.png" width="400" alt="Tabela: pares com lift altíssimo e 2 a 5 cestas de janeiro a junho, como papinha natural com itens não alimentícios naturais, lift 258, zero cestas de outubro a dezembro">
</p>

Neste teste usei só pares, sem suporte mínimo. O topo do ranking por lift se enche de pares vistos em 2 ou 3 cestas. Um exemplo: lift de 258 vindo de 2 cestas, e nenhuma cesta com o par em outubro–dezembro. Quando exigi pelo menos 20 cestas, todo par do top 50 se manteve. O Instacart tem mais cestas por categoria, então o problema quase não aparece lá (96% se mantiveram).

## A escolha do algoritmo

Os três algoritmos têm de devolver exatamente os mesmos itemsets, e devolveram (116.221 no The Complete Journey, 32.108 no Instacart). Só a velocidade muda:

| Algoritmo | Complete Journey (68.012 cestas) | Instacart (150.573 pedidos) |
|---|---|---|
| Apriori (mlxtend 0.25.0, `low_memory=True`) | 4,0 s | 2,3 s |
| FP-Growth (mlxtend 0.25.0) | 49,2 s | 17,0 s |
| **Eclat** (bitsets, 30 linhas que escrevi aqui) | **2,5 s** | **1,1 s** |

Eu esperava o FP-Growth na frente, mas o do mlxtend é Python puro. Com umas 300 categorias, os bitsets do Eclat cabem na memória e ganham. O Apriori do mlxtend com as configurações padrão estourou a memória (12 GB).

Não usei modelo pré-treinado nem GPU: tudo roda na CPU de um notebook.

## O que deu errado no caminho

| Problema | O que fiz |
|---|---|
| O Apriori do mlxtend estourou a memória (12 GB) | Liguei `low_memory=True`; passou a levar 4 s |
| 99,8% das regras tinham lift acima de 1, então todo par parecia "comprado junto" | Criei o lift ajustado |
| O primeiro teste de três meses usava o lift padrão e aprovou 98% de todas as regras, até as aleatórias | Passei o teste para o lift ajustado |
| Com 0,5% de suporte mínimo, todo ranking por lift se manteve 100%, e o problema dos itens raros que eu esperava não apareceu | Baixei o suporte até 0,1% e criei um teste só com pares, sem mínimo: abaixo de ~10 cestas, só 42% a 60% se mantiveram |
| Na validação, muitas opções empataram em 100%. Meu primeiro desempate (maior suporte) escolheu 2%, o que esconde o problema da confiança. Troquei para o menor suporte depois de já ter visto as duas tabelas de resultado | O lift sai escolhido nos dois casos. O `holdout.json` tem os resultados de teste de todos os suportes |
| Cerveja + fralda é rara demais para aparecer nas regras mineradas (menos de 0,1% das cestas) | Dei uma etapa própria para a lenda, no ano todo, com contagem exata |
| O intervalo de Poisson supõe cestas independentes, mas os mesmos clientes compram toda semana | Nos intervalos da lenda, usei bootstrap por cliente (2.000 reamostragens) |
| Uma primeira rodada com tipos de produto deu lift 1,01. Com categorias, "cerveja" inclui 20 produtos sem álcool e o lift é 0,90 | Usei categorias para todos os itens, para tratar cerveja e fralda como o resto |
| Só 801 dos 2.469 clientes têm dados demográficos | As linhas de "crianças" vêm de 288 clientes, e deixei isso escrito |
| No Instacart, a cerveja está em menos de 1% dos pedidos e chega com vinho e destilados, de lojas à parte | Deixei como está. O The Complete Journey é o dataset principal; o Instacart serve para confirmar o resultado |

## Os dados

| Dataset | O que tem | Usado |
|---|---|---|
| **The Complete Journey** (84.51° / dunnhumby), do pacote R [`completejourney`](https://github.com/bradleyboehmke/completejourney), commit `5b5d061` | Um ano (2017) de 2.469 clientes (households) de uma rede de supermercados dos EUA: 1,47 milhão de linhas de item, 92.331 produtos em 303 categorias, hora da compra e dados demográficos (idade, renda, crianças) de 801 clientes | `transactions.rds` (12,8 MB), `products.rda`, `demographics.rda`; 141.079 cestas |
| **Instacart Online Grocery Shopping 2017**, cópia livre [`attik/Instacart-Market-Basket-Analysis`](https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis), revisão `ff7fd35` | 3,4 milhões de pedidos de 206 mil clientes, 50 mil produtos em 134 corredores, hora e dia da semana de cada pedido | `order_products__train.csv` (131.209 últimos pedidos); os primeiros 25 MB do `order_products__prior.csv` (150.573 pedidos antigos, uma amostra aleatória porque o número do pedido não segue a ordem do tempo); `orders.csv`, produtos e corredores. Cerca de 160 MB |

## Como reproduzir

Linux ou macOS, Python 3.12 e [uv](https://docs.astral.sh/uv/). Cerca de 1 GB de RAM.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/01_fetch.py       # os dois datasets, ~170 MB (~1 min)
python scripts/02_prepare.py     # cestas e períodos (5 s)
python scripts/03_legend.py      # cerveja e fralda, parceiros, clientes (20 s)
python scripts/04_mine.py        # Apriori, FP-Growth, Eclat e as regras (4 min)
python scripts/05_holdout.py     # escolhas na validação, resultado no teste (25 s)
python scripts/06_figures.py     # imagens do README e dados do vídeo (3 s)
```

Cada script tem os parâmetros no topo. O `05_holdout.py` guarda todos os resultados de validação e teste em `data/output/holdout.json`.

## Teste nas suas cestas

O [`scripts/basketlore.py`](scripts/basketlore.py) lê qualquer CSV com uma linha por item e as colunas `basket` e `item`:

```bash
python scripts/basketlore.py pair minhas_cestas.csv "cerveja" "fralda"   # passa do acaso?
python scripts/basketlore.py partners minhas_cestas.csv "fralda"         # o que vai com ela
python scripts/basketlore.py top minhas_cestas.csv --min-baskets 20      # os pares mais fortes
```

```
baskets with 'DIAPERS & DISPOSABLES': 2,618; with both: 144; by chance: 177.5
size-adjusted lift 0.81 (95%: 0.68 to 0.96)  -> less than chance
```

Esse intervalo supõe cestas independentes, então sai mais estreito que o bootstrap por cliente usado acima.

## Organização do repositório

Cada script faz uma etapa e só lê o que as etapas anteriores gravaram.

| Script | O que faz | Algoritmos e técnicas | Grava |
|---|---|---|---|
| [`01_fetch.py`](scripts/01_fetch.py) | Baixa os dois datasets em revisões fixas. Do arquivo de 578 MB de pedidos antigos do Instacart, baixa só os primeiros 25 MB (uma amostra aleatória de pedidos). | HTTP Range request | `data/raw/` |
| [`02_prepare.py`](scripts/02_prepare.py) | Monta as cestas: cada compra vira um conjunto de categorias (The Complete Journey) ou de corredores (Instacart), sem combustível, cupons e depósito de garrafa. Marca em cada cesta o período (treino, validação, teste), o horário, o tamanho e os dados demográficos do cliente. | Split temporal (The Complete Journey), split por cliente com seed fixa (Instacart) | `data/output/*_items.parquet`, `*_baskets.parquet` |
| [`03_legend.py`](scripts/03_legend.py) | Testa a lenda no geral e por segmento (17h–19h, clientes com crianças). Faz o ranking dos parceiros reais da fralda e da cerveja e mede o par no nível do cliente. | Lift, lift ajustado, bootstrap por cliente (cluster bootstrap, 2.000 reamostragens) | `data/output/legend.json` |
| [`04_mine.py`](scripts/04_mine.py) | Acha os itemsets frequentes do período de treino, confere que os três algoritmos concordam, mede o tempo de cada um e gera as regras de associação. | **Apriori** e **FP-Growth** (mlxtend), **Eclat** (bitsets, escrito aqui), `association_rules`; suporte, confiança, lift, leverage, conviction, Zhang, lift ajustado | `data/output/rules_*.parquet`, `mining.json` |
| [`05_holdout.py`](scripts/05_holdout.py) | Faz o ranking das regras por cada medida e conta quantas do top 50 se mantiveram. Escolhe a medida e o suporte mínimo na validação e mede uma vez no teste. Também testa pares raros sem suporte mínimo. | Holdout temporal, intervalo exato de Poisson do lift ajustado, baseline aleatório | `data/output/holdout.json`, `rules_*_checked.parquet` |
| [`06_figures.py`](scripts/06_figures.py) | Gera as imagens do README e o material do vídeo: a rede de produtos com posições fixas e todos os números que o vídeo mostra. | matplotlib, networkx | `docs/media/*.png`, `data/output/video/` |
| [`common.py`](scripts/common.py) | Código compartilhado: caminhos, os nomes de cerveja e fralda em cada dataset, a classe `Baskets` e o intervalo de Poisson. | Matriz one-hot cesta × item, contagem esperada por tamanho de cesta (lift ajustado), intervalo exato de Poisson | — |
| [`basketlore.py`](scripts/basketlore.py) | Ferramenta de linha de comando para o seu CSV: `partners`, `pair` e `top` (veja acima). | Lift ajustado, intervalo de Poisson | imprime na tela |

A pasta `data/` fica fora do git. Rodar os scripts recria tudo.

## Limitações

- **Categorias, não produtos.** "Cerveja" é a categoria inteira de cerveja e "fralda", a categoria inteira de fralda. Com marcas específicas, o resultado pode ser outro.
- **Dois datasets recentes dos EUA:** uma rede de supermercados em 2017 e um aplicativo de entrega. A história original era uma drogaria em 1992, onde a compra rápida só para levar fralda pesa mais.
- **Não dá para saber quem comprou.** Nenhum dos dois datasets diz quem fez a compra, então não consigo testar a parte dos "pais jovens".
- **Segmentos pequenos.** Os segmentos da noite e de "crianças" têm de 13 a 48 cestas com os dois itens, então os ICs são largos.
- **"Se manteve" é um teste estatístico:** acima do acaso com 95% de confiança. Uma regra fraca mas real pode não passar num trimestre com poucas cestas.
- **O Instacart é uma amostra:** os primeiros 25 MB dos pedidos antigos mais o último pedido de cada cliente, sem datas.

## Créditos e licenças

- **Código:** © 2026 Claudio Escudero, [CC BY-NC 4.0](LICENSE), só para uso não comercial.
- **Dados:** *The Complete Journey*, © 84.51° (dunnhumby), pelo pacote R `completejourney` de Bradley Boehmke e Justin Ellis. *The Instacart Online Grocery Shopping Dataset 2017*, acessado em https://www.instacart.com/datasets/grocery-shopping-2017, pela cópia de `attik` na Hugging Face; uso não comercial. Os dados são baixados das fontes, não redistribuídos.
- **Algoritmos:** Apriori (Agrawal e Srikant, VLDB 1994), FP-Growth (Han, Pei e Yin, SIGMOD 2000), Eclat (Zaki, IEEE TKDE 2000), métrica de Zhang (Zhang, PAKDD 2000), pelo [mlxtend](https://github.com/rasbt/mlxtend) (Raschka, *JOSS*, 2018).
- **A lenda:** Daniel J. Power, *What is the "true story" about data mining, beer and diapers?*, DSS News 3(23), 2002.
- **Estudos relacionados:** [tillscope](https://github.com/escudero/tillscope) e [skuscope](https://github.com/escudero/skuscope), que olham a cesta e a gôndola com uma câmera.
