"""Step 6: the images of the README and the material for the video.

  python scripts/06_figures.py

Reads legend.json, holdout.json and the checked rules; writes PNGs to docs/media/ and, for the
video, data/output/video/ (a larger product network with fixed positions, and every number
the video shows, in figures.json).
"""
import json

import matplotlib
import networkx as nx
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from common import BEER, DIAPERS, MEDIA, OUT, Baskets, read_json, write_json  # noqa: E402

# --- parameters -------------------------------------------------------------------------------
DPI = 200
BLUE, ORANGE, GRAY, RED = "#257de0", "#f47230", "#9a9a9a", "#ec4647"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
PARTNERS_SHOWN = 8
NETWORK_PAIRS = 120          # strongest pairs drawn in the video network
NETWORK_MIN_BASKETS = 50     # over the whole year
VIDEO = OUT / "video"
# Short names for the categories that appear in the images
PRETTY = {
    "DIAPERS & DISPOSABLES": "Diapers", "BEERS/ALES": "Beer", "BABY HBC": "Baby wipes & care",
    "INFANT CARE PRODUCTS": "Infant care", "INFANT FORMULA": "Infant formula",
    "BABY FOODS": "Baby food", "PREPAID WIRELESS&ACCESSORIES": "Prepaid phone cards",
    "NON-DAIRY BEVERAGES": "Non-dairy drinks", "CIGARS": "Cigars", "MISC WINE": "Other wine",
    "LIQUOR": "Liquor", "DOMESTIC WINE": "Domestic wine", "IMPORTED WINE": "Imported wine",
    "LAWN AND GARDEN SHOP": "Lawn & garden", "REFRIGERATED": "Natural foods, fridge",
    "FROZEN": "Natural foods, frozen", "CAT FOOD": "Cat food", "CAT LITTER": "Cat litter",
    "SEAFOOD-FRESH": "Fresh seafood", "SEAFOOD - MISC": "Seafood sauces",
    "LAUNDRY DETERGENTS": "Laundry detergent", "LAUNDRY ADDITIVES": "Fabric softener",
    "PASTA SAUCE": "Pasta sauce", "DRY NOODLES/PASTA": "Pasta", "HOT DOGS": "Hot dogs",
    "BAKED BREAD/BUNS/ROLLS": "Bread & buns", "FLUID MILK PRODUCTS": "Milk",
    "SOFT DRINKS": "Soft drinks", "BAG SNACKS": "Chips & snacks", "BABYFOOD": "Baby food (natural)",
    "NON EDIBLE PRODUCTS": "Natural non-food", "APPAREL": "Apparel",
    "FALL AND WINTER SEASONAL": "Fall & winter seasonal", "FLORAL BALLOONS": "Balloons",
    "GIFT & FRUIT BASKETS": "Gift baskets", "TOYS": "Toys", "TOYS AND GAMES": "Toys & games",
    "HALLOWEEN": "Halloween", "COSMETIC ACCESSORIES": "Cosmetic accessories",
    "PKG.SEAFOOD MISC": "Packaged seafood",
}
MEASURE_NAMES = {"lift": "lift", "adjusted_lift": "size-adjusted lift", "zhang": "Zhang",
                 "leverage": "leverage", "support": "support (most frequent)",
                 "conviction": "conviction", "confidence": "confidence",
                 "random": "random pick", "adjusted_lift_low": "size-adjusted lift, low end"}
# -----------------------------------------------------------------------------------------------


def pretty(name):
    return PRETTY.get(name, name.replace("&", " & ").replace("/", " / ").title()
                      .replace("  ", " ").replace("Frzn", "Frozen"))


