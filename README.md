# Fair Time Benchmarks for Unmatched Routes

**Peer-group segmentation that gives every driving segment a fair expected time, including the 42% that had never been driven the same way twice.**

**Where this started:** my Oklahoma State University industry capstone (spring 2025, team of four) with a U.S. bulk tank-truck carrier. This repository is the redesigned, KPI-report version of that work; I led the segment clustering.

[Live dashboard](https://driverclustering.streamlit.app/) · [Business analysis: stakeholders, KPI definitions, requirements, as-is / to-be](docs/business-analysis.md) · [Portfolio](https://srikarananand.github.io/)

---

## The business question

A U.S. bulk tank-truck carrier paid drivers in a way that didn't reflect how well they performed. To change that, the carrier needed a **benchmark for how long any trip should take**: load, drive and unload.

Exact route matching covered most segments. But **~122K of 289K driving segments (42%) had no historical match**: one-off combinations of distance, region and time of day. Without a benchmark for them, any performance measure would be incomplete or unfair.

## What I did

Oklahoma State University industry capstone, spring 2025, team of four. I contributed across the project and **led Phase 3, the segment clustering**.

| Phase | Approach | Result |
|---|---|---|
| 1 · Identical segments | Same start and end location → route label | 6,733 route labels (Phases 1–2) |
| 2 · Similar segments | Near-identical segments merged into labels | |
| **3 · Clustering (my lead)** | Fuzzy C-Means on duration, speed, distance, start time and location | **35 peer groups** covering ~122K unmatched segments |

The benchmarks run inside the carrier's database as three **SQL stored procedures** (load, drive, unload). The drive procedure chains segments with Dijkstra's shortest-path search. Each segment uses its own route median when it has ≥10 historical runs, and its **peer-group median** otherwise.

## Key takeaways

1. **The gap was coverage, not modeling.** Lookup tables can't benchmark segments that never repeat. Peer groups can.
2. **Peer groups cut benchmark error by 75%.** In a hold-out test, mean absolute error falls from **108 to 28 minutes** against a single fleet-wide benchmark. Expected-time spread drops from ±138 to ±36 min, close to the ±26 min of an exact route match.
3. **Benchmarks hold up end to end.** On a Tulsa → Denison → Austin trip, the driving benchmark (457 min) landed **within 1.1% of Google Maps** (452 min). The full trip benchmark is 578 min including load and unload.
4. **Most drivers are on pace.** **95%** of the 439 drivers with ≥50 segments run within ±10% of their peer benchmark. That focuses coaching on about 20 drivers instead of everyone who runs long routes.

## Recommendations

- Run the procedures over the full history and publish a **benchmark table** for dispatch and payroll.
- Use peer-group medians to **benchmark new lanes on day one**.
- Ground driver compensation in **expected time**, with the pace index as a screening signal.
- Next: add weekend and time-of-day filters to the load and unload procedures, and refresh the groups each quarter.

## Model quality

| Metric | Score | Reading |
|---|---|---|
| Fuzzy partition coefficient | 0.923 | Segments belong clearly to one group |
| Silhouette | 0.276 | Groups are distinct, with some natural overlap |
| Calinski–Harabasz | 1,387 | Groups are far apart relative to their size |
| Davies–Bouldin | 0.46 | Low overlap between groups |

## Limits

- Duration is a clustering input, so group medians describe historical segments. New lanes rely on segment chaining first.
- The pace index doesn't see weather, shipper delays or equipment issues. It is a reason to start a review, not a verdict.
- The Google Maps comparison covers one demonstration route. A multi-lane back-test is the next step.

## Repository

```
dashboard.py             Streamlit app (6 views: summary, method, peer groups, trip, drivers, limits)
analysis.py              All calculations, pure pandas, reproducible outside the app
data/segments.csv.gz     Phase 3 segments, driver IDs anonymized
data/peer_groups.csv     35 peer groups with business-readable names
scripts/prepare_data.py  Builds the two data files from the raw clustering output
```

Run locally: `pip install -r requirements.txt && streamlit run dashboard.py`

**Stack:** Python · pandas · scikit-learn · Fuzzy C-Means · NetworkX · SQL stored procedures · Plotly · Streamlit
