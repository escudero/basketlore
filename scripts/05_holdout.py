"""Step 5: the answer key. Do the rules found in the first half still hold later?

  python scripts/05_holdout.py

A rule "A -> B" mined in the mine period is a claim: baskets with A hold B more often than other
baskets of the same size. In a later period the rule **held** if that is still true with 95%
confidence: the lower end of the exact Poisson interval of its size-adjusted lift is above 1.
The plain lift is useless as a check: big baskets make nearly every pair look "bought together",
so the script also reports it, to show that. Next to "held", the median size-adjusted lift of
the top rules in the later period says how strong they still are.

Ranking: a store would act on the top N rules. Each measure (support, confidence, lift...)
ranks the item sets (each set counted once, by its best rule), and the score is the share of
the top N that held. The minimum support and the measure are chosen on **validation** (ties go to
the lower support, which leaves more rules to act on and lets rare items in, then to the
measure listed first); **test** is measured once, with those
choices fixed. The baseline is a random pick among the same rules.

A last check uses pairs only, with no minimum support (just a minimum count of baskets), to see
what happens to lift when rare items are allowed in.

Writes data/output/holdout.json and data/output/rules_<dataset>_checked.parquet.
"""
import numpy as np
import pandas as pd

from common import NAMES, OUT, Baskets, poisson_ratio_ci, write_json

# --- parameters -------------------------------------------------------------------------------
TOP_N = 50                                         # rules a store would look at
TOP_N_CURVE = [10, 20, 50, 100, 200]               # reported, not chosen
MIN_SUPPORTS = [0.001, 0.002, 0.005, 0.01, 0.02]   # chosen on validation
MEASURES = ["support", "confidence", "lift", "leverage", "conviction", "zhang",
            "adjusted_lift", "adjusted_lift_low"]
LEVEL = 0.95
PAIR_MIN_COUNTS = [2, 3, 5, 10, 20, 50]            # pairs only, no minimum support
# -----------------------------------------------------------------------------------------------


def check(rules, b):
    """Observed and size-adjusted expected counts of every rule in the baskets b."""
    obs, exp, n_a, n_c = b.rule_counts(rules).T
    plain_exp = n_a * n_c / len(b)
    with np.errstate(divide="ignore", invalid="ignore"):
        low, _ = poisson_ratio_ci(obs, exp, LEVEL)
        plain_low, _ = poisson_ratio_ci(obs, plain_exp, LEVEL)
        return pd.DataFrame({"observed": obs, "expected": exp, "adjusted_lift": obs / exp,
                             "held": low > 1, "lift": obs / plain_exp,
                             "held_plain": plain_low > 1})


def top_sets(rules, measure, min_support, n):
    """Top n item sets by a measure, each set represented by its best-scoring rule."""
    r = rules[rules.support >= min_support]
    r = r.sort_values([measure, "support"], ascending=False, kind="stable")
    return r.drop_duplicates("itemset").head(n)


def score(rules, period, measure, min_support, n, col="held"):
    top = top_sets(rules, measure, min_support, n)
    if col == "strength":
        return float(top[f"{period}_adjusted_lift"].median())
    return float(top[f"{period}_{col}"].mean())


def pairs_without_support(dataset, measure="lift"):
    """Pairs only, any support: does the top of the lift ranking still hold in test?"""
    mine, test = Baskets.load(dataset, "mine"), Baskets.load(dataset, "test")
    o, _ = mine.pair_matrices()
    count = np.diag(o)
    with np.errstate(divide="ignore", invalid="ignore"):
        lift = o * len(mine) / np.outer(count, count)
    ot, et = test.pair_matrices()
    with np.errstate(divide="ignore", invalid="ignore"):
        low, _ = poisson_ratio_ci(ot, et, LEVEL)
    iu = np.triu_indices_from(o, 1)
    df = pd.DataFrame({"a": mine.items[iu[0]], "b": mine.items[iu[1]], "mine_baskets": o[iu],
                       "lift": lift[iu], "test_baskets": ot[iu], "test_expected": et[iu],
                       "held": low[iu] > 1})
    rows = []
    for mc in PAIR_MIN_COUNTS:
        top = df[df.mine_baskets >= mc].sort_values(measure, ascending=False).head(TOP_N)
        rows.append({"min_baskets": mc, "held": float(top.held.mean()),
                     "median_baskets": float(top.mine_baskets.median())})
    worst = (df[df.mine_baskets >= PAIR_MIN_COUNTS[0]].sort_values(measure, ascending=False)
             .head(TOP_N).query("not held"))
    return rows, worst.head(10).to_dict("records")


