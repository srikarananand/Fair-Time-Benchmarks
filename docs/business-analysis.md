# Business analysis: a fair trip-time KPI for driver pay

This page sets out the business side of the capstone: who needed what, how the KPI is defined, the requirements the benchmarks had to meet, and how the process changes. The numbers come from the analysis in this repository. The stakeholder roles describe the functions a carrier would involve; they are not the names or titles of the client's staff.

## 1. Problem statement

A U.S. bulk tank-truck carrier paid drivers in a way that did not reflect how well they performed. To pay on performance, the carrier needed an expected time for every trip: load, drive and unload. Exact route history covered most driving segments, but about 122,000 of 289,000 segments (42%) had never been driven the same way twice. Any performance measure that skipped them would be incomplete or unfair.

## 2. Stakeholders

| Role | What they need | What they get |
|---|---|---|
| Operations leadership (sponsor) | A pay basis drivers accept as fair | A benchmark for every segment and a pace index per driver |
| Payroll | A stable, auditable expected time per trip | A benchmark table produced by SQL stored procedures |
| Dispatch | Expected times for new lanes from day one | Peer-group benchmarks for unmatched segments |
| Driver managers and coaches | To know who to coach, and why | Drivers outside ±10% of benchmark, flagged for review |
| Drivers | Not to be penalized for hard routes | Comparison only against similar segments |
| Database / IT | Logic that runs inside the existing database | Three stored procedures: load, drive, unload |

## 3. KPI definitions

| KPI | Definition | Used for |
|---|---|---|
| Segment benchmark | The segment's own route median when it has at least 10 historical runs; otherwise its peer-group median | Expected drive time |
| Trip benchmark | Load + chained drive segments (shortest path) + unload benchmarks | Expected time for a whole trip |
| Pace index | Median of a driver's (actual time ÷ segment benchmark). 1.00 means on benchmark; 1.10 means about 10% slower than peers on comparable segments | Screening for coaching |
| Benchmark error | Mean absolute error of the benchmark against actual time on held-out segments | Accepting the method |

## 4. Requirements

| ID | Requirement | How it was met |
|---|---|---|
| R-1 | Every segment has an expected time, including one-off segments | 35 peer groups cover the ~122,000 unmatched segments |
| R-2 | Drivers are compared only with similar work | Peer groups built from duration, speed, distance, start time and location |
| R-3 | Benchmarks must be clearly more accurate than a single fleet-wide average | Mean absolute error fell from 108 to 28 minutes (75%) on a hold-out test |
| R-4 | Trip benchmarks must be credible to a layperson | A Tulsa → Denison → Austin drive benchmark of 457 minutes came within 1.1% of Google Maps (452 minutes) |
| R-5 | Logic runs in the carrier's database, not a separate tool | SQL stored procedures for load, drive and unload |
| R-6 | The pace index starts a review; it is not a verdict | Documented limit: it cannot see weather, shipper delays or equipment issues |

## 5. Process: as-is and to-be

**As-is**

```mermaid
flowchart LR
  A[Trip completed] --> B[Pay calculated without a fair expected time]
  B --> C[Long or unusual routes look slow]
  C --> D[Coaching and pay disputes on everyone with hard routes]
```

**To-be**

```mermaid
flowchart LR
  A[Trip completed] --> B[Stored procedures assign load, drive and unload benchmarks]
  B --> C[Pace index per driver]
  C --> D{Within ±10% of benchmark?}
  D -- Yes --> E[Pay on expected time, no review]
  D -- No --> F[Manager review with context: weather, shipper, equipment]
```

## 6. Outcome

- 95% of the 439 drivers with at least 50 segments ran within ±10% of their peer benchmark. Coaching can focus on about 20 drivers instead of everyone who runs long routes.
- New lanes get an expected time on day one from their peer group.

## 7. Open items for the sponsor

1. Back-test trip benchmarks on many lanes, not one demonstration route.
2. Add weekend and time-of-day filters to the load and unload procedures.
3. Agree how often peer groups are refreshed (proposed: quarterly) and who signs off the change.

Team of four, Oklahoma State University industry capstone, spring 2025. I led the segment clustering.
