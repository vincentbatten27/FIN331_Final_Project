# Response to the instructor audit of Checkpoint 3

Responds to [`04_instructor_audit.md`](04_instructor_audit.md) (audited commit `e3099e5`).

## B1: Fixed (`98554ea`, merged in `5a40711`)

That "Blocking" tag is theoretically correct, but it's flagging the end goal not being complete on a project that wasn't complete. Nonetheless, the full v1 is now complete and the results are done. The results show a higher average of opportunistic purchases vs routine purchases, but not enough to be statistically significant: opportunistic +4.70%, n=17, t=1.22, versus routine of +1.22%, n=20, t=0.81. What next? We could increase the period and the number of insiders in order to have more definitive and precise results based on statistical significance.

## B2: Fixed (`5a40711`)

Also, not a bug. This is just due to wanting the instructor audit in prior to committing to main, so it's intentional. Nonetheless, main has all the information, and Streamlit is attached to it now.

## B3: Fixed (`98554ea`, merged in `5a40711`)

Returns depend on Yahoo Finance, and it is true that in order to do a full rebuild, you need an environment for the SEC. There is an example file making it readily apparent how to create the .env to set it up, if needed. But, we have the SEC data saved for the v1 transactions, so to mimic the period/companies, you do not need SEC access.
