"""Step 3: the legend itself. Do baskets with diapers hold beer more often than chance?

  python scripts/03_legend.py

For each dataset and slice (all baskets, 5-7 pm, households with kids...) it counts the baskets
with diapers, with beer and with both, and compares "both" with two chance levels:

  plain       P(diapers) x P(beer) x baskets            -> plain lift
  same size   each diaper basket gets the beer rate of   -> size-adjusted lift
              baskets with as many other items

Confidence intervals come from a cluster bootstrap over households: a household's baskets are
resampled together, since the same family buys the same things week after week.
The legend uses the whole year (no rules are chosen here, so there is nothing to tune).
It also ranks the real partners of diapers and of beer: every other item, by size-adjusted lift
over the whole year, and says where the other half of the legend lands.
Writes data/output/legend.json.
"""
import numpy as np
import pandas as pd

from common import BEER, DIAPERS, NAMES, OUT, Baskets, write_json

# --- parameters -------------------------------------------------------------------------------
BOOTSTRAP = 2000             # resamples of households
SEED = 0
EVENING = (17, 18)          # 5 pm to 6:59 pm, the hours of the legend
SLICES = {
    "cj": {
        "all baskets": None,
        "5-7 pm": f"hour >= {EVENING[0]} and hour <= {EVENING[1]}",
        "households with kids": "kids_count in ['1', '2', '3+']",
        "households with 1 kid": "kids_count == '1'",
        "households with 2 kids": "kids_count == '2'",
        "households with 3+ kids": "kids_count == '3+'",
        "households without kids": "kids_count == '0'",
        "households with kids, 5-7 pm":
            f"kids_count in ['1', '2', '3+'] and hour >= {EVENING[0]} and hour <= {EVENING[1]}",
    },
    "ic": {
        "all baskets": None,
        "5-7 pm": f"hour >= {EVENING[0]} and hour <= {EVENING[1]}",
    },
}
PARTNER_MIN_BASKETS = 20     # a partner must share at least this many baskets to be ranked
# -----------------------------------------------------------------------------------------------


def legend_stats(b, dataset, rng):
    beer, diap = b.column(BEER[dataset]), b.column(DIAPERS[dataset])
    P = b.presence_by_size()
    # each diaper basket's chance of also holding beer, given its number of other items
    chance = np.where(diap, P[b.size_bins(1), b.index[BEER[dataset]]], 0.0)
    both = beer & diap

    hh = pd.Index(b.meta.household)
    codes, uniq = pd.factorize(hh)
    per_hh = lambda v: np.bincount(codes, weights=v.astype(float), minlength=len(uniq))
    H = np.stack([per_hh(np.ones(len(b))), per_hh(beer), per_hh(diap), per_hh(both),
                  per_hh(chance)])

    def ratios(S):
        n, nb, nd, nboth, ch = S
        with np.errstate(divide="ignore", invalid="ignore"):
            return nboth * n / (nb * nd), nboth / ch, nboth / nd, ch / nd

    n, nb, nd, nboth, ch = H.sum(1)
    plain, adjusted, beer_rate_diap, beer_rate_same_size = ratios(H.sum(1))
    W = rng.multinomial(len(uniq), np.full(len(uniq), 1 / len(uniq)), size=BOOTSTRAP)
    boot = np.array(ratios((W @ H.T).T))   # (4 x BOOTSTRAP)
    lo, hi = np.nanpercentile(boot, [2.5, 97.5], axis=1)
    return {
        "baskets": int(n), "households": int(len(uniq)),
        "with_beer": int(nb), "with_diapers": int(nd), "with_both": int(nboth),
        "expected_plain": float(nb * nd / n), "expected_same_size": float(ch),
        "lift": float(plain), "lift_ci": [float(lo[0]), float(hi[0])],
        "adjusted_lift": float(adjusted), "adjusted_lift_ci": [float(lo[1]), float(hi[1])],
        "beer_rate_in_diaper_baskets": float(beer_rate_diap),
        "beer_rate_in_diaper_baskets_ci": [float(lo[2]), float(hi[2])],
        "beer_rate_same_size_baskets": float(beer_rate_same_size),
        "beer_rate_all_baskets": float(nb / n),
    }


