"""Check your own legend: what goes with an item, and is a pair more than chance?

  python scripts/basketlore.py partners my_baskets.csv "diapers"
  python scripts/basketlore.py pair my_baskets.csv "beer" "diapers"
  python scripts/basketlore.py top my_baskets.csv --min-baskets 20

my_baskets.csv has one line per item in a basket, with the columns `basket` and `item`
(any other column is ignored). Item names are matched exactly. All numbers use the size-adjusted
lift: the item's rate in baskets with the other item, against its rate in baskets with the same
number of other items. 1 means chance. The 95% interval treats baskets as independent; when the
same customers shop again and again it is too narrow (scripts/03_legend.py resamples whole
households instead, which is what the README reports).
"""
import argparse

import numpy as np
import pandas as pd

from common import Baskets, poisson_ratio_ci


def load(path):
    df = pd.read_csv(path, usecols=["basket", "item"], dtype=str).dropna()
    items = df.rename(columns={"basket": "basket_id"}).drop_duplicates()
    meta = pd.DataFrame({"basket_id": items.basket_id.unique()})
    return Baskets(items, meta)


def partners(b, item, min_baskets, n):
    obs, exp, n_a = b.antecedent_counts([item], b.presence_by_size())
    with np.errstate(divide="ignore", invalid="ignore"):
        lo, hi = poisson_ratio_ci(obs, exp)
        df = pd.DataFrame({"partner": b.items, "baskets": obs.astype(int),
                           "by_chance": exp.round(1), "lift": (obs / exp).round(2),
                           "low": lo.round(2), "high": hi.round(2)})
    df = df[(df.partner != item) & (df.baskets >= min_baskets)]
    print(f"{n_a:,} of {len(b):,} baskets have {item!r}. What else is in them, against chance:")
    print(df.sort_values("lift", ascending=False).head(n).to_string(index=False))


def pair(b, a, c):
    obs, exp, n_a = b.antecedent_counts([a], b.presence_by_size())
    k = b.index[c]
    lo, hi = poisson_ratio_ci(obs[k], exp[k])
    print(f"baskets with {a!r}: {n_a:,}; with both: {int(obs[k]):,}; by chance: {exp[k]:.1f}")
    print(f"size-adjusted lift {obs[k] / exp[k]:.2f} (95%: {float(lo):.2f} to {float(hi):.2f})"
          + ("  -> more than chance" if lo > 1 else "  -> not more than chance" if hi >= 1
             else "  -> less than chance"))


def top(b, min_baskets, n):
    o, e = b.pair_matrices()
    with np.errstate(divide="ignore", invalid="ignore"):
        al = o / e
    iu = np.triu_indices_from(o, 1)
    df = pd.DataFrame({"a": b.items[iu[0]], "b": b.items[iu[1]], "baskets": o[iu].astype(int),
                       "lift": np.sqrt(al[iu] * al.T[iu]).round(2)})
    print(df[df.baskets >= min_baskets].sort_values("lift", ascending=False).head(n)
          .to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("command", choices=["partners", "pair", "top"])
    ap.add_argument("csv")
    ap.add_argument("items", nargs="*")
    ap.add_argument("--min-baskets", type=int, default=20,
                    help="ignore partners seen together in fewer baskets (default 20)")
    ap.add_argument("-n", type=int, default=15, help="rows to show")
    args = ap.parse_args()
    baskets = load(args.csv)
    if args.command == "partners":
        partners(baskets, args.items[0], args.min_baskets, args.n)
    elif args.command == "pair":
        pair(baskets, args.items[0], args.items[1])
    else:
        top(baskets, args.min_baskets, args.n)
