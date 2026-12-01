# basketlore: which "bought together" rules can you trust?

🌐 **English** · [Português (Brasil)](README.pt-BR.md)

Market basket analysis is the classic retail algorithm: find products that are bought together and turn them into rules like "who buys A also buys B". I ran it on 420,000 real baskets with **Apriori**, **FP-Growth** and **Eclat**. I mined the rules in January–June and checked them in October–December, to see which ones still held and which measure to rank them by.

> A personal study by **Claudio Escudero** ([claudioescudero.com](https://claudioescudero.com) · [linkedin.com/in/claudioescudero](https://www.linkedin.com/in/claudioescudero/)). It is not a product or a library.

<p align="center"><img src="docs/media/holdout.png" width="800" alt="Bar charts: share of the top 50 rules by each measure that held three months later. Complete Journey: lift 100%, size-adjusted lift 100%, Zhang 100%, leverage 88%, support 72%, conviction 28%, confidence 16%, random 24%. Instacart: 100, 100, 100, 100, 78, 94, 86, random 40"></p>
<sub>Top 50 rules of each measure, mined in January–June and checked in October–December. Data: The Complete Journey (84.51°) and Instacart.</sub>

## In short

- ✅ **Rank by lift.** The top 50 rules by lift all held three months later, still 5.7× above chance. Same in Instacart. A random rule holds 24% of the time.
- ❌ **Don't rank by confidence.** Only 16% of its top 50 held. Confidence favors popular items: bread is in a quarter of all baskets, so "anything → bread" gets high confidence.
- ❌ **Lift needs a minimum support.** Without one, the top fills with pairs seen in 2 or 3 baskets, and only 42% held.
- ❌ **Plain lift says almost everything is related:** 99.8% of the 337,890 rules have lift above 1, because big shopping trips contain a bit of everything. I created a size-adjusted lift to fix this.
- ✅ **The three algorithms return the same 116,221 itemsets.** Eclat was the fastest (2.5 s), then Apriori (4.0 s) and FP-Growth (49 s).
- ❌ **Beer and diapers, the famous example, did not show up:** 144 baskets had both where chance gives 177 (0.81×). The same customers buy both, but on different trips.

### Terms

| Term | Meaning |
|---|---|
| basket | One purchase (one receipt, or one Instacart order), as the set of product **categories** in it |
| itemset | A group of categories, like {pasta, pasta sauce} |
| rule A → B | "Baskets with A tend to have B" |
| support | Share of all baskets that have A and B |
| confidence | Share of the baskets with A that also have B |
| lift | Confidence divided by the share of baskets with B: how many times more often A and B appear together than chance. 1 = chance |
| size-adjusted lift | Lift computed only against baskets with the same number of other items. I created it for this study (see [Pitfall 1](#pitfall-1-big-baskets-make-everything-look-related)) |
| held | Three months later, the rule was still above chance with 95% confidence |
| train / validation / test | January–June (train) is where the rules are mined. July–September (validation) is used to choose the measure and the minimum support. October–December (test) is used once, for the results shown here |

## How it works

```mermaid
flowchart LR
    D["The Complete Journey<br/>Instacart"] --> P["Basket × category<br/>matrix"]
    P --> M["Jan-Jun<br/>Apriori / FP-Growth / Eclat"]
    M --> R["Rules A → B<br/>support, confidence, lift..."]
    R --> V["Jul-Sep<br/>choose measure and support"]
    V --> T["Oct-Dec<br/>did the top 50 hold?"]
```

1. **Download** The Complete Journey (2,469 customers of a US grocery chain, one year, with purchase time and demographics) and a sample of Instacart (282,000 orders).
2. **Build baskets.** Each purchase becomes a set of categories: 297 in The Complete Journey, 132 aisles in Instacart. Coupons, fuel and bottle deposits are removed.
3. **Mine** the frequent itemsets in January–June and turn them into rules.
4. **Temporal holdout.** Each measure ranks the rules. On validation, the share of its top 50 that held picks the measure and the minimum support. Test is measured only once, next to a random baseline.

Instacart has no dates: the rules come from past orders, and each customer's last order goes to validation (half the customers) or test (the other half).

## The algorithm, step by step

Numbers from The Complete Journey, January–June.

**1. Baskets as a matrix.** 68,012 baskets × 297 categories, with 1 where the basket has the category.

**2. Frequent itemsets.** An itemset is frequent if it is in at least 0.1% of the baskets (69 baskets). I kept itemsets of up to 3 categories. Counting every possible one would mean 4.3 million trios. The three algorithms avoid that in different ways:

- **Apriori** goes level by level and uses one rule: if a pair is rare, every trio that contains it is rare too. So it only counts trios whose three pairs are all frequent.
- **FP-Growth** compresses the baskets into a prefix tree (the FP-tree) and grows the itemsets from that tree, without generating candidates.
- **Eclat** stores, for each category, a bitset with the baskets that have it. The support of {A, B} is the number of 1s in `bits(A) AND bits(B)`. It goes depth-first: it extends {A} to {A, B}, then to {A, B, C}, and stops when the count falls below 69.

How much Apriori's rule saves:

| Size | Possible | Counted by Apriori | Frequent |
|---|---|---|---|
| 1 category | 297 | 297 | 247 |
| 2 categories | 43,956 | 30,381 | 10,032 |
| 3 categories | 4,322,340 | 338,180 | 105,942 |

**3. Rules.** Each itemset gives one rule per category that can go on the right side. {A, B, C} gives A + B → C, A + C → B and B + C → A. That makes 337,890 rules. One rule, worked out:

| cat food → cat litter | Value |
|---|---|
| Baskets with cat food | 1,805 (2.65%) |
| Baskets with cat litter | 787 (1.16%) |
| Baskets with both | 343 (**support** 0.50%) |
| **Confidence:** 343 / 1,805 | 19% |
| **Lift:** 19% / 1.16% | 16.4× |
| **Size-adjusted lift:** 343 / 33.3 expected in baskets of the same size | 10.3× |

Compare with bread → milk: 52% confidence, lift 1.9×, size-adjusted lift 1.1×. Bread baskets tend to be big, and big baskets usually have milk. Against baskets of the same size, bread barely changes the chance of milk.

**4. Measures.** Every rule gets the measures of mlxtend's `association_rules`, plus the size-adjusted lift:

| Measure | Formula | What it favors |
|---|---|---|
| support | P(A and B) | frequent pairs |
| confidence | P(B \| A) | a popular B |
| lift | P(B \| A) / P(B) | strong links, including rare ones |
| leverage | P(A and B) − P(A) P(B) | frequent pairs with some link |
| conviction | (1 − P(B)) / (1 − confidence) | very high confidence |
| Zhang's metric | leverage, scaled to −1…1 | strong links |
| size-adjusted lift | baskets with A and B / expected in baskets of the same size | links that are not just big baskets |

## Speed of the three algorithms

All three must return exactly the same itemsets, and they did (116,221 in The Complete Journey, 32,108 in Instacart). Best of 3 runs:

| Algorithm | Complete Journey (68,012 baskets) | Instacart (150,573 orders) |
|---|---|---|
| Apriori (mlxtend 0.25.0, `low_memory=True`) | 4.0 s | 2.3 s |
| FP-Growth (mlxtend 0.25.0) | 49.2 s | 17.0 s |
| **Eclat** (bitsets, 30 lines I wrote) | **2.5 s** | **1.1 s** |

I expected FP-Growth to win, but mlxtend's version is pure Python. With about 300 categories, Eclat's bitsets fit in memory and win. mlxtend's Apriori with default settings ran out of memory (12 GB). No GPU and no pretrained model: everything runs on a laptop CPU.

## Which rules hold three months later?

Top 50 rules from January–June (minimum support 0.1%), checked in October–December:

| Ranked by | Held | Median size-adjusted lift in Oct–Dec |
|---|---|---|
| **lift** (chosen on validation) | **100%** | **5.7×** |
| size-adjusted lift | 100% | 6.9× |
| Zhang's metric | 100% | 5.7× |
| leverage | 88% | 1.14× |
| support | 72% | 1.10× |
| conviction | 28% | 1.14× |
| confidence | **16%** | 1.10× |
| random baseline | 24% | 1.09× |

- **Lift works when there is a minimum support.** Its top 50 held in both datasets at every minimum support I tried (0.1% to 2%).
- **Confidence favors popular items.** Its top rule is "hot dogs + toothpaste → bread" (86% confidence). Bread shows up in most baskets with hot dogs anyway, and toothpaste adds nothing. A higher minimum support removes rare items like toothpaste from the left side: 58% held at 0.5%, 90% at 2%. In Instacart the top rule is "fresh herbs + anything → fresh vegetables" (86% held).
- **Support and leverage favor big trips:** milk with bread, cheese with milk. Common pairs, but barely above chance against baskets of the same size (1.10× to 1.14×).
- **How I chose:** on validation, lift, size-adjusted lift and Zhang all scored 100% at almost every support. I broke ties by the lowest support (more rules to use, and the hardest case for lift), then by plain lift, the measure everyone uses.

The rules that held are products used together:

| Rule | Baskets with both, Jan–Jun | Lift | Size-adjusted lift | Size-adjusted, Oct–Dec |
|---|---|---|---|---|
| fresh seafood → seafood sauces and breading | 101 | 20.1 | 8.9 | 9.5 |
| natural foods: fridge → natural foods: frozen | 163 | 18.9 | 8.3 | 9.2 |
| infant care → baby food | 105 | 18.7 | 12.7 | 11.0 |
| baby food → infant formula | 212 | 17.4 | 16.3 | 11.6 |
| cat food → cat litter | 343 | 16.4 | 10.3 | 9.9 |
| baby wipes and care → diapers | 288 | 14.6 | 9.3 | 9.2 |
| household cleaning → brooms and mops | 277 | 12.6 | 4.4 | 4.2 |
| laundry detergent → laundry additives | 539 | 12.4 | 4.9 | 4.8 |
| pasta sauce → pasta | 1,730 | 10.0 | 2.9 | 2.8 |

<p align="center"><img src="docs/media/network.png" width="720" alt="Two separate groups: diapers with baby wipes, infant care, formula, baby food, prepaid phone cards and non-dairy drinks; beer with cigars, wine, liquor and lawn and garden. A dashed line between diapers and beer reads 0.81 times, less than chance"></p>

In Instacart the top rules are wine, beer and spirits (alcohol is sold by separate stores in the app, so it arrives in its own orders), then cleaning, laundry and trash bags.

## Pitfall 1: big baskets make everything look related

<p align="center"><img src="docs/media/illusion.png" width="720" alt="Two histograms of 337,890 rules: plain lift is centered near 4, with 99.8% above 1; size-adjusted lift is centered on 1, with 60% above 1"></p>

Plain lift compares each pair with all baskets. But a weekly shop with 30 categories contains almost anything, and a quick trip with 3 contains almost nothing. So any two products appear together more often than chance predicts, just because both tend to be in the big trips. 99.8% of rules have lift above 1, and a "still above chance three months later" test with plain lift passes 98% of all rules, including random ones.

The size-adjusted lift fixes this. For each basket with A, the expected chance of B comes from baskets with the same number of other items. With it, 60% of rules are above 1, and the three-month test passes 16% of them.

## Pitfall 2: without a minimum support, lift picks flukes

<p align="center">
  <img src="docs/media/rare_pairs.png" width="460" alt="Line chart: share of the top 50 pairs by lift that held, by minimum baskets. Complete Journey: 42% with at least 2 baskets, 54% with 3, 60% with 5, 88% with 10, 100% from 20 on. Instacart: 96% up to 10, then 100%">
  <img src="docs/media/error_rare.png" width="400" alt="Table: pairs with top lift and 2 to 5 baskets in January to June, like baby food with natural non-food items, lift 258, zero baskets in October to December">
</p>

For this test I used pairs only, with no minimum support. The top of the lift ranking fills with pairs seen in 2 or 3 baskets. One example: lift 258 from 2 baskets, and no basket with the pair in October–December. When I required at least 20 baskets, every top-50 pair held. Instacart has more baskets per category, so the problem barely appears there (96% held).

## The beer and diapers example

The story every data course tells: a retailer found beer and diapers in the same baskets between 5 and 7 pm. Beer + diapers is too rare to pass the 0.1% minimum support, so I counted it directly, over the whole year:

| Segment | Baskets with diapers | With both | Expected (same size) | Size-adjusted lift [95% CI] |
|---|---|---|---|---|
| Complete Journey, all | 2,618 | **144** | **177** | **0.81** [0.63–1.01] |
| 5–7 pm | 323 | 22 | 23 | 0.94 [0.57–1.36] |
| customers with kids | 763 | 48 | 54 | 0.89 [0.54–1.35] |
| customers with kids, 5–7 pm | 128 | 13 | 11 | 1.20 [0.56–1.90] |
| Instacart, all | 2,030 | 13 | 19 | 0.70 [0.36–1.09] |

- **No segment shows the pair.** Every interval includes 1 or is below it.
- **The pair exists at the customer level.** Of the 480 customers who bought diapers, 317 (66%) also bought beer at some point in the year, against 49% of the others: lift 1.26 [1.18–1.33]. Same customers, different trips.
- **What goes with diapers** is baby wipes (10×), infant care (9×), formula and baby food (7×). Beer is 133rd of 185.
- **Origin:** a 1992 analysis by Teradata for Osco Drug, in about 25 stores. Osco never moved the products closer ([Power, *DSS News*, 2002](http://dssresources.com/faq/article.php?id=41)).

The intervals here come from a **cluster bootstrap by customer** (2,000 resamples), because the same customer buys the same things every week. Only 801 of the 2,469 customers have demographic data, so the "kids" rows come from 288 customers.

## What went wrong along the way

| Problem | What I did |
|---|---|
| mlxtend's Apriori ran out of memory (12 GB) | Turned on `low_memory=True`; it then took 4 s |
| 99.8% of rules had lift above 1, so every pair looked "bought together" | Created the size-adjusted lift |
| The first three-month test used plain lift and passed 98% of all rules, random ones included | Switched the test to the size-adjusted lift |
| At 0.5% minimum support every lift ranking held 100%, so the rare-item problem I expected did not appear | Lowered the support to 0.1% and added a pairs-only test with no minimum: below ~10 baskets, only 42–60% held |
| On validation many options tied at 100%. My first tie-break (highest support) chose 2%, which hides the confidence problem. I switched to lowest support after I had already seen both result tables | Lift is chosen either way. `holdout.json` has the test results for every support |
| Beer + diapers is too rare to appear in the mined rules | Counted it directly over the whole year |
| The Poisson interval assumes baskets are independent, but the same customers shop every week | Used a bootstrap by customer for the beer and diapers intervals |
| A first run used product types and got lift 1.01 for beer and diapers. With categories, "beer" includes 20 non-alcoholic products and the lift is 0.90 | Used categories for every item |
| In Instacart, beer is in under 1% of orders and comes with wine and spirits from separate stores | Left it as is. The Complete Journey is the main dataset; Instacart confirms the results |

## The data

| Dataset | Contents | Used |
|---|---|---|
| **The Complete Journey** (84.51° / dunnhumby), from the R package [`completejourney`](https://github.com/bradleyboehmke/completejourney), commit `5b5d061` | One year (2017) of 2,469 customers (households) at a US grocery chain: 1.47 million item lines, 92,331 products in 303 categories, purchase time, and demographics for 801 customers | `transactions.rds` (12.8 MB), `products.rda`, `demographics.rda`; 141,079 baskets |
| **Instacart Online Grocery Shopping 2017**, free copy [`attik/Instacart-Market-Basket-Analysis`](https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis), revision `ff7fd35` | 3.4 million orders from 206,000 customers, 50,000 products in 134 aisles, hour and weekday of each order | `order_products__train.csv` (131,209 last orders); the first 25 MB of `order_products__prior.csv` (150,573 past orders, a random sample because order ids are not in time order); `orders.csv`, products and aisles. About 160 MB |

## How to reproduce

Linux or macOS, Python 3.12 and [uv](https://docs.astral.sh/uv/). About 1 GB of RAM.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/01_fetch.py       # both datasets, ~170 MB (~1 min)
python scripts/02_prepare.py     # baskets and periods (5 s)
python scripts/03_legend.py      # beer and diapers, partners, customers (20 s)
python scripts/04_mine.py        # Apriori, FP-Growth, Eclat and the rules (4 min)
python scripts/05_holdout.py     # choices on validation, results on test (25 s)
python scripts/06_figures.py     # README images and video data (3 s)
```

Each script has its parameters at the top. `05_holdout.py` saves every validation and test result in `data/output/holdout.json`.

## Try it on your own baskets

[`scripts/basketlore.py`](scripts/basketlore.py) reads any CSV with one row per item and the columns `basket` and `item`:

```bash
python scripts/basketlore.py top my_baskets.csv --min-baskets 20    # the strongest pairs
python scripts/basketlore.py partners my_baskets.csv "diapers"      # what goes with an item
python scripts/basketlore.py pair my_baskets.csv "beer" "diapers"   # is a pair more than chance?
```

```
baskets with 'DIAPERS & DISPOSABLES': 2,618; with both: 144; by chance: 177.5
size-adjusted lift 0.81 (95%: 0.68 to 0.96)  -> less than chance
```

This interval assumes baskets are independent, so it is narrower than the bootstrap by customer used above.

## Repository layout

Each script is one step and reads only what the previous steps wrote.

| Script | What it does | Algorithms and techniques | Writes |
|---|---|---|---|
| [`01_fetch.py`](scripts/01_fetch.py) | Downloads both datasets at fixed revisions. From Instacart's 578 MB file of past orders, downloads only the first 25 MB (a random sample of orders). | HTTP Range request | `data/raw/` |
| [`02_prepare.py`](scripts/02_prepare.py) | Builds the baskets: each purchase becomes a set of categories (The Complete Journey) or aisles (Instacart), without fuel, coupons and bottle deposits. Adds each basket's period (train, validation, test), hour, size and customer demographics. | Temporal split (The Complete Journey), split by customer with a fixed seed (Instacart) | `data/output/*_items.parquet`, `*_baskets.parquet` |
| [`03_legend.py`](scripts/03_legend.py) | Tests beer and diapers overall and by segment (5–7 pm, customers with kids). Ranks the real partners of diapers and of beer, and measures the pair at customer level. | Lift, size-adjusted lift, cluster bootstrap by customer (2,000 resamples) | `data/output/legend.json` |
| [`04_mine.py`](scripts/04_mine.py) | Finds the frequent itemsets in the train period, checks that the three algorithms agree, times each one, and builds the association rules. | **Apriori** and **FP-Growth** (mlxtend), **Eclat** (bitsets, written here), `association_rules`; support, confidence, lift, leverage, conviction, Zhang, size-adjusted lift | `data/output/rules_*.parquet`, `mining.json` |
| [`05_holdout.py`](scripts/05_holdout.py) | Ranks the rules by each measure and counts how many of the top 50 held. Chooses measure and minimum support on validation, then measures once on test. Also tests rare pairs with no minimum support. | Temporal holdout, exact Poisson interval of the size-adjusted lift, random baseline | `data/output/holdout.json`, `rules_*_checked.parquet` |
| [`06_figures.py`](scripts/06_figures.py) | Draws the README images and the video material: the product network with fixed positions, and every number shown in the video. | matplotlib, networkx | `docs/media/*.png`, `data/output/video/` |
| [`common.py`](scripts/common.py) | Shared code: paths, the beer and diaper item names in each dataset, the `Baskets` class and the Poisson interval. | One-hot basket × item matrix, expected count by basket size (size-adjusted lift), exact Poisson interval | — |
| [`basketlore.py`](scripts/basketlore.py) | Command-line tool for your own CSV: `top`, `partners` and `pair` (see above). | Size-adjusted lift, Poisson interval | prints to the screen |

`data/` is not in git. Running the scripts rebuilds it.

## Limitations

- **Categories, not products.** Rules between 92,000 products would be too sparse, so "beer" is the whole beer category. Product-level rules could behave differently.
- **Two recent US datasets:** a grocery chain in 2017 and a delivery app.
- **Itemsets of up to 3 categories,** and one category on the right side of each rule.
- **"Held" is a statistical test:** above chance with 95% confidence. A weak but real rule can fail it in a quarter with few baskets.
- **Instacart is a sample:** the first 25 MB of past orders plus each customer's last order, with no dates.
- **The beer and diapers segments are small:** 13 to 48 baskets with both items, so their intervals are wide. Neither dataset says who made the purchase.

## Credits and licenses

- **Code:** © 2026 Claudio Escudero, [CC BY-NC 4.0](LICENSE), non-commercial use only.
- **Data:** *The Complete Journey*, © 84.51° (dunnhumby), through the R package `completejourney` by Bradley Boehmke and Justin Ellis. *The Instacart Online Grocery Shopping Dataset 2017*, accessed from https://www.instacart.com/datasets/grocery-shopping-2017, through the Hugging Face copy by `attik`; non-commercial use. The data are downloaded from their sources, not redistributed.
- **Algorithms:** Apriori (Agrawal and Srikant, VLDB 1994), FP-Growth (Han, Pei and Yin, SIGMOD 2000), Eclat (Zaki, IEEE TKDE 2000), Zhang's metric (Zhang, PAKDD 2000), through [mlxtend](https://github.com/rasbt/mlxtend) (Raschka, *JOSS*, 2018).
- **Beer and diapers:** Daniel J. Power, *What is the "true story" about data mining, beer and diapers?*, DSS News 3(23), 2002.
- **Related studies:** [tillscope](https://github.com/escudero/tillscope) and [skuscope](https://github.com/escudero/skuscope), which look at the basket and the shelf with a camera.