def style(ax, grid_axis="x"):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRAY)
    ax.tick_params(colors=INK2, length=0)
    ax.grid(axis=grid_axis, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def save(fig, name):
    MEDIA.mkdir(parents=True, exist_ok=True)
    fig.savefig(MEDIA / name, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  wrote", MEDIA / name)


def hero(legend):
    """What really goes with diapers, and where beer lands."""
    pt = legend["cj"]["partners"][DIAPERS["cj"]]
    top = pt["top"][:PARTNERS_SHOWN]
    labels = [pretty(r["partner"]) for r in top] + ["", f"Beer (rank {pt['other_rank']} of "
                                                         f"{pt['ranked']})"]
    values = [r["adjusted_lift"] for r in top] + [np.nan, pt["other_adjusted_lift"]]
    colors = [BLUE] * len(top) + [GRAY, ORANGE]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.62)
    ax.axvline(1, color=INK, lw=1, ls=(0, (3, 3)))
    ax.text(1.08, y[0] + 0.45, "chance (1×)", color=INK, fontsize=8.5, va="bottom")
    for yi, v in zip(y, values):
        if not np.isnan(v):
            ax.text(max(v, 1) + 0.15, yi, f"{v:.1f}×", va="center", fontsize=9, color=INK)
    ax.text(0.15, y[len(top)], "...", va="center", fontsize=12, color=INK2)
    ax.set_yticks(y, labels, fontsize=9.5, color=INK)
    ax.set_xlabel("how much more often than chance, in baskets of the same size",
                  color=INK2, fontsize=9)
    style(ax)
    ax.set_title(f"What goes with diapers? {pt['baskets_with_item']:,} baskets, one year",
                 loc="left", fontsize=12, color=INK, pad=10)
    save(fig, "hero.png")


def legend_slices(legend):
    rows = [("cj", k) for k in ["all baskets", "5-7 pm", "households with kids",
                                "households with kids, 5-7 pm", "households without kids"]]
    rows += [("ic", "all baskets")]
    names = {"cj": "Complete Journey", "ic": "Instacart"}
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for i, (d, k) in enumerate(rows[::-1]):
        s = legend[d]["slices"][k]
        lo, hi = s["adjusted_lift_ci"]
        ax.plot([lo, hi], [i, i], color=BLUE if d == "cj" else ORANGE, lw=2,
                solid_capstyle="round")
        ax.plot(s["adjusted_lift"], i, "o", ms=8, color=BLUE if d == "cj" else ORANGE,
                mec="white", mew=1.5)
        ax.text(2.02, i, f"{s['with_both']} seen / {s['expected_same_size']:.0f} by chance",
                va="center", fontsize=8.5, color=INK2)
    ax.axvline(1, color=INK, lw=1, ls=(0, (3, 3)))
    ax.set_yticks(range(len(rows)), [f"{names[d]}: {k}" for d, k in rows[::-1]], fontsize=9,
                  color=INK)
    ax.set_xlim(0, 2)
    ax.set_xlabel("baskets with diapers and beer ÷ chance (size-adjusted), with 95% interval",
                  color=INK2, fontsize=9)
    style(ax)
    ax.set_title("Beer and diapers in the same basket", loc="left", fontsize=12, color=INK,
                 pad=10)
    save(fig, "legend.png")


def holdout_chart(hold):
    order = ["lift", "adjusted_lift", "zhang", "leverage", "support", "conviction",
             "confidence", "random"]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.8), sharey=True)
    for ax, d, title in zip(axes, ["cj", "ic"], ["The Complete Journey (Oct-Dec)",
                                                 "Instacart (each user's last order)"]):
        t = hold[d]["test"]
        v = [t[m]["top50"] * 100 for m in order]
        colors = [BLUE if m == hold[d]["chosen"]["measure"] else
                  (GRAY if m == "random" else "#9cc3ef") for m in order]
        y = np.arange(len(order))[::-1]
        ax.barh(y, v, color=colors, height=0.62)
        for yi, vi in zip(y, v):
            ax.text(vi + 1.5, yi, f"{vi:.0f}%", va="center", fontsize=8.5, color=INK)
        ax.set_xlim(0, 115)
        ax.set_yticks(y, [MEASURE_NAMES[m] for m in order], fontsize=9, color=INK)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        style(ax)
    fig.suptitle("Of the top 50 rules ranked by each measure, how many held later?",
                 x=0.02, ha="left", fontsize=12, color=INK)
    fig.text(0.02, -0.02, "Held: in the later period, still above chance with 95% confidence "
             "(size-adjusted). Rules found in Jan-Jun / past orders, min support 0.1%.",
             fontsize=8, color=INK2)
    save(fig, "holdout.png")


def illusion(rules):
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    bins = np.logspace(np.log10(0.2), np.log10(30), 70)
    ax.hist(rules.lift.clip(0.2, 30), bins=bins, color="#9cc3ef", label="plain lift")
    ax.hist(rules.adjusted_lift.clip(0.2, 30), bins=bins, color=BLUE, alpha=0.85,
            label="size-adjusted lift")
    ax.axvline(1, color=INK, lw=1, ls=(0, (3, 3)))
    ax.set_xscale("log")
    ax.set_xticks([0.25, 0.5, 1, 2, 4, 8, 16], ["0.25", "0.5", "1", "2", "4", "8", "16"])
    pl, ad = (rules.lift > 1).mean(), (rules.adjusted_lift > 1).mean()
    ax.legend(frameon=False, fontsize=9, labelcolor=INK,
              labels=[f"plain lift: {pl:.0%} above 1", f"size-adjusted: {ad:.0%} above 1"])
    ax.set_xlabel("lift of each rule (log scale); 1 = chance", color=INK2, fontsize=9)
    ax.set_ylabel("rules", color=INK2, fontsize=9)
    style(ax, "y")
    ax.set_title(f"{len(rules):,} rules, Jan-Jun: big baskets make everything look related",
                 loc="left", fontsize=11.5, color=INK, pad=10)
    save(fig, "illusion.png")


