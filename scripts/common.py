"""Shared paths and helpers for the basketlore scripts.

The one idea here that is not textbook is the **size-adjusted lift**. Plain lift compares how
often A and B come together with how often they would if they were independent:

    lift(A -> B) = P(A and B) / (P(A) P(B))

But a big weekly shop holds a bit of everything, so almost any two products come together more
than "independent" predicts, just because both like big baskets. The size-adjusted lift asks
instead: in the baskets that hold A, is B there more often than in other baskets with the same
number of other items?

    expected(A -> B) = sum over baskets with A of  P(B | a basket with that many other items)
    adjusted lift    = baskets with A and B / expected(A -> B)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "output"
MEDIA = ROOT / "docs" / "media"

CJ_RAW = RAW / "completejourney"
IC_RAW = RAW / "instacart"

# Tidy tables written by 02_prepare.py: one row per (basket, item), plus basket metadata.
CJ_ITEMS = OUT / "cj_items.parquet"
CJ_BASKETS = OUT / "cj_baskets.parquet"
IC_ITEMS = OUT / "ic_items.parquet"
IC_BASKETS = OUT / "ic_baskets.parquet"

DATASETS = {"cj": (CJ_ITEMS, CJ_BASKETS), "ic": (IC_ITEMS, IC_BASKETS)}
NAMES = {"cj": "The Complete Journey", "ic": "Instacart"}

# The legend's two items in each dataset (category or aisle names)
BEER = {"cj": "BEERS/ALES", "ic": "beers coolers"}
DIAPERS = {"cj": "DIAPERS & DISPOSABLES", "ic": "diapers wipes"}

# Basket-size bins for the size-adjusted lift: exact sizes up to 30, then wider bins.
SIZE_EDGES = list(range(0, 31)) + [35, 40, 50, 70, 10_000]


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=_plain))


def _plain(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    raise TypeError(type(x))


def read_json(path):
    return json.loads(Path(path).read_text())


class Baskets:
    """A set of baskets as a sparse 0/1 matrix (baskets x items) plus per-basket metadata."""

    def __init__(self, items, meta):
        self.meta = meta.reset_index(drop=True)
        row = pd.Index(self.meta.basket_id)
        self.items = np.array(sorted(items.item.unique()))
        col = pd.Index(self.items)
        items = items[items.basket_id.isin(row)]
        r, c = row.get_indexer(items.basket_id), col.get_indexer(items.item)
        self.X = sparse.csr_matrix((np.ones(len(r), dtype=np.float32), (r, c)),
                                   shape=(len(row), len(col)))
        self.size = np.asarray(self.X.sum(1)).ravel().astype(int)
        self.index = {name: k for k, name in enumerate(self.items)}

    @classmethod
    def load(cls, dataset, period=None, query=None):
        items_path, meta_path = DATASETS[dataset]
        items, meta = pd.read_parquet(items_path), pd.read_parquet(meta_path)
        if period is not None:
            periods = [period] if isinstance(period, str) else list(period)
            meta = meta[meta.period.isin(periods)]
        if query is not None:
            meta = meta.query(query)
        return cls(items, meta)

    def subset(self, mask):
        """The same item columns, only the baskets where mask is True."""
        out = object.__new__(Baskets)
        out.meta = self.meta[mask].reset_index(drop=True)
        out.items, out.index = self.items, self.index
        out.X = self.X[np.flatnonzero(mask)]
        out.size = self.size[mask]
        return out

    def __len__(self):
        return self.X.shape[0]

    def column(self, name):
        if not hasattr(self, "_dense"):
            self._dense = self.X.toarray().astype(bool)
        return self._dense[:, self.index[name]]

    def onehot(self):
        """Dense boolean DataFrame, as mlxtend wants it."""
        return pd.DataFrame(self.X.toarray().astype(bool), columns=self.items)

    # --- size-adjusted chance ------------------------------------------------------------------
    def size_bins(self, k=1):
        """Bin of 'size - k' for every basket: the number of other items besides a k-item set."""
        cache = self.__dict__.setdefault("_bins", {})
        if k not in cache:
            cache[k] = np.clip(np.digitize(self.size - k, SIZE_EDGES[1:], right=True), 0,
                               len(SIZE_EDGES) - 2)
        return cache[k]

    def presence_by_size(self):
        """P(item in basket | basket size bin): a (bins x items) matrix."""
        bins = self.size_bins(0)
        B = sparse.csr_matrix((np.ones(len(bins)), (bins, np.arange(len(bins)))),
                              shape=(len(SIZE_EDGES) - 1, len(bins)))
        counts = np.asarray((B @ self.X).todense())
        n = np.asarray(B.sum(1)).ravel()[:, None]
        return np.divide(counts, n, out=np.zeros_like(counts), where=n > 0)

    def antecedent_counts(self, antecedent, P):
        """For one antecedent (list of item names), against every possible consequent:
        observed baskets with both, size-adjusted expected count, and baskets with the
        antecedent. P is presence_by_size() of the baskets that set the chance level."""
        has_a = np.ones(len(self), bool)
        for name in antecedent:
            has_a &= self.column(name)
        rows = np.flatnonzero(has_a)
        observed = np.asarray(self.X[rows].sum(0)).ravel()
        expected = P[self.size_bins(len(antecedent))[rows]].sum(0)
        return observed, expected, len(rows)

    def rule_counts(self, rules, P=None):
        """Observed, size-adjusted expected, antecedent and consequent counts for every rule.

        rules: DataFrame with 'antecedent' (names joined by ' + ') and 'consequent'.
        """
        P = self.presence_by_size() if P is None else P
        col_count = np.asarray(self.X.sum(0)).ravel()
        out = np.zeros((len(rules), 4))
        cons = rules.consequent.map(self.index).values
        for ante, pos in rules.groupby("antecedent").indices.items():
            obs, exp, n_a = self.antecedent_counts(ante.split(" + "), P)
            c = cons[pos]
            out[pos] = np.c_[obs[c], exp[c], np.full(len(c), n_a), col_count[c]]
        return out

    def pair_matrices(self, P=None):
        """For every pair (a -> b): observed co-occurrence and size-adjusted expected count."""
        P = self.presence_by_size() if P is None else P
        observed = np.asarray((self.X.T @ self.X).todense())
        bins = self.size_bins(1)
        B = sparse.csr_matrix((np.ones(len(bins)), (np.arange(len(bins)), bins)),
                              shape=(len(bins), len(SIZE_EDGES) - 1))
        expected = np.asarray((self.X.T @ B).todense()) @ P   # (items x bins) @ (bins x items)
        return observed, expected


def poisson_ratio_ci(observed, expected, level=0.95):
    """Exact Poisson interval for observed / expected (expected treated as known)."""
    observed = np.asarray(observed, float)
    a = (1 - level) / 2
    lo = np.where(observed > 0, chi2.ppf(a, 2 * observed) / 2, 0.0)
    hi = chi2.ppf(1 - a, 2 * observed + 2) / 2
    return lo / expected, hi / expected
