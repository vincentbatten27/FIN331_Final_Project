"""Step 3: S&P 500 membership and the firm universe.

Owner: Developer (Eric).

Input  : config.SP500_YEARLY_CSV (one row per year, first column is the year, the
         rest are tickers as of Jan 1; no header).
Output : data/output/sp500_membership.csv (year, ticker) and
         data/output/universe.csv: (year, ticker) for every year from
         config.SAMPLE_START to config.SAMPLE_END.
Do     : membership for an event is the list for that event's year (as of Jan 1).
         The universe is rebuilt per year, so no year borrows another year's list.
Note   : Jan-1 snapshots miss mid-year changes; see README Threats.
"""
import csv

import pandas as pd

import config

MEMBERSHIP_CSV = config.DATA_OUTPUT / "sp500_membership.csv"
UNIVERSE_CSV = config.DATA_OUTPUT / "universe.csv"


def load_membership() -> pd.DataFrame:
    """Long table (year, ticker) from the ragged, header-less yearly file."""
    rows = []
    with open(config.SP500_YEARLY_CSV, newline="") as f:
        for line in csv.reader(f):
            if not line or not line[0].strip():
                continue
            year = int(line[0])
            rows += [(year, t.strip().upper()) for t in line[1:] if t.strip()]
    df = pd.DataFrame(rows, columns=["year", "ticker"]).drop_duplicates()
    return df.sort_values(["year", "ticker"]).reset_index(drop=True)


def build_universe(membership: pd.DataFrame) -> pd.DataFrame:
    """(year, ticker) for each sample year, each from its own Jan-1 list."""
    years = range(config.SAMPLE_START.year, config.SAMPLE_END.year + 1)
    missing = sorted(set(years) - set(membership["year"]))
    if missing:
        raise SystemExit(f"No Jan-1 list for: {missing}")
    return membership[membership["year"].isin(years)].reset_index(drop=True)


def main() -> None:
    config.DATA_OUTPUT.mkdir(parents=True, exist_ok=True)
    membership = load_membership()
    universe = build_universe(membership)
    membership.to_csv(MEMBERSHIP_CSV, index=False)
    universe.to_csv(UNIVERSE_CSV, index=False)
    counts = membership.groupby("year").size()
    print(f"sp500_membership.csv: {len(membership)} rows, years {counts.index.min()}-{counts.index.max()} "
          f"({counts.min()}-{counts.max()} tickers per year)")
    print(f"universe.csv: {len(universe)} firm-years, {universe['ticker'].nunique()} distinct tickers")


if __name__ == "__main__":
    main()