def household_level(b, dataset, rng):
    """Not the same basket, the same home: do households that buy beer also buy diapers?"""
    df = pd.DataFrame({"hh": b.meta.household.values,
                       "beer": b.column(BEER[dataset]), "diap": b.column(DIAPERS[dataset])})
    h = df.groupby("hh")[["beer", "diap"]].any()
    beer, diap = h.beer.values, h.diap.values

    def lift(w):
        n, nb, nd, nboth = w.sum(), w @ beer, w @ diap, w @ (beer & diap)
        return nboth * n / (nb * nd)

    W = rng.multinomial(len(h), np.full(len(h), 1 / len(h)), size=BOOTSTRAP)
    boot = np.array([lift(w) for w in W])
    return {"households": int(len(h)), "buy_beer": int(beer.sum()), "buy_diapers": int(diap.sum()),
            "buy_both": int((beer & diap).sum()),
            "expected": float(beer.sum() * diap.sum() / len(h)),
            "lift": float(lift(np.ones(len(h)))),
            "lift_ci": [float(x) for x in np.percentile(boot, [2.5, 97.5])],
            "share_of_diaper_homes_that_buy_beer": float((beer & diap).sum() / diap.sum()),
            "share_of_other_homes_that_buy_beer": float((beer & ~diap).sum() / (~diap).sum())}


def partners(b, item, other):
    """Every item ranked by size-adjusted lift as a partner of `item`; where `other` lands."""
    obs, exp, n_a = b.antecedent_counts([item], b.presence_by_size())
    with np.errstate(divide="ignore", invalid="ignore"):
        df = pd.DataFrame({"partner": b.items, "baskets": obs, "expected": exp,
                           "adjusted_lift": obs / exp})
    df = df[(df.partner != item)].sort_values("adjusted_lift", ascending=False)
    ranked = df[df.baskets >= PARTNER_MIN_BASKETS].reset_index(drop=True)
    pos = ranked.index[ranked.partner == other]
    row = df[df.partner == other].iloc[0]
    return {"item": item, "baskets_with_item": int(n_a), "ranked": len(ranked),
            "top": ranked.head(10).to_dict("records"),
            "other": other, "other_rank": int(pos[0]) + 1 if len(pos) else None,
            "other_baskets": int(row.baskets), "other_expected": float(row.expected),
            "other_adjusted_lift": float(row.adjusted_lift)}


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    for dataset, slices in SLICES.items():
        full = Baskets.load(dataset)
        out[dataset] = {"name": NAMES[dataset], "beer": BEER[dataset],
                        "diapers": DIAPERS[dataset], "slices": {}}
        print(f"\n{NAMES[dataset]}: {len(full):,} baskets")
        print(f"  {'slice':32s} {'baskets':>8s} {'diap':>6s} {'beer':>6s} {'both':>5s} "
              f"{'plain':>6s} {'size':>6s}  lift [95% CI]        size-adj. lift [95% CI]")
        for name, query in slices.items():
            b = full if query is None else full.subset(full.meta.eval(query).values)
            s = legend_stats(b, dataset, rng)
            out[dataset]["slices"][name] = s
            print(f"  {name:32s} {s['baskets']:8,d} {s['with_diapers']:6,d} {s['with_beer']:6,d} "
                  f"{s['with_both']:5d} {s['expected_plain']:6.1f} {s['expected_same_size']:6.1f}"
                  f"  {s['lift']:.2f} [{s['lift_ci'][0]:.2f}-{s['lift_ci'][1]:.2f}]"
                  f"     {s['adjusted_lift']:.2f} [{s['adjusted_lift_ci'][0]:.2f}-"
                  f"{s['adjusted_lift_ci'][1]:.2f}]")
        out[dataset]["partners"] = {}
        for item, other in [(DIAPERS[dataset], BEER[dataset]), (BEER[dataset], DIAPERS[dataset])]:
            pt = partners(full, item, other)
            out[dataset]["partners"][item] = pt
            print(f"  partners of {item}: " + ", ".join(
                f"{r['partner']} {r['adjusted_lift']:.1f}x" for r in pt["top"][:6]))
            print(f"    {other}: rank {pt['other_rank']} of {pt['ranked']}, "
                  f"{pt['other_adjusted_lift']:.2f}x")
        if dataset != "cj":   # Instacart's sample has one or two orders per user
            continue
        h = household_level(full, dataset, rng)
        out[dataset]["households"] = h
        print(f"  same household, any basket: {h['buy_both']} of {h['households']} homes buy both "
              f"(chance {h['expected']:.0f}), lift {h['lift']:.2f} "
              f"[{h['lift_ci'][0]:.2f}-{h['lift_ci'][1]:.2f}]")
    write_json(OUT / "legend.json", out)


if __name__ == "__main__":
    main()