def rare(hold):
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for d, c, name in [("cj", BLUE, "Complete Journey"), ("ic", ORANGE, "Instacart")]:
        p = hold[d]["pairs_without_support"]
        x = [r["min_baskets"] for r in p]
        ax.plot(x, [r["held"] * 100 for r in p], "-o", color=c, lw=2, ms=7, mec="white",
                mew=1.5, label=name)
    ax.set_xscale("log")
    ax.set_xticks(x, [str(v) for v in x])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_ylim(0, 105)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter())
    ax.set_xlabel("minimum baskets with the pair in Jan-Jun / past orders", color=INK2,
                  fontsize=9)
    ax.set_ylabel("top 50 pairs by lift that held", color=INK2, fontsize=9)
    ax.legend(frameon=False, fontsize=9, labelcolor=INK)
    style(ax, "y")
    ax.set_title("Lift without a minimum count picks flukes", loc="left", fontsize=12,
                 color=INK, pad=10)
    save(fig, "rare_pairs.png")


def error_card(hold):
    """A rare pair with a huge lift that vanished: the error shown in the video."""
    f = hold["cj"]["pairs_without_support_failures"][:5]
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    ax.axis("off")
    ax.text(0, 1.0, "Top lift with no minimum count: flukes", fontsize=12, color=INK,
            va="top", transform=ax.transAxes)
    head = ["pair", "Jan-Jun baskets", "lift", "Oct-Dec baskets"]
    xs = [0, 0.58, 0.76, 0.86]
    for x, h in zip(xs, head):
        ax.text(x, 0.8, h, fontsize=8.5, color=INK2, transform=ax.transAxes, va="top")
    for i, r in enumerate(f):
        y = 0.66 - i * 0.14
        vals = [f"{pretty(r['a'])} + {pretty(r['b'])}", f"{r['mine_baskets']:.0f}",
                f"{r['lift']:.0f}×", f"{r['test_baskets']:.0f}"]
        for j, (x, v) in enumerate(zip(xs, vals)):
            ax.text(x, y, v, fontsize=9.5, color=RED if j == 3 else INK,
                    transform=ax.transAxes, va="top")
    save(fig, "error_rare.png")


def network(legend, hold):
    """Diapers and beer with their strongest partners: two worlds, no bridge."""
    g = nx.Graph()
    for d_item in [DIAPERS["cj"], BEER["cj"]]:
        pt = legend["cj"]["partners"][d_item]
        for r in pt["top"][:6]:
            g.add_edge(d_item, r["partner"], w=r["adjusted_lift"])
    # fixed layout: diapers on the left, beer on the right, partners on a fan around each
    pos = {DIAPERS["cj"]: (-1.0, 0.0), BEER["cj"]: (1.0, 0.0)}
    for center, side in [(DIAPERS["cj"], -1), (BEER["cj"], 1)]:
        partners = [r["partner"] for r in legend["cj"]["partners"][center]["top"][:6]]
        for k, n in enumerate(partners):
            ang = np.deg2rad(120 - k * 50) if side == 1 else np.deg2rad(60 + k * 50)
            pos[n] = (pos[center][0] + 0.85 * np.cos(ang), 0.85 * np.sin(ang))
    a, b = np.array(pos[DIAPERS["cj"]]), np.array(pos[BEER["cj"]])
    fig, ax = plt.subplots(figsize=(8, 5))
    for u, v, w in g.edges(data="w"):
        ax.plot(*zip(pos[u], pos[v]), color=BLUE, lw=0.6 + w * 0.35, alpha=0.55, zorder=1)
        mid = (np.array(pos[u]) + np.array(pos[v])) / 2
        ax.text(*mid, f"{w:.1f}×", fontsize=7.5, color=INK2, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.5), zorder=2)
    pt = legend["cj"]["partners"][DIAPERS["cj"]]
    ax.plot(*zip(a, b), color=ORANGE, lw=1.6, ls=(0, (4, 3)), zorder=1)
    mid = (a + b) / 2
    ax.text(*mid, f"{pt['other_adjusted_lift']:.2f}×\nless than chance", fontsize=8.5,
            color=ORANGE, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1),
            zorder=3)
    for n, (x, y) in pos.items():
        big = n in (DIAPERS["cj"], BEER["cj"])
        ax.scatter([x], [y], s=520 if big else 160, color=ORANGE if big else BLUE,
                   edgecolor="white", lw=2, zorder=4)
        ax.text(x, y - (0.11 if big else 0.08), pretty(n), fontsize=10 if big else 8.5,
                color=INK, ha="center", va="top", weight="bold" if big else "normal", zorder=5)
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-1.05, 1.0)
    ax.axis("off")
    ax.set_title("Each with its own crowd. Numbers: times more often than chance",
                 loc="left", fontsize=11.5, color=INK)
    save(fig, "network.png")


