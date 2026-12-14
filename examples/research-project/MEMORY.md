# Paper Lab

## Question

2026-03-09 · Synthetic study. The owner requested the median processing time for the five fixed trials in [the sample](times.csv). Use all completed trials. No live service is involved.

## Result and reproduction

Run `python3 -I -B summarize.py` from this folder with Python 3.10+ and the standard library. [The script](summarize.py) must print `n=5 median_ms=12` exactly. Both the data and script are needed to repeat the calculation. Keep their versions with this note.

This tiny sample describes these trials only. No production performance, deployment or external publication is established. Next check whether adding a slow outlier changes the median in a separate copy.
