"""
Prepare the public dataset used by the dashboard.

Input : fuzzywithgeo.csv  (raw Phase 3 output: unmatched driving segments + FCM cluster)
Output: data/segments.csv.gz  (slim, anonymized)
        data/peer_groups.csv  (one row per FCM cluster, with a plain-English name)

Why:
- Driver IDs are replaced with anonymous codes (D-001, ...) so no client
  identifiers are published.
- Unused index/time columns are dropped to keep the app fast.
- Each of the 35 clusters gets a business-readable name built from its
  centroid: distance band + region + weekday/weekend.

Usage: python scripts/prepare_data.py path/to/fuzzywithgeo.csv
"""
import sys
from pathlib import Path

import pandas as pd

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "fuzzywithgeo.csv")
OUT = Path(__file__).resolve().parents[1] / "data"
OUT.mkdir(exist_ok=True)

raw = pd.read_csv(RAW)

# --- anonymize drivers -------------------------------------------------------
codes = {d: f"D-{i:03d}" for i, d in enumerate(pd.unique(raw["Driver_TMW_ID"]), 1)}

seg = pd.DataFrame({
    "segment_id": raw["SegmentID"],
    "driver": raw["Driver_TMW_ID"].map(codes),
    "start_zip": raw["StartLocation"].astype(str).str.zfill(5),
    "end_zip": raw["EndLocation"].astype(str).str.zfill(5),
    "duration_min": raw["SegmentDuration"],
    "distance_mi": raw["DistanceTraveled_Odometer"],
    "avg_speed_mph": raw["AvgSpeed"].round(1),
    "start_hour": raw["StartHour"],
    "weekday": raw["Weekday"],
    "is_weekend": raw["IsWeekend"].astype(int),
    "lat": raw["lat"].round(3),
    "lng": raw["lng"].round(3),
    "group": raw["Cluster_FCM"],
})

# --- name each peer group ----------------------------------------------------
def distance_band(mi):
    if mi < 15:
        return "Yard & local"
    if mi < 75:
        return "Short haul"
    if mi < 200:
        return "Mid-range"
    if mi < 350:
        return "Regional"
    return "Long haul"


def region(lat, lng):
    if lng < -102:
        return "Mountain West"
    if lat >= 38 and lng >= -92:
        return "Midwest"
    if lng >= -90:
        return "Southeast"
    if -94 <= lng < -90:
        return "Mid-South"
    if lat < 34:
        return "Texas & Gulf"
    return "Southern Plains"


g = seg.groupby("group").agg(
    segments=("segment_id", "size"),
    median_min=("duration_min", "median"),
    mean_min=("duration_min", "mean"),
    sd_min=("duration_min", "std"),
    mean_mi=("distance_mi", "mean"),
    sd_mi=("distance_mi", "std"),
    mean_mph=("avg_speed_mph", "mean"),
    median_start_hour=("start_hour", "median"),
    weekend_share=("is_weekend", "mean"),
    lat=("lat", "mean"),
    lng=("lng", "mean"),
).reset_index()

g["band"] = g["mean_mi"].apply(distance_band)
g["region"] = [region(a, b) for a, b in zip(g["lat"], g["lng"])]
g["timing"] = g["weekend_share"].apply(lambda s: "Weekend" if s >= 0.5 else "Weekday")
g["name"] = [
    f"G{gid:02d} · {b} · {r} · {t}"
    for gid, b, r, t in zip(g["group"], g["band"], g["region"], g["timing"])
]
g = g.round(2)

seg.to_csv(OUT / "segments.csv.gz", index=False, compression="gzip")
g.to_csv(OUT / "peer_groups.csv", index=False)
print(f"wrote {len(seg):,} segments, {len(g)} peer groups -> {OUT}")
