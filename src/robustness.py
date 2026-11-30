"""Diagnostics on the v1 results. Added AFTER the headline result was seen (see
specs_tried.md): they test how fragile it is and are not new headline specs.

Writes to outputs/ (or outputs/sample/ with --sample):
  sample_funnel.csv : purchases filed in the sample window, by trade type: how many
      fall under the size filter, are 10b5-1 trades, are eligible, and have returns
  robustness_by_trade_type.csv : concentration (firms, insiders, largest insider),
      mean, median, mean without the largest absolute CAR, mean and t-stat of
      monthly averages (events filed in the same month share market conditions),
      and means for events filed inside and outside Feb-Apr 2020
"""
import numpy as np
import pandas as pd

import analyst_io as aio
import config

CRASH_MONTHS = ["2020-02", "2020-03", "2020-04"]  # the COVID crash, reported separately


def funnel(tx: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    w = tx[tx["filing_date"].between(pd.Timestamp(config.SAMPLE_START),
                                     pd.Timestamp(config.SAMPLE_END))].copy()
    w["under_size_filter"] = w["usd_value"] < config.MIN_USD_VALUE
    w["is_plan"] = w["is_10b5_1"] == 1
    w["eligible"] = ~w["under_size_filter"] & ~(w["is_plan"] & config.EXCLUDE_10B5_1)
    w["with_returns"] = w["accession"].isin(events["accession"])
    out = w.groupby("trade_type").agg(
        purchases=("accession", "size"), under_size_filter=("under_size_filter", "sum"),
        plan_10b5_1=("is_plan", "sum"), eligible=("eligible", "sum"),
        with_returns=("with_returns", "sum"))
    out.loc["all"] = out.sum()
    return out.astype(int).reset_index()


def robustness(events: pd.DataFrame) -> pd.DataFrame:
    ev = events.assign(month=events["filing_date"].dt.to_period("M").astype(str))
    ev["crash"] = ev["month"].isin(CRASH_MONTHS)
    rows = []
    for name, g in list(ev.groupby("trade_type")) + [("all", ev)]:
        car = g["CAR"]
        monthly = g.groupby("month")["CAR"].mean()
        monthly_t = (monthly.mean() / (monthly.std(ddof=1) / np.sqrt(len(monthly)))
                     if len(monthly) > 1 else np.nan)
        rows.append(dict(
            trade_type=name, n=len(g), firms=g["ticker"].nunique(),
            insiders=g["insider_cik"].nunique(),
            events_from_largest_insider=int(g["insider_cik"].value_counts().iloc[0]),
            mean_car=car.mean(), median_car=car.median(), share_positive=(car > 0).mean(),
            mean_car_without_largest=car.drop(car.abs().idxmax()).mean() if len(g) > 1 else np.nan,
            months=len(monthly), mean_of_monthly_means=monthly.mean(), t_monthly=monthly_t,
            n_crash=int(g["crash"].sum()), mean_car_crash=g.loc[g["crash"], "CAR"].mean(),
            n_not_crash=int((~g["crash"]).sum()), mean_car_not_crash=g.loc[~g["crash"], "CAR"].mean()))
    return pd.DataFrame(rows)


def main() -> None:
    args = aio.parse_args(__doc__)
    tx_path, panel_path, out_dir = aio.paths(args.sample)
    aio.require(tx_path, "transactions.csv")
    aio.require(panel_path, "event_panel.csv")
    tx = aio.load_transactions(tx_path)
    events = aio.event_car(tx, aio.load_panel(panel_path)).reset_index(drop=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    f, r = funnel(tx, events), robustness(events)
    f.to_csv(out_dir / "sample_funnel.csv", index=False)
    r.to_csv(out_dir / "robustness_by_trade_type.csv", index=False)
    print(f.to_string(index=False))
    print(r.T.to_string(header=False))


if __name__ == "__main__":
    main()
