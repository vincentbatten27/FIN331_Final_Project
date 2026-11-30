"""Self-test for src/classify_insiders.py on a hand-built toy history.

Run:  python dev/test_classifier.py
Checks each part of the paper's rule and that nothing filed after January 1 of the
label year can change a label (no look-ahead).
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from classify_insiders import classify  # noqa: E402

START = "2017-01-01"


def trades(insider, dates, issuer=1, filed_after_days=2):
    t = pd.to_datetime(dates)
    return pd.DataFrame({"issuer_cik": issuer, "insider_cik": insider, "trans_date": t,
                         "filing_date": t + pd.Timedelta(days=filed_after_days)})


def label(insider, history, trade_date="2020-06-15", issuer=1):
    tx = trades(insider, [trade_date], issuer)
    return classify(tx, history, 3, START).iloc[0]


# same month (November) in 2017, 2018, 2019 -> routine, whatever month the 2020 trade is in
h = trades(1, ["2017-11-05", "2018-11-04", "2019-11-03"])
assert label(1, h) == "routine"
# a trade in each year, but no shared month -> opportunistic
assert label(2, trades(2, ["2017-02-05", "2018-05-04", "2019-09-03"])) == "opportunistic"
# a missing year -> unclassified, even with repeated months
assert label(3, trades(3, ["2017-11-05", "2019-11-03", "2019-11-20"])) == "unclassified"
# first-time buyer -> unclassified
assert label(4, trades(99, ["2019-01-01"])) == "unclassified"
# lookback reaches before the data -> unclassified
assert label(1, h, trade_date="2019-06-15") == "unclassified"
# history at a different firm does not count
assert label(1, h, issuer=2) == "unclassified"
# no look-ahead: a 2019 trade filed after Jan 1 2020 is not yet known
late = pd.concat([trades(5, ["2017-11-05", "2018-11-04"]),
                  trades(5, ["2019-11-03"], filed_after_days=90)])
assert label(5, late) == "unclassified"
# trades during the label year do not change that year's label
more = pd.concat([trades(2, ["2017-02-05", "2018-05-04", "2019-09-03"]),
                  trades(2, ["2020-02-01", "2020-05-01", "2020-09-01"])])
assert label(2, more) == "opportunistic"
print("classifier self-test passed")
