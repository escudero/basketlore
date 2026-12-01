# basketlore: do people who buy diapers also buy beer?

🌐 **English** · [Português (Brasil)](README.pt-BR.md)

**The most famous story in retail data science, checked against 420,000 real baskets.**

Every data course tells this story: a store found that people who buy diapers also buy beer. I wanted to see if it shows up in real shopping data. I looked for the pair in two public datasets, checked what really goes with diapers, and tested whether the "bought together" rules I found in January–June still held in October–December.

> A personal study by **Claudio Escudero** ([claudioescudero.com](https://claudioescudero.com) · [linkedin.com/in/claudioescudero](https://www.linkedin.com/in/claudioescudero/)). It is not a product or a library.

<p align="center"><img src="docs/media/hero.png" width="760" alt="Bar chart: what goes with diapers. Baby wipes and care 10 times more often than chance, infant care 9.3, infant formula 7.0, baby food 7.0, prepaid phone cards 3.5 ... beer 0.8 times, rank 133 of 185"></p>
<sub>Items in the 2,618 baskets with diapers, compared with baskets of the same size. 1× = chance. Beer is 133rd of 185, below chance. Data: The Complete Journey (84.51°), one year of a US grocery chain.</sub>

## In short

**The question.** The legend says a retailer saw beer and diapers in the same baskets between 5 and 7 pm. Does that happen in real data? And what do people really buy together?

- ❌ **I did not find the legend.** In The Complete Journey, 144 baskets had both. Chance would give **177**, so the pair is **0.81×** chance (95% interval: 0.63 to 1.01). Instacart: 13 against 19. Not at 5–7 pm either (22 against 23), nor in households with kids (48 against 54).
- ✅ **The same households buy both, just on different trips.** Over the year, 66% of the households that buy diapers also buy beer, against 49% of the other households.
- ✅ **Diapers go with other baby items:** baby wipes 10×, infant care 9×, formula and baby food 7×. Beer goes with wine, liquor and cigars.
- ✅ **Lift finds rules that last.** All of the top 50 rules by lift from January–June held in October–December, still 5.7× above chance. Same in Instacart. A random rule holds 24% of the time.
- ❌ **Confidence does not.** Only **16%** of its top 50 held.
- ❌ **Lift fails on rare items.** If a pair needs only 2 baskets to count, only **42%** of the top 50 held.
- ❌ **Plain lift calls almost everything related:** 99.8% of the 337,890 rules have lift above 1, because big weekly shops contain a bit of everything.

### Terms

This is a **market basket analysis** with **association rules**.

| Term | Meaning |
|---|---|
| basket | One trip to the store (or one Instacart order), as the set of product **categories** in it |
| rule A → B | "Baskets with A tend to have B" |
| support | Share of all baskets that have A and B |
| confidence | Share of the baskets with A that also have B |
| lift | How many times more often A and B appear together than chance. 1 = chance |
| size-adjusted lift | Lift computed only against baskets with the same number of other items. I created it for this study (see [below](#big-baskets-make-everything-look-related)) |
| held | Three months later, the rule was still above chance with 95% confidence |
| validation / test | July–September is used to choose the measure and the minimum support. October–December (test) is used once, for the results shown here |

## How it works

```mermaid
flowchart LR
    D["The Complete Journey<br/>Instacart"] --> P["Baskets of<br/>categories"]
    P --> L["The legend<br/>beer + diapers vs chance"]
    P --> M["Jan-Jun<br/>Apriori / FP-Growth / Eclat"]
    M --> R["Rules A → B<br/>support, confidence, lift..."]
    R --> V["Jul-Sep<br/>choose measure and support"]
    V --> T["Oct-Dec<br/>did the top 50 hold?"]
```

1. **Download** The Complete Journey (2,469 households, one year, with purchase time and household data) and a sample of Instacart (282,000 orders). About 170 MB.
2. **Build baskets.** Each trip becomes a set of categories: 297 in The Complete Journey, 132 aisles in Instacart. I removed coupons, fuel and bottle deposits. The Complete Journey is split by date: January–June to find rules, July–September for validation, October–December for test. Instacart has no dates: rules come from past orders, and each customer's last order is used for validation (half the customers) or test (the other half).
3. **Test the legend** over the whole year, at 5–7 pm and by type of household. Intervals come from a **cluster bootstrap by household**: I resample whole households, because a family buys the same things every week.
4. **Find rules.** **Apriori**, **FP-Growth** and **Eclat** find every itemset of up to 3 categories that appears in at least 0.1% of the January–June baskets (116,221 frequent itemsets). Each itemset becomes association rules A → B, scored by support, confidence, lift, leverage, conviction, Zhang's metric and the size-adjusted lift.
5. **Temporal holdout.** Each measure ranks the rules. On validation, the share of its top 50 that held decides the measure and minimum support. Test is measured only once, next to a random baseline.

## The legend

| Segment | Baskets | With diapers | With both | Expected (same size) | Size-adjusted lift [95%] | Plain lift [95%] |
|---|---|---|---|---|---|---|
| Complete Journey, all | 141,079 | 2,618 | **144** | **177** | **0.81** [0.63–1.01] | 0.90 [0.69–1.13] |
| 5–7 pm | 19,218 | 323 | 22 | 23 | 0.94 [0.57–1.36] | 1.16 [0.69–1.73] |
| households with kids | 26,174 | 763 | 48 | 54 | 0.89 [0.54–1.35] | 1.25 [0.76–1.86] |
| households with kids, 5–7 pm | 3,840 | 128 | 13 | 11 | 1.20 [0.56–1.90] | 1.72 [0.79–2.94] |
| households without kids | 46,719 | 677 | 44 | 50 | 0.88 [0.55–1.25] | 1.00 [0.59–1.49] |
| Instacart, all | 281,732 | 2,030 | 13 | 19 | 0.70 [0.36–1.09] | 0.73 [0.38–1.13] |
| Instacart, 5–7 pm | 34,925 | 248 | 0 | 3 | 0 | 0 |

<p align="center"><img src="docs/media/legend.png" width="760" alt="Dot plot: size-adjusted lift of beer and diapers with 95% intervals, all near or below 1"></p>

- **No segment shows the pair.** Every interval includes 1 or is below it. The closest is "households with kids, 5–7 pm": 13 baskets against 11 expected, too few to conclude anything.
- **Plain lift is misleading for households with kids** (1.25). Their baskets are bigger, and bigger baskets are more likely to contain both items. Against baskets of the same size, the lift drops to 0.89.
- **The pair exists at the household level.** Of the 480 households that bought diapers, 317 (66%) also bought beer at some point in the year, against 49% of the others: lift 1.26 [1.18–1.33]. Someone looking at loyalty-card data sees the pair. Someone looking only at baskets does not.
- **Where the story came from.** In 1992, Thomas Blischok's team at Teradata analyzed about 25 Osco Drug stores and found beer and diapers sold together between 5 and 7 pm. Osco never moved the products closer ([Power, *DSS News*, 2002](http://dssresources.com/faq/article.php?id=41)). The "young fathers" and the shelf change were added in later retellings.
- Only 801 of the 2,469 households have demographic data, so the "kids" rows come from 288 households.

## What really goes together

<p align="center"><img src="docs/media/network.png" width="720" alt="Two separate groups: diapers with baby wipes, infant care, formula, baby food, prepaid phone cards and non-dairy drinks; beer with cigars, wine, liquor and lawn and garden. A dashed line between diapers and beer reads 0.81 times, less than chance"></p>

The strongest pairs in The Complete Journey, January–June (at least 0.1% of baskets), and their strength in October–December:

| Pair | Baskets with both, Jan–Jun | Lift | Size-adjusted lift | Size-adjusted, Oct–Dec |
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

These are products people use together: cat food with cat litter, pasta sauce with pasta. In Instacart the top pairs are wine, beer and spirits (alcohol is sold by separate stores in the app, so it arrives in its own orders), then cleaning, laundry and trash bags.

## Do the rules hold three months later?

<p align="center"><img src="docs/media/holdout.png" width="800" alt="Bar charts: share of the top 50 rules by each measure that held later. Complete Journey: lift 100%, size-adjusted lift 100%, Zhang 100%, leverage 88%, support 72%, conviction 28%, confidence 16%, random 24%. Instacart: 100, 100, 100, 100, 78, 94, 86, random 40"></p>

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
- **Confidence favors popular items.** Its top rule is "hot dogs + toothpaste → bread" (86% confidence). Bread is in a quarter of all baskets, so it shows up in most baskets with hot dogs anyway, and toothpaste adds nothing. A higher minimum support removes rare items like toothpaste from the left side and helps: 58% held at 0.5%, 90% at 2%. In Instacart the top rule is "fresh herbs + anything → fresh vegetables", which is really just herbs → vegetables (86% held).
- **Support favors big shops:** milk with bread, cheese with milk. These pairs are common, but against baskets of the same size they are barely above chance (1.10×).
- **How I chose:** on validation, lift, size-adjusted lift and Zhang all scored 100% at almost every support. I broke ties by the lowest support (more rules to use, and the hardest case for lift), then by plain lift, the measure everyone uses.

## Big baskets make everything look related

<p align="center"><img src="docs/media/illusion.png" width="720" alt="Two histograms of 337,890 rules: plain lift is centered near 4, with 99.8% above 1; size-adjusted lift is centered on 1, with 60% above 1"></p>

This was the problem that surprised me most. Plain lift compares each pair with all baskets. But a weekly shop with 30 categories contains almost anything, and a quick trip with 3 contains almost nothing. So any two products appear together more often than chance predicts, just because both tend to be in the big shops. Result: 99.8% of rules have lift above 1, and a "still above chance three months later" test with plain lift passes 98% of all rules, including random ones.

To fix it, I created the size-adjusted lift. For each basket with A, the expected chance of B comes from baskets with the same number of other items. With it, 60% of rules are above 1, and the three-month test passes 16% of them.

## Rare items: without a minimum count, lift picks flukes

<p align="center">
  <img src="docs/media/rare_pairs.png" width="460" alt="Line chart: share of the top 50 pairs by lift that held, by minimum baskets. Complete Journey: 42% with at least 2 baskets, 54% with 3, 60% with 5, 88% with 10, 100% from 20 on. Instacart: 96% up to 10, then 100%">
  <img src="docs/media/error_rare.png" width="400" alt="Table: pairs with top lift and 2 to 5 baskets in January to June, like baby food with natural non-food items, lift 258, zero baskets in October to December">
</p>

For this test I used pairs only, with no minimum support. The top of the lift ranking fills with pairs seen in only 2 or 3 baskets. One example: lift 258 from 2 baskets, and no basket with the pair in October–December. When I required at least 20 baskets, every top-50 pair held. Instacart has more baskets per category, so the problem barely appears there (96% held).

## Choosing the algorithm

The three algorithms must return exactly the same itemsets, and they did (116,221 in The Complete Journey, 32,108 in Instacart). Only speed differs:

| Algorithm | Complete Journey (68,012 baskets) | Instacart (150,573 orders) |
|---|---|---|
| Apriori (mlxtend 0.25.0, `low_memory=True`) | 4.0 s | 2.3 s |
| FP-Growth (mlxtend 0.25.0) | 49.2 s | 17.0 s |
| **Eclat** (bitsets, 30 lines I wrote here) | **2.5 s** | **1.1 s** |

I expected FP-Growth to win, but mlxtend's version is pure Python. With about 300 categories, Eclat's bitsets fit in memory and win. mlxtend's Apriori with default settings ran out of memory (12 GB).

I used no pretrained model and no GPU: everything runs on a laptop CPU.

## What went wrong along the way

| Problem | What I did |
|---|---|
| mlxtend's Apriori ran out of memory (12 GB) | Turned on `low_memory=True`; it then took 4 s |
| 99.8% of rules had lift above 1, so every pair looked "bought together" | Created the size-adjusted lift |
| The first three-month test used plain lift and passed 98% of all rules, random ones included | Switched the test to the size-adjusted lift |
| At 0.5% minimum support every lift ranking held 100%, so the rare-item problem I expected did not appear | Lowered the support to 0.1% and added a pairs-only test with no minimum: below ~10 baskets, only 42–60% held |
| On validation many options tied at 100%. My first tie-break (highest support) chose 2%, which hides the confidence problem. I switched to lowest support after I had already seen both result tables | Lift is chosen either way. `holdout.json` has the test results for every support |
| Beer + diapers is too rare to appear in the mined rules (under 0.1% of baskets) | Gave the legend its own step, over the whole year, with exact counts |
| The Poisson interval assumes baskets are independent, but the same households shop every week | Used a bootstrap by household for the legend's intervals (2,000 resamples) |
| A first run used product types and got lift 1.01. With categories, "beer" includes 20 non-alcoholic products and the lift is 0.90 | Used categories for every item, so beer and diapers are treated like everything else |
| Only 801 of 2,469 households have demographic data | The "kids" rows rest on 288 households, and I say so above |
| In Instacart, beer is in under 1% of orders and comes with wine and spirits from separate stores | Left it as is. Instacart is the replication; The Complete Journey is the main dataset |

## The data

| Dataset | Contents | Used |
|---|---|---|
| **The Complete Journey** (84.51° / dunnhumby), from the R package [`completejourney`](https://github.com/bradleyboehmke/completejourney), commit `5b5d061` | One year (2017) of 2,469 households at a US grocery chain: 1.47 million item lines, 92,331 products in 303 categories, purchase time, and demographics (age, income, kids) for 801 households | `transactions.rds` (12.8 MB), `products.rda`, `demographics.rda`; 141,079 baskets |
| **Instacart Online Grocery Shopping 2017**, free copy [`attik/Instacart-Market-Basket-Analysis`](https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis), revision `ff7fd35` | 3.4 million orders from 206,000 customers, 50,000 products in 134 aisles, hour and weekday of each order | `order_products__train.csv` (131,209 last orders); the first 25 MB of `order_products__prior.csv` (150,573 past orders, a random sample because order ids are not in time order); `orders.csv`, products and aisles. About 160 MB |

## How to reproduce

Linux or macOS, Python 3.12 and [uv](https://docs.astral.sh/uv/). About 1 GB of RAM.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/01_fetch.py       # both datasets, ~170 MB (~1 min)
python scripts/02_prepare.py     # baskets and periods (5 s)
python scripts/03_legend.py      # beer and diapers, partners, households (20 s)
python scripts/04_mine.py        # Apriori, FP-Growth, Eclat and the rules (4 min)
python scripts/05_holdout.py     # choices on validation, results on test (25 s)
python scripts/06_figures.py     # README images and video data (3 s)
```

Each script has its parameters at the top. `05_holdout.py` saves every validation and test result in `data/output/holdout.json`.

## Try it on your own baskets

[`scripts/basketlore.py`](scripts/basketlore.py) reads any CSV with one row per item and the columns `basket` and `item`:

```bash
python scripts/basketlore.py pair my_baskets.csv "beer" "diapers"   # more than chance?
python scripts/basketlore.py partners my_baskets.csv "diapers"      # what goes with it
python scripts/basketlore.py top my_baskets.csv --min-baskets 20    # the strongest pairs
```

```
baskets with 'DIAPERS & DISPOSABLES': 2,618; with both: 144; by chance: 177.5
size-adjusted lift 0.81 (95%: 0.68 to 0.96)  -> less than chance
```

This interval assumes baskets are independent, so it is narrower than the household bootstrap used above.

## Repository layout

Each script is one step and reads only what the previous steps wrote.

| Script | What it does | Algorithms and techniques | Writes |
|---|---|---|---|
| [`01_fetch.py`](scripts/01_fetch.py) | Downloads both datasets at fixed revisions. From Instacart's 578 MB file of past orders, downloads only the first 25 MB (a random sample of orders). | HTTP Range request | `data/raw/` |
| [`02_prepare.py`](scripts/02_prepare.py) | Builds the baskets: each purchase becomes a set of categories (The Complete Journey) or aisles (Instacart), without fuel, coupons and bottle deposits. Adds each basket's period (mine, validation, test), hour, size and household demographics. | Temporal split (The Complete Journey), split by customer with a fixed seed (Instacart) | `data/output/*_items.parquet`, `*_baskets.parquet` |
| [`03_legend.py`](scripts/03_legend.py) | Tests the legend overall and by segment (5–7 pm, households with kids). Ranks the real partners of diapers and of beer, and measures the pair at household level. | Lift, size-adjusted lift, cluster bootstrap by household (2,000 resamples) | `data/output/legend.json` |
| [`04_mine.py`](scripts/04_mine.py) | Finds the frequent itemsets in the mine period, checks that the three algorithms agree, times each one, and builds the association rules. | **Apriori** and **FP-Growth** (mlxtend), **Eclat** (bitsets, written here), `association_rules`; support, confidence, lift, leverage, conviction, Zhang, size-adjusted lift | `data/output/rules_*.parquet`, `mining.json` |
| [`05_holdout.py`](scripts/05_holdout.py) | Ranks the rules by each measure and counts how many of the top 50 held. Chooses measure and minimum support on validation, then measures once on test. Also tests rare pairs with no minimum support. | Temporal holdout, exact Poisson interval of the size-adjusted lift, random baseline | `data/output/holdout.json`, `rules_*_checked.parquet` |
| [`06_figures.py`](scripts/06_figures.py) | Draws the README images and the video material: the product network with fixed positions, and every number shown in the video. | matplotlib, networkx | `docs/media/*.png`, `data/output/video/` |
| [`common.py`](scripts/common.py) | Shared code: paths, the beer and diaper item names in each dataset, the `Baskets` class and the Poisson interval. | One-hot basket × item matrix, expected count by basket size (size-adjusted lift), exact Poisson interval | — |
| [`basketlore.py`](scripts/basketlore.py) | Command-line tool for your own CSV: `partners`, `pair` and `top` (see above). | Size-adjusted lift, Poisson interval | prints to the screen |

`data/` is not in git. Running the scripts rebuilds it.

## Limitations

- **Categories, not products.** "Beer" is the whole beer category and "diapers" the whole diaper category. Specific brands could give a different result.
- **Two recent US datasets:** a grocery chain in 2017 and a delivery app. The original story was a drugstore in 1992, where quick trips for diapers are a larger share of visits.
- **I can't tell who shopped.** Neither dataset says who made the purchase, so I can't test the "young fathers" part.
- **Small segments.** The evening and "kids" segments have 13 to 48 baskets with both items, so their intervals are wide.
- **"Held" is a statistical test:** above chance with 95% confidence. A weak but real rule can fail it in a quarter with few baskets.
- **Instacart is a sample:** the first 25 MB of past orders plus each customer's last order, with no dates.

## Credits and licenses

- **Code:** © 2026 Claudio Escudero, [CC BY-NC 4.0](LICENSE), non-commercial use only.
- **Data:** *The Complete Journey*, © 84.51° (dunnhumby), through the R package `completejourney` by Bradley Boehmke and Justin Ellis. *The Instacart Online Grocery Shopping Dataset 2017*, accessed from https://www.instacart.com/datasets/grocery-shopping-2017, through the Hugging Face copy by `attik`; non-commercial use. The data are downloaded from their sources, not redistributed.
- **Algorithms:** Apriori (Agrawal and Srikant, VLDB 1994), FP-Growth (Han, Pei and Yin, SIGMOD 2000), Eclat (Zaki, IEEE TKDE 2000), Zhang's metric (Zhang, PAKDD 2000), through [mlxtend](https://github.com/rasbt/mlxtend) (Raschka, *JOSS*, 2018).
- **The legend:** Daniel J. Power, *What is the "true story" about data mining, beer and diapers?*, DSS News 3(23), 2002.
- **Related studies:** [tillscope](https://github.com/escudero/tillscope) and [skuscope](https://github.com/escudero/skuscope), which look at the basket and the shelf with a camera.
