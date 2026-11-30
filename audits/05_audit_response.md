# Response to the instructor audit of Checkpoint 3

Responds to [`04_instructor_audit.md`](04_instructor_audit.md) (audited commit `e3099e5`).

| ID | Severity | Response | Evidence |
|---|---|---|---|
| B1 | Blocking | Fixed: v1 runs in the pipeline. The result is not significant | `outputs/`, `specs_tried.md` |
| B2 | Minor | Fixed once this branch is merged into `main` | `README.md`, `CONTRIBUTING.md`, `audits/` |
| B3 | Minor | Fixed | `data/output/transactions.csv`, `data/output/insider_history.csv` |

## First, a correction to our earlier work

While preparing v1 we read the paper's rule (Cohen, Malloy and Pomorski, NBER working paper 16454) and found **our classifier did not follow it.**

| | Paper | Our earlier code |
|---|---|---|
| History needed to classify | a trade in each of the 3 prior years | none: any non-routine purchase was "opportunistic" |
| Trades counted | open-market buys and sales | purchases only |
| When labels are set | start of each calendar year, per insider | per purchase |

So these earlier statements are wrong or unsupported: the v0 "opportunistic" label on the WY event, and the routine and opportunistic counts and returns from the all-firm test in `dev/all_firms_test/`. They appear in `01_self_audit.md`, `03_audit_response.md` and our Checkpoint 2 proposal. We leave the dated audit files as written and correct them here. `03` also said the classifier "now produces routine labels on real data"; those labels came from the old rule.

The fix is in `src/classify_insiders.py`, with a test for each part of the rule in `dev/test_classifier.py`.

## B1 · No v1: the main comparison can't be computed

**Response: fixed, in the pipeline (`python run_all.py --force`).** The sample, filters, classification rule and headline test were logged in `specs_tried.md` and committed (`252922b`) before the run. No setting was changed after seeing results.

Sample: CEO and CFO open-market purchases filed 2020 to 2022 by firms on the January 1 S&P 500 list of the filing year, with trade history from 2017. From `outputs/sample_funnel.csv`: 390 purchases in the window, 225 pass the size and 10b5-1 filters, 187 have return data.

Headline (`outputs/summary_by_trade_type.csv`, `outputs/difference_opp_minus_routine.csv`), CAR[+1,+20]:

| Group | n | Mean CAR | t |
|---|---|---|---|
| Opportunistic | 17 | +4.70% | 1.22 |
| Routine | 20 | +1.22% | 0.81 |
| Unclassified | 150 | +2.86% | 3.99 |
| All | 187 | +2.85% | 4.14 |
| **Opportunistic minus routine** | 17 and 20 | **+3.48 points** | **0.84 (Welch)** |

**We do not find a statistically significant difference.** The sign matches the paper, but the sample cannot tell the gap apart from zero. We ran these diagnostics after seeing the headline (`src/robustness.py`, `outputs/robustness_by_trade_type.csv`), and they show the gap is fragile:
- **One event matters a lot.** Without the largest absolute CAR in each group, the means are +2.00% (opportunistic) and +2.20% (routine). The largest opportunistic event is FANG, filed 2020-03-11 (+47.9%).
- **Medians go the other way:** +0.46% opportunistic, +1.96% routine.
- **The gap comes from the COVID crash.** Outside February to April 2020, the means are +0.74% (11 events) and +0.68% (17 events).
- **The routine group is concentrated:** 12 of its 20 events are one insider at ED, who bought monthly. The group has 7 insiders.

**All purchases together** average a positive CAR. The simple t-statistic (4.14) treats events as independent, which they are not. Averaging within each filing month first gives a mean of +2.13% with t = 2.79 (34 months). We read this as suggestive: it has not been adjusted for risk beyond a one-factor market model, for missing delisted firms, or for trading costs.

**Why the classified groups are small:** 245 of the 390 window purchases are unclassified, mostly because the paper requires a trade in each of the three prior years. Of 125 routine purchases, 104 fall under the $10,000 size filter (`outputs/sample_funnel.csv`). We did not change the filter after seeing this.

**Checks:** both contract files pass their validators; accession and (accession, t) are unique; the event study's built-in independent recompute matched on a randomly drawn event (ITW, filed 2020-05-08). The FANG filing was opened on EDGAR (CEO, code P, filed 2020-03-11, 17,146 shares at 28.4032; our value reflects the price rounded to cents). The FANG and ED labels were checked against their trade history. This is not a random-sample hand check of v1 rows, which is still to do.

**Still open:** a longer sample to enlarge the classified groups; standard errors clustered by filing month; a random-sample EDGAR check of v1 rows.

## B2 · The fixes on PR #8 aren't on `main`

**Response: fixed once the v1 branch is merged into `main`.** The branch includes the Checkpoint 2 commits from PR #8 (`95e90a8`): the response, `audits/hand_check_v0.csv`, `CONTRIBUTING.md` and the project-first README.

## B3 · The full run can't be rerun without SEC

**Response: fixed.** The v1 `data/output/transactions.csv` (one row per purchase) and `data/output/insider_history.csv` (the buys and sales the classifier uses) are committed. Both come from public SEC data. On a clone, the price download, event study, classifier and reports run from these files without SEC access. Prices still come from yfinance, so returns can drift slightly. `dev/test_all_firms.py` is marked historical: it used the v0 settings and the old rule.

**Disclosed:** yfinance had no prices for CERN, CTRA, DFS, DISCK, HFC, K, MRO, NBL, NLSN, PBCT, SEE, WRK and XEC (run of 2026-11-30). Together with one event that had too little estimation data (PARA), that removes 38 of the 225 eligible purchases. SEC downloads for a few ticker symbols on the yearly lists found no filings in the window (the list appears to use later symbols for some renamed firms), so those firms may be under-covered.
