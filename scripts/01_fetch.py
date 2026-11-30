"""Step 1: download the two public basket datasets, pinned to fixed revisions.

  python scripts/01_fetch.py            # both datasets (~170 MB)
  python scripts/01_fetch.py cj         # only The Complete Journey (~14 MB)
  python scripts/01_fetch.py instacart  # only the Instacart sample (~160 MB)

The Complete Journey (84.51 / dunnhumby) comes from the files of the R package `completejourney`
on GitHub. Instacart comes from a free copy on Hugging Face; the 578 MB file of past orders is
read only up to PRIOR_BYTES (an HTTP range request), which is a random sample of orders because
the file is sorted by order id, and order ids are not in time order.
"""
import sys

import requests

from common import CJ_RAW, IC_RAW

# --- parameters -------------------------------------------------------------------------------
CJ_URL = ("https://raw.githubusercontent.com/bradleyboehmke/completejourney/"
          "5b5d06192b9856edd04e4d405787af2f2e4a1fef/data/")
CJ_FILES = ["transactions.rds", "products.rda", "demographics.rda"]

IC_URL = ("https://huggingface.co/datasets/attik/Instacart-Market-Basket-Analysis/resolve/"
          "ff7fd3515d570a606635dfc263cf65216af57713/")
IC_FILES = ["order_products__train.csv", "orders.csv", "products.csv", "aisles.csv",
            "departments.csv"]
PRIOR_FILE = "order_products__prior.csv"
PRIOR_BYTES = 25_000_000   # first ~25 MB of 578 MB: ~1.4 M rows, ~140 k past orders
# -----------------------------------------------------------------------------------------------


def download(url, dest, max_bytes=None):
    if dest.exists():
        print(f"  have {dest.name}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers = {"Range": f"bytes=0-{max_bytes - 1}"} if max_bytes else {}
    with requests.get(url, headers=headers, stream=True, timeout=60) as r:
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    if max_bytes:   # a range cuts the last line in half: drop it
        data = tmp.read_bytes()
        tmp.write_bytes(data[: data.rfind(b"\n") + 1])
    tmp.rename(dest)
    print(f"  got  {dest.name}  {dest.stat().st_size / 1e6:.1f} MB")


def fetch_cj():
    print("The Complete Journey")
    for name in CJ_FILES:
        download(CJ_URL + name, CJ_RAW / name)


def fetch_instacart():
    print("Instacart")
    for name in IC_FILES:
        download(IC_URL + name, IC_RAW / name)
    download(IC_URL + PRIOR_FILE, IC_RAW / "order_products__prior_head.csv", PRIOR_BYTES)


if __name__ == "__main__":
    which = sys.argv[1:] or ["cj", "instacart"]
    if "cj" in which:
        fetch_cj()
    if "instacart" in which:
        fetch_instacart()