def main():
    report = {"top_n": TOP_N, "level": LEVEL}
    for dataset in ["cj", "ic"]:
        rules = pd.read_parquet(OUT / f"rules_{dataset}.parquet")
        print(f"\n{NAMES[dataset]}: {len(rules):,} rules from the mine period", flush=True)
        for period in ["validation", "test"]:
            b = Baskets.load(dataset, period=period)
            c = check(rules, b)
            for col in c.columns:
                rules[f"{period}_{col}"] = c[col].values
            print(f"  {period}: {len(b):,} baskets; held (size-adjusted): "
                  f"{rules[f'{period}_held'].mean():.0%} of all rules, "
                  f"held (plain lift): {rules[f'{period}_held_plain'].mean():.0%}", flush=True)
        rules.to_parquet(OUT / f"rules_{dataset}_checked.parquet", index=False)

        # choices on validation
        grid = pd.DataFrame([{"min_support": ms, "measure": m,
                              "validation": score(rules, "validation", m, ms, TOP_N)}
                             for ms in MIN_SUPPORTS for m in MEASURES])
        best = grid.sort_values(["validation", "min_support"], ascending=[False, True],
                                kind="stable").iloc[0]
        print(f"  validation, share of the top {TOP_N} that held:")
        print(grid.pivot(index="measure", columns="min_support", values="validation")
              .loc[MEASURES].map(lambda v: f"{v:.0%}").to_string())
        print(f"  chosen: {best.measure} with min support {best.min_support}")

        # test: every measure at the chosen support, plus the random baseline
        ms = best.min_support
        pool = rules[rules.support >= ms].drop_duplicates("itemset")
        table = {}
        for m in MEASURES:
            table[m] = {f"top{n}": score(rules, "test", m, ms, n) for n in TOP_N_CURVE}
            table[m]["strength"] = score(rules, "test", m, ms, TOP_N, "strength")
            table[m]["plain_check"] = score(rules, "test", m, ms, TOP_N, "held_plain")
        table["random"] = {f"top{n}": float(pool.test_held.mean()) for n in TOP_N_CURVE}
        table["random"]["strength"] = float(pool.test_adjusted_lift.median())
        table["random"]["plain_check"] = float(pool.test_held_plain.mean())
        print(f"  test (min support {ms}): share of the top N that held, median size-adjusted "
              f"lift of the top {TOP_N} in test, and share held by the plain-lift check:")
        print(pd.DataFrame(table).T.map(lambda v: f"{v:.2f}").to_string())

        pairs, worst = pairs_without_support(dataset)
        print("  pairs only, no minimum support: share of the top 50 by lift that held in test")
        for r in pairs:
            print(f"    at least {r['min_baskets']:3d} baskets: {r['held']:.0%} "
                  f"(median {r['median_baskets']:.0f} baskets)")
        test_grid = pd.DataFrame([{"min_support": s, "measure": m,
                                   "test": score(rules, "test", m, s, TOP_N),
                                   "strength": score(rules, "test", m, s, TOP_N, "strength")}
                                  for s in MIN_SUPPORTS for m in MEASURES])

        chosen = top_sets(rules, best.measure, ms, TOP_N)
        report[dataset] = {
            "rules": len(rules), "itemsets_in_pool": len(pool),
            "validation_grid": grid.to_dict("records"),
            "chosen": {"measure": best.measure, "min_support": float(ms)},
            "test": table,
            "test_chosen": float(chosen.test_held.mean()),
            "all_rules_held_test": float(rules.test_held.mean()),
            "all_rules_held_plain_test": float(rules.test_held_plain.mean()),
            "share_mine_plain_lift_above_1": float((rules.lift > 1).mean()),
            "share_mine_adjusted_lift_above_1": float((rules.adjusted_lift > 1).mean()),
            "pairs_without_support": pairs, "pairs_without_support_failures": worst,
            "test_grid": test_grid.to_dict("records"),
            "top_chosen": chosen.head(20)[["antecedent", "consequent", "support", "confidence",
                                           "lift", "adjusted_lift", "test_adjusted_lift",
                                           "test_held"]].to_dict("records"),
        }
    write_json(OUT / "holdout.json", report)


if __name__ == "__main__":
    main()
