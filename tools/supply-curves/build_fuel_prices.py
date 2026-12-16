"""Build data/supply-curves/inputs/fuel_prices_daily.csv from cached raw downloads.

Run (from repo root):
  UV_CACHE_DIR=$TMPDIR/uv-cache uv run --no-project --with openpyxl --with xlrd \
      python -I tools/supply-curves/build_fuel_prices.py

Raw inputs (all under data/raw/, gitignored; see costs.csv for URLs):
  eex/emission-spot-primary-market-auction-report-2026-data.xlsx  EUA primary auction clearing prices
  eex/ngp/TTF_NGP_60_Days_2026-12-16.csv                          EEX TTF Neutral Gas Price (last 60 days only)
  eex/ngp/ETF_NGP_45_Days_2026-12-16.csv                          EEX ETF (DK/SE joint zone) Neutral Gas Price
  tradinghub/the_imbalance_final_2026-09-01_2026-12-16.json       THE Gastagesindex (German hub daily index)
  eia/RBRTEd.xls                                                  Brent spot, USD/bbl
  riksbank/SEK{EUR,USD}PMI_D_2026-10-01_2026-12-16.json           FX
"""

import csv
import datetime as dt
import json
import sys
from pathlib import Path

import openpyxl
import xlrd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "supply-curves" / "inputs" / "fuel_prices_daily.csv"
START, END = dt.date(2026, 10, 1), dt.date(2026, 12, 16)
MWH_PER_BBL = 1.70  # ~5.8 MMBtu/bbl crude x 0.29307 MWh/MMBtu (EIA conversion convention)


def eua():
    wb = openpyxl.load_workbook(
        RAW / "eex/emission-spot-primary-market-auction-report-2026-data.xlsx",
        read_only=True, data_only=True)
    out = {}
    for r in wb["EU ETS1"].iter_rows(values_only=True):
        if isinstance(r[1], dt.datetime) and r[5] == "successful":
            out.setdefault(r[1].date(), []).append(float(r[6]))
    return {d: sum(v) / len(v) for d, v in out.items()}


def ngp(path, date_col, val_col):
    out = {}
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))
    for r in rows[1:]:
        if len(r) <= val_col or not r[val_col].strip():
            continue
        s = r[date_col].strip()
        d = dt.date.fromisoformat(s) if "-" in s else dt.datetime.strptime(s, "%d/%m/%Y").date()
        out[d] = float(r[val_col])
    return out


def the_index():
    d = json.load(open(RAW / "tradinghub/the_imbalance_final_2026-09-01_2026-12-16.json"))
    return {dt.date.fromisoformat(r["gastag"][:10]): r["gastagesindex"] for r in d}


def brent():
    s = xlrd.open_workbook(RAW / "eia/RBRTEd.xls").sheet_by_name("Data 1")
    out = {}
    for i in range(3, s.nrows):
        try:
            out[xlrd.xldate_as_datetime(s.cell_value(i, 0), 0).date()] = float(s.cell_value(i, 1))
        except (TypeError, ValueError):
            pass
    return out


def fx(series):
    p = RAW / f"riksbank/{series}_D_2026-10-01_2026-12-16.json"
    return {dt.date.fromisoformat(r["date"]): r["value"] for r in json.load(open(p))}


def main():
    e, ttf = eua(), ngp(RAW / "eex/ngp/TTF_NGP_60_Days_2026-12-16.csv", 1, 2)
    etf, the = ngp(RAW / "eex/ngp/ETF_NGP_45_Days_2026-12-16.csv", 0, 1), the_index()
    br, eur, usd = brent(), fx("SEKEURPMI"), fx("SEKUSDPMI")
    both = [k for k in ttf if k in the]
    spread = sum(the[k] - ttf[k] for k in both) / len(both)  # THE minus TTF, mean over overlap
    last = {}
    rows = []
    d = START
    while d <= END:
        def ff(name, src):
            if d in src:
                last[name] = src[d]
            return last.get(name)
        # seed forward-fill values from before START
        for name, src in (("eua", e), ("brent", br), ("eur", eur), ("usd", usd)):
            if name not in last:
                prev = [k for k in src if k < START]
                if prev:
                    last[name] = src[max(prev)]
        eua_ff, br_ff, eur_ff, usd_ff = ff("eua", e), ff("brent", br), ff("eur", eur), ff("usd", usd)
        brent_eur_mwh = br_ff * usd_ff / eur_ff / MWH_PER_BBL if br_ff and usd_ff and eur_ff else None
        rows.append({
            "date": d.isoformat(),
            "eua_auction_eur_t": e.get(d, ""),
            "eua_eur_t_ffill": eua_ff,
            "ttf_ngp_eur_mwh": ttf.get(d, ""),
            "ttf_est_eur_mwh": round(ttf[d] if d in ttf else the[d] - spread, 3) if (d in ttf or d in the) else "",
            "ttf_est_source": "EEX TTF NGP" if d in ttf else ("THE index minus mean THE-TTF spread" if d in the else ""),
            "the_index_eur_mwh": the.get(d, ""),
            "etf_dk_se_ngp_eur_mwh": etf.get(d, ""),
            "brent_usd_bbl": br.get(d, ""),
            "brent_eur_mwh_ffill": round(brent_eur_mwh, 3) if brent_eur_mwh else "",
            "sek_per_eur_ffill": eur_ff,
            "sek_per_usd_ffill": usd_ff,
        })
        d += dt.timedelta(days=1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def avg(src, a, b):
        v = [x for k, x in src.items() if a <= k <= b]
        return (sum(v) / len(v), len(v)) if v else (None, 0)
    periods = [("Oct", dt.date(2026, 10, 1), dt.date(2026, 10, 31)),
               ("Nov", dt.date(2026, 11, 1), dt.date(2026, 11, 30)),
               ("Dec1-16", dt.date(2026, 12, 1), dt.date(2026, 12, 16)),
               ("Q4todate", START, END)]
    for name, src in (("EUA", e), ("TTF", ttf), ("THE", the), ("ETF", etf), ("Brent", br),
                      ("SEK/EUR", eur), ("SEK/USD", usd)):
        print(name, {p: avg(src, a, b) for p, a, b in periods})
    both = [k for k in ttf if k in the]
    est = {dt.date.fromisoformat(r["date"]): r["ttf_est_eur_mwh"] for r in rows if r["ttf_est_eur_mwh"] != ""}
    print("TTF est", {p: avg(est, a, b) for p, a, b in periods})
    print("THE-TTF mean spread", sum(the[k] - ttf[k] for k in both) / len(both), len(both))
    both = [k for k in etf if k in ttf]
    print("ETF-TTF mean spread", sum(etf[k] - ttf[k] for k in both) / len(both), len(both))
    print("wrote", OUT, len(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