def video_network():
    """A larger network for the video: strongest pairs of the whole year, fixed positions."""
    b = Baskets.load("cj")
    o, e = b.pair_matrices()
    with np.errstate(divide="ignore", invalid="ignore"):
        al = o / e
    iu = np.triu_indices_from(o, 1)
    df = pd.DataFrame({"a": b.items[iu[0]], "b": b.items[iu[1]], "baskets": o[iu],
                       "adjusted_lift": np.sqrt(al[iu] * al.T[iu])})   # symmetric mean
    df = df[df.baskets >= NETWORK_MIN_BASKETS].sort_values("adjusted_lift", ascending=False)
    top = df.head(NETWORK_PAIRS)
    extra = df[(df.a.isin([BEER["cj"], DIAPERS["cj"]]) | df.b.isin([BEER["cj"], DIAPERS["cj"]]))]
    top = pd.concat([top, extra.head(12)]).drop_duplicates(["a", "b"])
    g = nx.Graph()
    for r in top.itertuples():
        g.add_edge(r.a, r.b, w=float(r.adjusted_lift))
    pos = nx.spring_layout(g, seed=1, k=0.35)
    beer_diap = df[((df.a == BEER["cj"]) & (df.b == DIAPERS["cj"]))
                   | ((df.b == BEER["cj"]) & (df.a == DIAPERS["cj"]))]
    VIDEO.mkdir(parents=True, exist_ok=True)
    write_json(VIDEO / "network.json", {
        "nodes": [{"id": n, "label": pretty(n), "x": float(x), "y": float(y),
                   "degree": g.degree(n)} for n, (x, y) in pos.items()],
        "edges": [{"a": u, "b": v, "adjusted_lift": w} for u, v, w in g.edges(data="w")],
        "beer": BEER["cj"], "diapers": DIAPERS["cj"],
        "beer_diapers_baskets": int(beer_diap.baskets.iloc[0]) if len(beer_diap) else 0,
    })
    print("  wrote", VIDEO / "network.json", f"({g.number_of_nodes()} nodes, "
          f"{g.number_of_edges()} edges)")


def numbers(legend, hold, mining):
    cj, ic = legend["cj"], legend["ic"]
    out = {
        "cj_all": cj["slices"]["all baskets"], "cj_evening": cj["slices"]["5-7 pm"],
        "cj_kids": cj["slices"]["households with kids"],
        "cj_kids_evening": cj["slices"]["households with kids, 5-7 pm"],
        "cj_households": cj["households"], "ic_all": ic["slices"]["all baskets"],
        "ic_evening": ic["slices"]["5-7 pm"],
        "diaper_partners": cj["partners"][DIAPERS["cj"]],
        "beer_partners": cj["partners"][BEER["cj"]],
        "holdout_cj": hold["cj"]["test"], "holdout_ic": hold["ic"]["test"],
        "rules_cj": hold["cj"]["rules"], "rules_ic": hold["ic"]["rules"],
        "plain_above_1_cj": hold["cj"]["share_mine_plain_lift_above_1"],
        "adjusted_above_1_cj": hold["cj"]["share_mine_adjusted_lift_above_1"],
        "mining": mining,
    }
    VIDEO.mkdir(parents=True, exist_ok=True)
    write_json(VIDEO / "figures.json", out)
    print("  wrote", VIDEO / "figures.json")


def main():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    legend, hold = read_json(OUT / "legend.json"), read_json(OUT / "holdout.json")
    mining = read_json(OUT / "mining.json")
    rules = pd.read_parquet(OUT / "rules_cj.parquet")
    hero(legend)
    legend_slices(legend)
    network(legend, hold)
    holdout_chart(hold)
    illusion(rules)
    rare(hold)
    error_card(hold)
    video_network()
    numbers(legend, hold, mining)


if __name__ == "__main__":
    main()
