"""
Analysis layer for the dashboard: pure pandas, no Streamlit, so every
number shown in the app can be reproduced and tested on its own.
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"

# ---------------------------------------------------------------------------
# Figures from the full project (all 289K segments live in the client
# database; only the Phase 3 subset is published here).
# ---------------------------------------------------------------------------
PROJECT = {
    "total_segments": 289_486,
    "phase3_segments": 122_000,        # segments with no identical / similar match
    "route_labels": 6_733,             # labels created in Phases 1-2
    "peer_groups": 35,
    "label_sd_min": 26,                # duration spread within a Phase 1-2 route label
    "fpc": 0.9227,
    "silhouette": 0.276,
    "calinski_harabasz": 1387.4,
    "davies_bouldin": 0.46,
}

# Tulsa -> Denison -> Austin demonstration trip (minutes)
ROUTE_DEMO = [
    ("Load · Tulsa", 34, "Load procedure"),
    ("Drive · Tulsa → Denison", 168, "Drive procedure"),
    ("Stop · Denison", 39, "Drive procedure"),
    ("Drive · Denison → Austin", 289, "Drive procedure"),
    ("Unload · Austin", 48, "Unload procedure"),
]
GOOGLE_MAPS = {"Drive · Tulsa → Denison": 177, "Drive · Denison → Austin": 269}
GOOGLE_MAPS_END_TO_END = 452   # single Tulsa -> Austin projection (driving only)

BANDS = ["Yard & local", "Short haul", "Mid-range", "Regional", "Long haul"]


def load_segments() -> pd.DataFrame:
    return pd.read_csv(DATA / "segments.csv.gz", dtype={"start_zip": str, "end_zip": str})


def load_groups() -> pd.DataFrame:
    g = pd.read_csv(DATA / "peer_groups.csv")
    g["band"] = pd.Categorical(g["band"], BANDS, ordered=True)
    return g


def attach_groups(seg: pd.DataFrame, groups: pd.DataFrame) -> pd.DataFrame:
    cols = ["group", "name", "band", "region", "timing", "median_min"]
    out = seg.merge(groups[cols], on="group", how="left")
    return out.rename(columns={"median_min": "benchmark_min"})


def benchmark_accuracy(seg: pd.DataFrame, seed: int = 0, test_share: float = 0.2) -> dict:
    """Hold-out test: how far is a segment's actual time from its benchmark?

    Compares one fleet-wide median (the 'before' state) against the median of
    the segment's peer group, both learned on 80% of segments and scored on
    the remaining 20%.
    """
    rng = np.random.default_rng(seed)
    test = rng.random(len(seg)) < test_share
    train, hold = seg[~test], seg[test]
    y = hold["duration_min"]

    fleet = train["duration_min"].median()
    by_group = hold["group"].map(train.groupby("group")["duration_min"].median())

    err_fleet = (y - fleet).abs()
    err_group = (y - by_group).abs()
    return {
        "mae_fleet": err_fleet.mean(),
        "mae_group": err_group.mean(),
        "error_reduction": 1 - err_group.mean() / err_fleet.mean(),
        "within_30_fleet": (err_fleet <= 30).mean(),
        "within_30_group": (err_group <= 30).mean(),
        "test_rows": int(test.sum()),
    }


def spread_comparison(seg: pd.DataFrame) -> pd.DataFrame:
    """Typical duration spread (std dev, minutes) under each benchmarking approach."""
    within = seg.groupby("group")["duration_min"].std().mean()
    return pd.DataFrame({
        "approach": [
            "Fleet-wide average",
            "Peer group (Phase 3)",
            "Exact route (Phases 1–2)",
        ],
        "spread_min": [seg["duration_min"].std(), within, PROJECT["label_sd_min"]],
    })


def driver_index(seg_g: pd.DataFrame, min_segments: int = 50) -> pd.DataFrame:
    """Pace index per driver: median of (actual time / peer-group benchmark).

    1.00 = on benchmark, 1.10 = typically 10% slower than peers on comparable
    segments, 0.90 = 10% faster.
    """
    s = seg_g[seg_g["benchmark_min"] > 0].copy()
    s["ratio"] = s["duration_min"] / s["benchmark_min"]
    d = s.groupby("driver").agg(
        segments=("ratio", "size"),
        pace_index=("ratio", "median"),
        groups_driven=("group", "nunique"),
        hours_driven=("duration_min", lambda x: x.sum() / 60),
    )
    d = d[d["segments"] >= min_segments].reset_index()
    d["status"] = np.select(
        [d["pace_index"] > 1.10, d["pace_index"] < 0.90],
        ["Review: slower than peers", "Review: faster than peers"],
        "Within ±10% of benchmark",
    )
    return d.sort_values("pace_index", ascending=False)


def route_rollup() -> dict:
    total = sum(m for _, m, _ in ROUTE_DEMO)
    drive = sum(m for n, m, _ in ROUTE_DEMO if n.startswith("Drive"))
    google = GOOGLE_MAPS_END_TO_END
    return {"total": total, "drive": drive, "google": google, "gap_pct": (drive - google) / google}
