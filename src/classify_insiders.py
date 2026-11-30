"""Step 6: routine vs opportunistic classification (Cohen, Malloy & Pomorski 2012).

The rule, as described in NBER working paper 16454 ("Decoding Inside Information"):
  * Labels are set at the START of each calendar year Y, for each insider at each
    firm, from trades in the config.ROUTINE_LOOKBACK_YEARS years before Y.
  * An insider is classifiable only with at least one trade in EACH of those years.
  * ROUTINE: traded in the same calendar month in all of those years.
  * OPPORTUNISTIC: classifiable, with no such month.
  * UNCLASSIFIED: everyone else (including first-time buyers).
  * History is open-market purchases AND sales (config.HISTORY_CODES).
A purchase gets the label for the year of its trade date.
No look-ahead: only trades already FILED before January 1 of year Y are used.

Real run : reads data/output/transactions.csv and config.INSIDER_HISTORY_CSV,
           rewrites the trade_type column, then writes data/output/classified.flag.
--sample : reads data/sample/ (its purchases are the only history, so rows come out
           unclassified); writes data/temp/transactions_classified_sample.csv.
"""
import pandas as pd

import analyst_io as aio
import config

KEY = ["issuer_cik", "insider_cik"]


def label_for_year(trades: pd.DataFrame, year: int, lookback_years: int, history_start) -> str:
    """Label of one insider-firm pair for calendar year `year`.
    `trades` holds that pair's history (trans_date, filing_date)."""
    first_needed = year - lookback_years
    if first_needed < pd.Timestamp(history_start).year:
        return "unclassified"  # the data does not reach back far enough
    known = trades[(trades["filing_date"] < pd.Timestamp(year, 1, 1))
                   & trades["trans_date"].dt.year.between(first_needed, year - 1)]
    months = [set(known.loc[known["trans_date"].dt.year == y, "trans_date"].dt.month)
              for y in range(first_needed, year)]
    if not all(months):
        return "unclassified"  # no trade in at least one of the prior years
    return "routine" if set.intersection(*months) else "opportunistic"


def classify(tx: pd.DataFrame, history: pd.DataFrame, lookback_years: int, history_start) -> pd.Series:
    """Return a trade_type Series aligned with tx.index."""
    by_pair = {k: g for k, g in history.groupby(KEY)}
    empty = history.iloc[0:0]
    cache, labels = {}, []
    for issuer, insider, trans in zip(tx["issuer_cik"], tx["insider_cik"], tx["trans_date"]):
        key = (issuer, insider, trans.year)
        if key not in cache:
            cache[key] = label_for_year(by_pair.get((issuer, insider), empty), trans.year,
                                        lookback_years, history_start)
        labels.append(cache[key])
    return pd.Series(labels, index=tx.index, name="trade_type")


def main() -> None:
    args = aio.parse_args(__doc__)
    tx_path, _, _ = aio.paths(args.sample)
    aio.require(tx_path, "transactions.csv")
    tx = aio.load_transactions(tx_path)
    if args.sample:
        history = tx[KEY + ["trans_date", "filing_date"]]
    else:
        aio.require(config.INSIDER_HISTORY_CSV, "insider_history.csv")
        history = pd.read_csv(config.INSIDER_HISTORY_CSV, parse_dates=["filing_date", "trans_date"])
    tx["trade_type"] = classify(tx, history, config.ROUTINE_LOOKBACK_YEARS, config.HISTORY_START)
    print(tx["trade_type"].value_counts().to_string())
    if args.sample:
        config.DATA_TEMP.mkdir(parents=True, exist_ok=True)
        tx.to_csv(config.DATA_TEMP / "transactions_classified_sample.csv", index=False)
    else:
        tx.to_csv(config.TRANSACTIONS_CSV, index=False)
        (config.DATA_OUTPUT / "classified.flag").write_text("done\n")


if __name__ == "__main__":
    main()
