"""Mandi prices, read only from a file the owner supplies. The app never produces a price itself.

File: data/prices.csv with the header

    market,crop,date,price_rs_per_quintal

market  a district name the app knows (for example Kolar)
crop    a crop name the app knows (for example tomato)
date    YYYY-MM-DD, the day the price was reported
price   rupees per quintal, a number

A row that cannot be read is skipped and counted, never repaired.
"""
from __future__ import annotations

import csv
import datetime as dt
import os
from typing import Dict, List, Optional, Tuple

from . import catalogue as cat
from .router import find_crop, find_districts

HEADER = ["market", "crop", "date", "price_rs_per_quintal"]


def _crop_of(cell: str) -> Optional[str]:
    """The crop a cell of the file names: by the catalogue's own key or English name, else as in a sentence."""
    text = " ".join(cell.lower().split())
    for key, crop in cat.CROPS.items():
        if text in (key, crop["en"].lower()):
            return key
    return find_crop(cell)


class PriceBook:
    def __init__(self, path: str) -> None:
        self.path = path
        self.rows: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}   # (district, crop) -> [(date, price)]
        self.skipped = 0
        self._stamp: Optional[float] = None
        self.reload()

    def reload(self) -> None:
        """Read the file again if it changed. A missing file is the same as an empty one."""
        try:
            stamp = os.path.getmtime(self.path)
        except OSError:
            self.rows, self.skipped, self._stamp = {}, 0, None
            return
        if stamp == self._stamp:
            return
        rows: Dict[Tuple[str, str], List[Tuple[str, str]]] = {}
        skipped = 0
        with open(self.path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                district, _ = find_districts(row.get("market") or "")
                crop = _crop_of(row.get("crop") or "")
                date = (row.get("date") or "").strip()
                price = (row.get("price_rs_per_quintal") or "").strip()
                try:
                    dt.date.fromisoformat(date)
                    ok = float(price) > 0
                except ValueError:
                    ok = False
                if not (district and crop and ok):
                    skipped += 1
                    continue
                rows.setdefault((district, crop), []).append((date, price))
        self.rows, self.skipped, self._stamp = rows, skipped, stamp

    def has_rows(self) -> bool:
        self.reload()
        return bool(self.rows)

    def latest(self, district: str, crop: str) -> Optional[Tuple[str, str]]:
        """(date, price) of the newest row for this market and crop, or None."""
        self.reload()
        found = self.rows.get((district, crop))
        return max(found) if found else None
