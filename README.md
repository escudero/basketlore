# basketlore: do people who buy diapers also buy beer?

🌐 **English** · [Português (Brasil)](README.pt-BR.md)

**The most famous story in retail data science, checked against 420,000 real baskets.**
Every data course tells it: a store found that people who buy diapers also buy beer. This study looks for the pair in two public datasets, finds out what really goes with diapers, and checks whether the "bought together" rules of the first half of the year still hold at the end of it.

> A personal study by **Claudio Escudero** ([claudioescudero.com](https://claudioescudero.com) · [linkedin.com/in/claudioescudero](https://www.linkedin.com/in/claudioescudero/)). It is not a product or a library.

<p align="center"><img src="docs/media/hero.png" width="760" alt="Bar chart: what goes with diapers. Baby wipes and care 10 times more often than chance, infant care 9.3, infant formula 7.0, baby food 7.0, prepaid phone cards 3.5 ... beer 0.8 times, rank 133 of 185"></p>
<sub>What is in the 2,618 baskets with diapers, against baskets of the same size without them. Beer lands at rank 133 of 185, below chance. Data: The Complete Journey (84.51°), one year, 2,467 households.</sub>

## In short

**The question.** The legend says that a retailer found beer and diapers in the same basket, between 5 and 7 pm, and put them side by side. Does the pair show up in real shopping data? And what do the data say is really bought together?

- ❌ **The legend did not show up.** In The Complete Journey, 144 baskets had both, where chance gives **177**: **0.81×** (95% interval 0.63 to 1.01). In Instacart, 13 against 19. It did not show up between 5 and 7 pm (22 against 23) or in homes with kids (48 against 54) either.
- ✅ **The same homes buy both, on different trips.** 66% of the homes that buy diapers also buy beer during the year, against 49% of the others. The pair is about the household, not the basket.
- ✅ **What goes with diapers is the baby aisle:** baby wipes 10×, infant care 9×, formula and baby food 7×. Beer goes with wine, liquor and cigars.
- ✅ **The strongest rules are real.** The 50 rules with the highest lift in January–June all held in October–December (**100%**, still 5.7× above chance), and all 50 held in Instacart too. A random rule holds 24% of the time.
- ❌ **Two textbook measures mislead.** Ranked by **confidence**, only **16%** of the top 50 held; with no minimum count, lift picks flukes: of the top 50 pairs seen in at least 2 baskets, **42%** held.
- ❌ **The plain lift says everything is related:** 99.8% of the 337,890 rules have lift above 1, because a big weekly shop holds a bit of everything.

**Words used here:** this is a **market basket analysis** with **association rules**. A **basket** is one trip to the store (or one Instacart order), seen as the set of product **categories** in it (beer, diapers, cat food...). A **rule** "A → B" says that baskets with A tend to have B. **Support** is the share of baskets with A and B; **confidence** is the share of baskets with A that also have B; **lift** is how many times more often A and B come together than if they were independent (1 = chance). The **size-adjusted lift** compares the baskets with A only with baskets that have the same number of other items, so a big shop does not count as a relationship. A rule **held** if, three months later, it was still above chance with 95% confidence. **Validation** (July–September) is where the measure and the minimum support were chosen; **test** (October–December, never used for any choice) measures the results shown here.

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

1. **Fetch.** The Complete Journey (2,469 households, one year of a US grocery chain, with time of purchase and household data) and a sample of Instacart (282,000 orders), about 170 MB.
2. **Baskets.** Each trip becomes a set of categories (297 in The Complete Journey, 132 Instacart aisles). Coupons, fuel and bottle deposits are left out. Each basket gets a period: January–June to find the rules, July–September for validation, October–December for test. Instacart has no dates, so the rules come from past orders and are checked on each user's last order, half for validation and half for test.
3. **The legend.** Count the baskets with diapers, with beer and with both, and compare with chance, over the whole year, at 5–7 pm and by household type. The intervals come from a **cluster bootstrap by household**, which resamples whole households, because a family buys the same things week after week.
4. **Find the rules.** **Apriori**, **FP-Growth** and **Eclat** find every itemset of up to 3 categories present in at least 0.1% of the January–June baskets (116,221 frequent itemsets), and every itemset becomes association rules "A → B" with the usual measures (support, confidence, lift, leverage, conviction and Zhang), plus the size-adjusted lift.
5. **Temporal holdout.** Each measure ranks the rules; the share of its top 50 that still held is measured on validation, to choose, and then once on test, against a random baseline.

## The legend

| Slice | Baskets | With diapers | With both | By chance (same size) | Size-adjusted lift [95%] | Plain lift [95%] |
|---|---|---|---|---|---|---|
| Complete Journey, all | 141,079 | 2,618 | **144** | **177** | **0.81** [0.63–1.01] | 0.90 [0.69–1.13] |
| 5–7 pm | 19,218 | 323 | 22 | 23 | 0.94 [0.57–1.36] | 1.16 [0.69–1.73] |
| homes with kids | 26,174 | 763 | 48 | 54 | 0.89 [0.54–1.35] | 1.25 [0.76–1.86] |
| homes with kids, 5–7 pm | 3,840 | 128 | 13 | 11 | 1.20 [0.56–1.90] | 1.72 [0.79–2.94] |
| homes without kids | 46,719 | 677 | 44 | 50 | 0.88 [0.55–1.25] | 1.00 [0.59–1.49] |
| Instacart, all | 281,732 | 2,030 | 13 | 19 | 0.70 [0.36–1.09] | 0.73 [0.38–1.13] |
| Instacart, 5–7 pm | 34,925 | 248 | 0 | 3 | 0 | 0 |

<p align="center"><img src="docs/media/legend.png" width="760" alt="Dot plot: size-adjusted lift of beer and diapers with 95% intervals, all near or below 1"></p>

- **No slice shows the pair.** Every interval includes 1 or sits below it. The closest to the legend is "homes with kids, 5–7 pm": 13 baskets against 11, too few to tell.
- **Plain lift points the wrong way in homes with kids** (1.25): their baskets are bigger, and big baskets hold both. Compared with baskets of the same size, it falls to 0.89.
- **Same home, different trips.** Of the 480 homes that bought diapers, 317 bought beer at some point (66%), against 49% of the others: lift 1.26 [1.18–1.33] at the household level. A store that sees the household (a loyalty card) sees the pair; the basket does not.
- **Where it came from.** The story traces back to a 1992 analysis by Thomas Blischok's team at Teradata for Osco Drug, about 25 stores: beer and diapers sold together between 5 and 7 pm. Osco never moved the products closer together ([Power, *DSS News*, 2002](http://dssresources.com/faq/article.php?id=41)). The "young fathers" and the shelf move came in later retellings.
- Household data cover 801 of the 2,469 households, so the "kids" rows rest on 288 homes.

## What really goes together

<p align="center"><img src="docs/media/network.png" width="720" alt="Two separate groups: diapers with baby wipes, infant care, formula, baby food, prepaid phone cards and non-dairy drinks; beer with cigars, wine, liquor and lawn and garden. A dashed line between diapers and beer reads 0.81 times, less than chance"></p>

The strongest pairs of January–June in The Complete Journey (at least 0.1% of the baskets), and how strong they still were in October–December:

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

Nothing surprising, and that is the point: the strong rules are things that are used together. In Instacart the top is wine with wine, beer and spirits (alcohol is sold by separate stores inside the app, so it comes in its own orders), then cleaning, laundry and trash bags.

## Do the rules hold three months later?

<p align="center"><img src="docs/media/holdout.png" width="800" alt="Bar charts: share of the top 50 rules by each measure that held later. Complete Journey: lift 100%, size-adjusted lift 100%, Zhang 100%, leverage 88%, support 72%, conviction 28%, confidence 16%, random 24%. Instacart: 100, 100, 100, 100, 78, 94, 86, random 40"></p>

Top 50 rules of January–June (minimum support 0.1%), checked in October–December:

| Ranked by | Held | Strength in Oct–Dec (median size-adjusted lift) |
|---|---|---|
| **lift** (chosen on validation) | **100%** | **5.7×** |
| size-adjusted lift | 100% | 6.9× |
| Zhang's metric | 100% | 5.7× |
| leverage | 88% | 1.14× |
| support (the most frequent pairs) | 72% | 1.10× |
| conviction | 28% | 1.14× |
| confidence | **16%** | 1.10× |
| random rule | 24% | 1.09× |

- **Lift works, with a minimum support.** Its top 50 all held, in both datasets, at every support tried (0.1% to 2%).
- **Confidence picks popular items.** Its top rules are "hot dogs + toothpaste → bread and buns" (86% confidence): bread is in a quarter of all baskets and in most baskets with hot dogs, and the toothpaste adds nothing. It gets better with a higher minimum support (58% at 0.5%, 90% at 2%), which removes the rare item on the left. In Instacart the top is "fresh herbs + anything → fresh vegetables", and herbs alone carry it (86%).
- **Support picks the big shop:** milk with bread, cheese with milk. True, but barely above chance once basket size is accounted for (1.10×).
- **Choosing on validation:** lift, size-adjusted lift and Zhang tied at 100% at almost every support; ties went to the lowest support (more rules to act on, and the hardest case for lift) and then to the plain lift, the textbook measure.

## Big baskets make everything look related

<p align="center"><img src="docs/media/illusion.png" width="720" alt="Two histograms of 337,890 rules: plain lift is centered near 4, with 99.8% above 1; size-adjusted lift is centered on 1, with 60% above 1"></p>

The plain lift compares A and B with independence across all baskets. But a weekly shop of 30 categories holds almost anything, and a quick trip of 3 holds almost nothing, so any two products "come together" more than independence predicts. 99.8% of the rules have lift above 1, and checking "still above chance three months later" with the plain lift passes 98% of all rules, random ones included. The size-adjusted lift compares the baskets with A only with baskets that have the same number of other items; then 60% of the rules are above 1, and the check passes 16% of them.

## Rare items: lift without a minimum count picks flukes

<p align="center">
  <img src="docs/media/rare_pairs.png" width="460" alt="Line chart: share of the top 50 pairs by lift that held, by minimum baskets. Complete Journey: 42% with at least 2 baskets, 54% with 3, 60% with 5, 88% with 10, 100% from 20 on. Instacart: 96% up to 10, then 100%">
  <img src="docs/media/error_rare.png" width="400" alt="Table: pairs with top lift and 2 to 5 baskets in January to June, like baby food with natural non-food items, lift 258, zero baskets in October to December">
</p>

With pairs only and no minimum support, the top of the lift ranking fills with pairs seen in 2 or 3 baskets: a lift of 258 from 2 baskets, gone in October–December. From about 20 baskets on, every top-50 pair held. Instacart's sample is larger per category and barely shows the problem (96%).

## Choosing the algorithm

The three algorithms must find exactly the same sets, and they did (116,221 in The Complete Journey, 32,108 in Instacart). Only the time changes:

| Algorithm | Complete Journey (68,012 baskets) | Instacart (150,573 orders) |
|---|---|---|
| Apriori (mlxtend, `low_memory=True`) | 4.0 s | 2.3 s |
| FP-Growth (mlxtend) | 49.2 s | 17.0 s |
| **Eclat** (bitsets, written here, 30 lines) | **2.5 s** | **1.1 s** |

FP-Growth is the fastest in theory, but mlxtend's is pure Python. With ~300 categories, the bitsets of Eclat fit in memory and win. Default Apriori in mlxtend did not finish: it ran out of the 12 GB of RAM.

## What went wrong along the way

| Problem | What was done |
|---|---|
| mlxtend's Apriori was killed for lack of memory (12 GB) on the first run | `low_memory=True`; it then took 4 s |
| 99.8% of the rules had lift above 1: every pair looked "bought together" | The size-adjusted lift, which compares baskets of the same size |
| The first check ("plain lift still above chance later") passed 98% of all rules, random ones too | The check uses the size-adjusted lift |
| At 0.5% minimum support every lift ranking held 100%, so the "rare items" problem the plan expected did not show up | Supports down to 0.1% and a pairs-only check with no minimum: below ~10 baskets, 42–60% held |
| Many ties at 100% on validation. The first tie rule (higher support) chose 2%, which hides the confidence problem; it was switched to the lowest support after both tables had been seen | The chosen measure is lift either way; `holdout.json` keeps the test table for every support |
| Beer + diapers was too rare to be among the mined rules (under 0.1% of baskets in January–June) | A separate step for the legend, over the whole year, with exact counts |
| The Poisson interval treats baskets as independent, and the same families shop every week | The legend's intervals resample whole households (2,000 times) |
| The pilot used product types (lift 1.01); the study uses categories, where beer includes 20 non-alcoholic products (lift 0.90) | Categories everywhere, so beer and diapers are measured like every other item |
| Only 801 of the 2,469 households have household data | The "kids" rows rest on 288 homes, and the README says so |
| Instacart: beer is in under 1% of orders and comes with wine and spirits from separate stores | Reported as is; Instacart is the replication, The Complete Journey the main dataset |

## The data

| Dataset | What it has | Used |
|---|---|---|
| **The Complete Journey** (84.51° / dunnhumby), from the R package [`completejourney`](https://github.com/bradleyboehmke/completejourney), commit `5b5d061` | One year (2017) of 2,469 households of a US grocery chain: 1.47 million item lines, 92,331 products in 303 categories, time of purchase, and household data (age, income, kids) for 801 households | `transactions.rds` (12.8 MB), `products.rda`, `demographics.rda`; 141,079 baskets |
| **Instacart Online Grocery Shopping 2017**, free copy [`attik/Instacart-Market-Basket-Analysis`](https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis), revision `ff7fd35` | 3.4 million orders of 206,000 users, 50,000 products in 134 aisles, hour and day of each order | `order_products__train.csv` (131,209 last orders), the first 25 MB of `order_products__prior.csv` (150,573 past orders, a random sample since order ids are not in time order), `orders.csv`, products and aisles; ~160 MB |

## The algorithms

No pretrained model, no GPU: everything runs on a laptop CPU.

| Piece | Where | Job |
|---|---|---|
| **Apriori**, **FP-Growth** | [mlxtend](https://github.com/rasbt/mlxtend) 0.25.0 | Frequent sets of categories |
| **Eclat** | `scripts/04_mine.py` | The same sets, with bitsets |
| `association_rules` | mlxtend | Support, confidence, lift, leverage, conviction, Zhang's metric |
| **Size-adjusted lift** | `scripts/common.py` | Lift against baskets of the same size |
| Cluster bootstrap, exact Poisson interval | `scripts/03_legend.py`, `scripts/common.py` | Uncertainty of the legend and the check of each rule |

## How to reproduce

Linux or macOS, Python 3.12 and [uv](https://docs.astral.sh/uv/). About 1 GB of RAM.

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install -r requirements.txt

python scripts/01_fetch.py       # both datasets, ~170 MB (~1 min)
python scripts/02_prepare.py     # baskets and periods (5 s)
python scripts/03_legend.py      # beer and diapers, partners, households (20 s)
python scripts/04_mine.py        # Apriori, FP-Growth, Eclat and the rules (4 min)
python scripts/05_holdout.py     # choices on validation, the check on test (25 s)
python scripts/06_figures.py     # the images of this README and the video data (3 s)
```

Every script has its parameters at the top. `05_holdout.py` writes `data/output/holdout.json` with the validation grid and the test table for every measure and support.

## Try it on your own baskets

[`scripts/basketlore.py`](scripts/basketlore.py) takes any CSV with one line per item in a basket (columns `basket` and `item`):

```bash
python scripts/basketlore.py pair my_baskets.csv "beer" "diapers"   # more than chance?
python scripts/basketlore.py partners my_baskets.csv "diapers"      # what goes with it
python scripts/basketlore.py top my_baskets.csv --min-baskets 20    # the strongest pairs
```

```
baskets with 'DIAPERS & DISPOSABLES': 2,618; with both: 144; by chance: 177.5
size-adjusted lift 0.81 (95%: 0.68 to 0.96)  -> less than chance
```

Its interval treats baskets as independent, so it is narrower than the household resampling used above.

## Repository layout

Each script is one step and reads only what the step before it wrote.

| Script | What it does | Algorithms and techniques | Writes |
|---|---|---|---|
| [`01_fetch.py`](scripts/01_fetch.py) | Downloads both datasets at fixed revisions. From Instacart's 578 MB file of past orders it downloads only the first 25 MB, a random sample of orders. | HTTP Range request | `data/raw/` |
| [`02_prepare.py`](scripts/02_prepare.py) | Builds the baskets: each purchase becomes a set of categories (The Complete Journey) or aisles (Instacart), without fuel, coupons and bottle deposits. Gives each basket its period (mine, validation, test), hour, size and household demographics. | Temporal split (CJ), split by customer with a fixed seed (Instacart) | `data/output/*_items.parquet`, `*_baskets.parquet` |
| [`03_legend.py`](scripts/03_legend.py) | Tests the legend overall and by slice (5–7 pm, homes with kids). Ranks the real partners of diapers and of beer and measures the pair at household level. | Lift, size-adjusted lift, cluster bootstrap by household (2,000 resamples) | `data/output/legend.json` |
| [`04_mine.py`](scripts/04_mine.py) | Finds the frequent itemsets of the mine period, checks that the three algorithms return the same itemsets, times each one and builds the association rules. | **Apriori** and **FP-Growth** (mlxtend), **Eclat** (bitsets, written here), `association_rules`; support, confidence, lift, leverage, conviction, Zhang and size-adjusted lift | `data/output/rules_*.parquet`, `mining.json` |
| [`05_holdout.py`](scripts/05_holdout.py) | Ranks the rules by each measure and counts how many of the top 50 held. Chooses the measure and minimum support on validation and measures once on test. Also checks rare pairs with no minimum support. | Temporal holdout, exact Poisson interval of the size-adjusted lift, random baseline | `data/output/holdout.json`, `rules_*_checked.parquet` |
| [`06_figures.py`](scripts/06_figures.py) | Draws the images of this README and the video material: the product network with fixed positions and every number the video shows. | matplotlib, networkx | `docs/media/*.png`, `data/output/video/` |
| [`common.py`](scripts/common.py) | Shared code: paths, the beer and diaper item names in each dataset, the `Baskets` class and the Poisson interval. | One-hot basket × item matrix, expected count by basket size (size-adjusted lift), exact Poisson interval | — |
| [`basketlore.py`](scripts/basketlore.py) | The tool for your own CSV: `partners`, `pair` and `top` (see above). | Size-adjusted lift, Poisson interval | prints to the screen |

`data/` is not in git: running the steps rebuilds it.

## Limitations

- **Categories, not products.** "Beer" is the beer category, "diapers" the diapers category. A brand-level legend could behave differently.
- **Two datasets, both from the US** and both recent: a 2017 grocery chain and an app. The original story was a drugstore in 1992, where a quick trip for diapers is a bigger share of the visits.
- **One basket, one shopper unknown.** Neither dataset says who was shopping, so "fathers" cannot be tested.
- **Small slices.** The evening and "kids" slices have 13 to 48 baskets with both; their intervals are wide.
- **The check is statistical.** "Held" means still above chance with 95% confidence; with fewer baskets in a quarter, weak but real rules can fail it.
- **Instacart is a sample**: the first 25 MB of past orders and each user's last order, with no dates.

## Credits and licenses

- **Code:** © 2026 Claudio Escudero, [CC BY-NC 4.0](LICENSE), non-commercial use only.
- **Data:** *The Complete Journey*, © 84.51° (dunnhumby), through the R package `completejourney` by Bradley Boehmke and Justin Ellis. *The Instacart Online Grocery Shopping Dataset 2017*, accessed from https://www.instacart.com/datasets/grocery-shopping-2017, through the Hugging Face copy by `attik`; non-commercial use. Data are downloaded from their sources, not redistributed.
- **Algorithms:** Apriori (Agrawal and Srikant, VLDB 1994), FP-Growth (Han, Pei and Yin, SIGMOD 2000), Eclat (Zaki, IEEE TKDE 2000), Zhang's metric (Zhang, PAKDD 2000), through [mlxtend](https://github.com/rasbt/mlxtend) (Raschka, *JOSS*, 2018).
- **The legend:** Daniel J. Power, *What is the "true story" about data mining, beer and diapers?*, DSS News 3(23), 2002.
- **Sister studies:** [tillscope](https://github.com/escudero/tillscope) and [skuscope](https://github.com/escudero/skuscope), which read the basket and the shelf with a camera.
