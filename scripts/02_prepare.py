"""Step 2: turn both datasets into tidy baskets: one row per (basket, item) and one per basket.

  python scripts/02_prepare.py

An "item" is a product category (The Complete Journey, ~300) or an aisle (Instacart, 134):
"beer" and "diapers" are categories, not single products, and rules between 90,000 products
would be too sparse to say anything. Each basket gets a period:

  mine        the rules are found here         CJ: weeks 1-26 (Jan-Jun 2017)  IC: past orders
  validation  choices are made here            CJ: weeks 27-39 (Jul-Sep)      IC: last order, half the users
  test        the reported numbers             CJ: weeks 40-53 (Oct-Dec)      IC: last order, other half
"""
import numpy as np
import pandas as pd
import pyreadr

from common import CJ_BASKETS, CJ_ITEMS, CJ_RAW, IC_BASKETS, IC_ITEMS, IC_RAW, OUT

# --- parameters -------------------------------------------------------------------------------
CJ_PERIODS = {"mine": (1, 26), "validation": (27, 39), "test": (40, 53)}   # weeks, inclusive
CJ_DROP_DEPARTMENTS = {"FUEL", "COUPON", "MISCELLANEOUS"}
CJ_DROP_CATEGORIES = {"COUPON/MISC ITEMS", "COUPONS/STORE & MFG", "COUPON", "BOTTLE DEPOSITS"}
IC_SPLIT_SEED = 0          # which users' last orders go to validation and which to test
IC_DROP_AISLES = {"missing", "other"}
# -----------------------------------------------------------------------------------------------


def read_r(path):
    return next(iter(pyreadr.read_r(str(path)).values()))


def prepare_cj():
    t = read_r(CJ_RAW / "transactions.rds")
    p = read_r(CJ_RAW / "products.rda")
    d = read_r(CJ_RAW / "demographics.rda")
    t = t.merge(p[["product_id", "department", "product_category"]], on="product_id", how="left")
    n0 = len(t)
    t = t[t.product_category.notna()
          & ~t.department.isin(CJ_DROP_DEPARTMENTS)
          & ~t.product_category.isin(CJ_DROP_CATEGORIES)]
    print(f"CJ: kept {len(t):,} of {n0:,} transaction lines")

    items = (t[["basket_id", "product_category"]].drop_duplicates()
             .rename(columns={"product_category": "item"}))
    ts = pd.to_datetime(t.transaction_timestamp)
    b = (t.assign(hour=ts.dt.hour, dow=ts.dt.day_of_week)
         .groupby("basket_id")
         .agg(household=("household_id", "first"), week=("week", "first"),
              hour=("hour", "first"), dow=("dow", "first"), spend=("sales_value", "sum"))
         .reset_index())
    b["size"] = b.basket_id.map(items.groupby("basket_id").size())
    b["period"] = None
    for name, (lo, hi) in CJ_PERIODS.items():
        b.loc[b.week.between(lo, hi), "period"] = name
    demo = d[["household_id", "kids_count", "household_comp", "age"]].rename(
        columns={"household_id": "household"})
    b = b.merge(demo.astype(str), on="household", how="left")
    b["household"] = b.household.astype(str)
    items["basket_id"] = items.basket_id.astype(str)
    b["basket_id"] = b.basket_id.astype(str)
    items.to_parquet(CJ_ITEMS, index=False)
    b.to_parquet(CJ_BASKETS, index=False)
    print(f"CJ: {len(b):,} baskets, {b.household.nunique():,} households, "
          f"{items.item.nunique()} categories; " + ", ".join(
              f"{k} {v:,}" for k, v in b.period.value_counts().items()))


def prepare_instacart():
    pr = (pd.read_csv(IC_RAW / "products.csv")
          .merge(pd.read_csv(IC_RAW / "aisles.csv"))
          .merge(pd.read_csv(IC_RAW / "departments.csv")))
    orders = pd.read_csv(IC_RAW / "orders.csv")
    parts = []
    for name, period in [("order_products__prior_head.csv", "mine"),
                         ("order_products__train.csv", None)]:
        op = pd.read_csv(IC_RAW / name, usecols=["order_id", "product_id"])
        op = op.merge(pr[["product_id", "aisle"]], on="product_id")
        op = op[~op.aisle.isin(IC_DROP_AISLES)]
        parts.append(op.assign(src=period))
    op = pd.concat(parts)
    items = op[["order_id", "aisle"]].drop_duplicates().rename(
        columns={"order_id": "basket_id", "aisle": "item"})
    b = orders[orders.order_id.isin(items.basket_id.unique())].rename(
        columns={"order_id": "basket_id", "user_id": "household",
                 "order_hour_of_day": "hour", "order_dow": "dow"})
    b = b[["basket_id", "household", "eval_set", "order_number", "hour", "dow"]].copy()
    b["size"] = b.basket_id.map(items.groupby("basket_id").size())
    rng = np.random.default_rng(IC_SPLIT_SEED)
    users = b.loc[b.eval_set == "train", "household"].unique()
    val_users = set(rng.choice(users, len(users) // 2, replace=False))
    b["period"] = np.where(b.eval_set == "prior", "mine",
                           np.where(b.household.isin(val_users), "validation", "test"))
    # Rules are mined on past orders and checked on each user's last order: the same "before and
    # after" as the weeks of The Complete Journey (Instacart has no dates, only the order number).
    b["household"] = b.household.astype(str)
    b["basket_id"] = b.basket_id.astype(str)
    items["basket_id"] = items.basket_id.astype(str)
    items.to_parquet(IC_ITEMS, index=False)
    b.to_parquet(IC_BASKETS, index=False)
    print(f"IC: {len(b):,} orders, {b.household.nunique():,} users, "
          f"{items.item.nunique()} aisles; " + ", ".join(
              f"{k} {v:,}" for k, v in b.period.value_counts().items()))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    prepare_cj()
    prepare_instacart()
