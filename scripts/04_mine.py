"""Step 4: find the item sets bought together and turn them into rules "who takes A takes B".

  python scripts/04_mine.py

Only the "mine" period is read (The Complete Journey: Jan-Jun 2017; Instacart: past orders).
Three algorithms find the frequent item sets: Apriori and FP-Growth from mlxtend, and a short
Eclat written here (mlxtend has none). They must return exactly the same sets; only the time
differs. Then every rule with one item on the right gets the textbook measures (support,
confidence, lift, leverage, conviction, Zhang) and the size-adjusted lift of common.py.

Writes data/output/rules_<dataset>.parquet and data/output/mining.json (times and counts).
"""
import time

import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth

from common import NAMES, OUT, Baskets, poisson_ratio_ci, write_json

# --- parameters -------------------------------------------------------------------------------
MIN_SUPPORT = 0.001   # an item set must be in 0.1% of the baskets; 05_holdout tries higher ones
MAX_LEN = 3           # pairs and trios
REPEATS = 3           # timing: best of 3
# -----------------------------------------------------------------------------------------------


def eclat(D, min_support, max_len):
    """Eclat: depth-first, each item set kept as a bitset of the baskets that hold it."""
    n = D.shape[0]
    min_count = int(np.ceil(min_support * n))
    bits = [np.packbits(D[:, j]) for j in range(D.shape[1])]
    count = lambda v: int(np.bitwise_count(v).sum())
    out = {}

    def grow(prefix, prefix_bits, candidates):
        for k, (j, bj) in enumerate(candidates):
            items = prefix + (j,)
            out[frozenset(items)] = count(bj) / n
            if len(items) < max_len:
                nxt = []
                for j2, b2 in candidates[k + 1:]:
                    inter = bj & b2
                    if count(inter) >= min_count:
                        nxt.append((j2, inter))
                if nxt:
                    grow(items, bj, nxt)

    singles = [(j, b) for j, b in enumerate(bits) if count(b) >= min_count]
    grow((), None, singles)
    return out


def as_sets(df, columns):
    return {frozenset(columns[list(s)] if not isinstance(next(iter(s)), str) else s): sup
            for s, sup in zip(df.itemsets, df.support)}


def timed(fn):
    best, result = np.inf, None
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - t0)
    return result, best


def mine(dataset):
    b = Baskets.load(dataset, period="mine")
    onehot = b.onehot()
    D = onehot.values
    cols = np.array(onehot.columns)
    print(f"\n{NAMES[dataset]}: {len(b):,} baskets in the mine period, {D.shape[1]} items",
          flush=True)

    ap, t_ap = timed(lambda: apriori(onehot, MIN_SUPPORT, use_colnames=True, max_len=MAX_LEN,
                                         low_memory=True))
    fp, t_fp = timed(lambda: fpgrowth(onehot, MIN_SUPPORT, use_colnames=True, max_len=MAX_LEN))
    ec, t_ec = timed(lambda: eclat(D, MIN_SUPPORT, MAX_LEN))
    ap_s, fp_s = as_sets(ap, cols), as_sets(fp, cols)
    ec_s = {frozenset(cols[list(s)]): v for s, v in ec.items()}
    same = (set(ap_s) == set(fp_s) == set(ec_s)
            and all(abs(ap_s[k] - fp_s[k]) < 1e-12 and abs(ap_s[k] - ec_s[k]) < 1e-12
                    for k in ap_s))
    sizes = pd.Series([len(s) for s in ap_s]).value_counts().sort_index()
    print(f"  item sets: {len(ap_s):,} ({', '.join(f'{v:,} of {k}' for k, v in sizes.items())}); "
          f"all three algorithms agree: {same}")
    print(f"  time: Apriori {t_ap:.2f} s, FP-Growth {t_fp:.2f} s, Eclat {t_ec:.2f} s")

    rules = association_rules(fp, num_itemsets=len(b), metric="lift", min_threshold=0.0)
    rules = rules[rules.consequents.map(len) == 1].copy()
    rules["antecedent"] = rules.antecedents.map(lambda s: " + ".join(sorted(s)))
    rules["consequent"] = rules.consequents.map(lambda s: next(iter(s)))
    rules["n_antecedent"] = rules.antecedents.map(len)
    rules["itemset"] = [" + ".join(sorted(a | c)) for a, c in
                        zip(rules.antecedents, rules.consequents)]

    P = b.presence_by_size()
    counts = b.rule_counts(rules, P)
    rules["observed"] = counts[:, 0].astype(int)
    rules["expected_same_size"] = counts[:, 1]
    rules["adjusted_lift"] = rules.observed / rules.expected_same_size
    rules["adjusted_lift_low"], _ = poisson_ratio_ci(rules.observed, rules.expected_same_size)
    keep = ["antecedent", "consequent", "n_antecedent", "itemset", "antecedent support",
            "consequent support", "support", "confidence", "lift", "leverage", "conviction",
            "zhangs_metric", "observed", "expected_same_size", "adjusted_lift",
            "adjusted_lift_low"]
    rules = rules[keep].rename(columns={"antecedent support": "antecedent_support",
                                        "consequent support": "consequent_support",
                                        "zhangs_metric": "zhang"})
    rules = rules.sort_values("lift", ascending=False).reset_index(drop=True)
    rules.to_parquet(OUT / f"rules_{dataset}.parquet", index=False)
    print(f"  rules: {len(rules):,}; plain lift > 1: {(rules.lift > 1).mean():.0%}; "
          f"size-adjusted lift > 1: {(rules.adjusted_lift > 1).mean():.0%}")
    return {"baskets": len(b), "items": int(D.shape[1]), "itemsets": len(ap_s),
            "itemsets_by_size": {int(k): int(v) for k, v in sizes.items()},
            "algorithms_agree": bool(same),
            "seconds": {"apriori": t_ap, "fpgrowth": t_fp, "eclat": t_ec},
            "rules": len(rules), "share_plain_lift_above_1": float((rules.lift > 1).mean()),
            "share_adjusted_lift_above_1": float((rules.adjusted_lift > 1).mean())}


if __name__ == "__main__":
    report = {"min_support": MIN_SUPPORT, "max_len": MAX_LEN}
    for dataset in ["cj", "ic"]:
        report[dataset] = mine(dataset)
    write_json(OUT / "mining.json", report)
