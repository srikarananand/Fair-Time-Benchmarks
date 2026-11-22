"""
Fair Time Benchmarks for Unmatched Routes
Peer-group segmentation (Fuzzy C-Means) for a U.S. bulk tank-truck carrier.

Run locally:  streamlit run dashboard.py
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import analysis as A

# ---------------------------------------------------------------------------
# Page + visual system
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Fair Time Benchmarks for Unmatched Routes",
    page_icon="◼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

INK, INK_2, MUTED = "#1b1b1a", "#52514e", "#8a8984"
GRID, RULE, SURFACE = "#ecebe7", "#dedcd6", "#ffffff"
ACCENT, ALERT = "#2a78d6", "#eb6834"
BAND_COLORS = dict(zip(A.BANDS, ["#9ec5f4", "#6da7ec", "#3987e5", "#1c5cab", "#0d366b"]))
PORTFOLIO = "https://srikarananand.github.io/"
REPO = "https://github.com/srikarananand/Fair-Time-Benchmarks"

st.markdown(
    f"""
<style>
  #MainMenu, footer, header [data-testid="stToolbar"] {{visibility: hidden;}}
  .block-container {{max-width: 1180px; padding-top: 2.2rem; padding-bottom: 4rem;}}
  html, body, [class*="css"] {{color: {INK};}}
  h1, h2, h3 {{letter-spacing: -0.01em; font-weight: 600;}}
  .eyebrow {{font-size: .78rem; letter-spacing: .08em; text-transform: uppercase; color: {MUTED}; margin-bottom: .2rem;}}
  .lede {{font-size: 1.12rem; color: {INK_2}; line-height: 1.55; max-width: 860px;}}
  .meta {{font-size: .86rem; color: {MUTED}; margin-top: .4rem;}}
  .meta a {{color: {INK_2};}}
  .tile {{border-top: 2px solid {INK}; padding: .75rem 0 .25rem 0;}}
  .tile .v {{font-size: 2.1rem; font-weight: 600; line-height: 1.1;}}
  .tile .l {{font-size: .92rem; color: {INK_2}; margin-top: .35rem; line-height: 1.4;}}
  .takeaway {{border-left: 3px solid {ACCENT}; padding: .55rem 0 .55rem 1rem; margin: .4rem 0 1.2rem 0;
             font-size: 1.02rem; line-height: 1.5;}}
  .takeaway b {{font-weight: 600;}}
  .step {{border: 1px solid {RULE}; border-radius: 6px; padding: 1rem 1.1rem; height: 100%;}}
  .step .n {{font-size: .75rem; color: {MUTED}; letter-spacing: .08em; text-transform: uppercase;}}
  .step .t {{font-weight: 600; margin: .25rem 0 .4rem 0;}}
  .step .d {{font-size: .92rem; color: {INK_2}; line-height: 1.45;}}
  .step.hl {{border-color: {ACCENT}; box-shadow: inset 0 3px 0 {ACCENT};}}
  .small {{font-size: .85rem; color: {MUTED};}}
  [data-testid="stMetricValue"] {{font-size: 1.6rem;}}
  .stTabs [data-baseweb="tab-list"] {{gap: 1.6rem; border-bottom: 1px solid {RULE};}}
  .stTabs [data-baseweb="tab"] {{padding-left: 0; padding-right: 0;}}
</style>
""",
    unsafe_allow_html=True,
)


def style(fig, height=360, legend=False):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=36, b=8),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family="Inter, -apple-system, Segoe UI, sans-serif", size=13, color=INK_2),
        title_font=dict(size=14, color=INK),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(bgcolor="white", bordercolor=RULE, font_color=INK),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=RULE, zeroline=False, ticks="")
    fig.update_yaxes(gridcolor=GRID, linecolor=RULE, zeroline=False, ticks="")
    return fig


def show(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


def tile(value, label):
    st.markdown(f'<div class="tile"><div class="v">{value}</div><div class="l">{label}</div></div>',
                unsafe_allow_html=True)


def takeaway(text):
    st.markdown(f'<div class="takeaway">{text}</div>', unsafe_allow_html=True)


def step(n, title, body, highlight=False):
    st.markdown(
        f'<div class="step{" hl" if highlight else ""}"><div class="n">{n}</div>'
        f'<div class="t">{title}</div><div class="d">{body}</div></div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def _version():
    """Fingerprint of the analysis code + data so cached results refresh after any change."""
    h = hashlib.md5()
    for f in [Path(A.__file__), A.DATA / "segments.csv.gz", A.DATA / "peer_groups.csv"]:
        h.update(f.read_bytes())
    return h.hexdigest()


VERSION = _version()


@st.cache_data(show_spinner="Loading 122K trip segments…")
def get_data(version):
    seg = A.load_segments()
    groups = A.load_groups()
    return seg, groups, A.attach_groups(seg, groups)


@st.cache_data
def get_accuracy(_seg, version):
    return A.benchmark_accuracy(_seg)


@st.cache_data
def get_spread(_seg, version):
    return A.spread_comparison(_seg)


seg, groups, seg_g = get_data(VERSION)
acc = get_accuracy(seg, VERSION)
spread = get_spread(seg, VERSION)
roll = A.route_rollup()
drivers_50 = A.driver_index(seg_g, 50)
P = A.PROJECT
share_unmatched = P["phase3_segments"] / P["total_segments"]
share_within = (drivers_50["status"] == "Within ±10% of benchmark").mean()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<div class="eyebrow">Operations analytics · Case study</div>', unsafe_allow_html=True)
st.title("Fair Time Benchmarks for Unmatched Routes")
st.markdown(
    f'<div class="lede">A U.S. bulk tank-truck carrier wanted to judge driver performance against '
    f'<b>what a trip should take</b>, not just what drivers were paid. '
    f'{share_unmatched:.0%} of driving segments had never been driven the same way twice, so nothing existed to compare them to. '
    f'I grouped those segments into {P["peer_groups"]} peer groups. That gave every segment a fair benchmark, '
    f'and the benchmarks run inside the carrier\'s SQL database.</div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="meta">Oklahoma State University industry capstone, spring 2025 · team of 4 · '
    f'<b>My role:</b> contributed across all phases and led Phase 3, the segment clustering · '
    f'<a href="{PORTFOLIO}">Portfolio</a> · <a href="{REPO}">Code</a></div>',
    unsafe_allow_html=True,
)
st.write("")

tabs = st.tabs(["Summary", "How it works", "Peer groups", "Trip benchmark", "Driver view", "Method & limits"])

# ===========================================================================
# 1. SUMMARY
# ===========================================================================
with tabs[0]:
    c = st.columns(4, gap="large")
    with c[0]:
        tile(f"{share_unmatched:.0%}", f"of {P['total_segments']:,} driving segments had <b>no historical match</b>. "
                                       "Phase 3 brought them into the benchmark.")
    with c[1]:
        tile(f"−{acc['error_reduction']:.0%}", f"benchmark error vs. one fleet-wide average "
                                               f"({acc['mae_fleet']:.0f} → {acc['mae_group']:.0f} min, hold-out test)")
    with c[2]:
        tile(f"{roll['gap_pct']:+.1%}", f"gap to Google Maps on a 3-city test trip "
                                        f"({roll['drive']} vs. {roll['google']} driving minutes)")
    with c[3]:
        tile(f"{share_within:.0%}", f"of {len(drivers_50)} drivers run within ±10% of their peer benchmark. "
                                    "Coaching can focus on the rest.")

    st.write("")
    st.subheader("Key takeaways")
    takeaway(
        "<b>1 · The real gap was coverage, not modeling.</b> Exact and near-exact route matching handled "
        f"{1 - share_unmatched:.0%} of segments. The remaining {P['phase3_segments'] // 1000}K were one-off "
        "combinations of distance, region and time of day. A lookup table can never benchmark them."
    )
    takeaway(
        "<b>2 · Peer groups make the comparison fair.</b> Each unmatched segment is compared with "
        f"segments of similar distance, speed, timing and geography. The typical miss falls from "
        f"<b>{acc['mae_fleet']:.0f} to {acc['mae_group']:.0f} minutes</b>. Expected-time spread drops from "
        f"±{spread.spread_min[0]:.0f} to ±{spread.spread_min[1]:.0f} min, close to the ±{spread.spread_min[2]:.0f} min "
        "of an exact route match."
    )
    takeaway(
        f"<b>3 · The benchmarks hold up end to end.</b> On a Tulsa → Denison → Austin trip, the summed "
        f"driving benchmark of {roll['drive']} min landed within {abs(roll['gap_pct']):.1%} of Google Maps. "
        f"The full {roll['total']}-minute trip benchmark also includes load and unload time."
    )
    takeaway(
        f"<b>4 · Most drivers are on pace.</b> {share_within:.0%} sit within ±10% of their peer benchmark. "
        f"That narrows performance conversations to {(~drivers_50['status'].str.startswith('Within')).sum()} drivers, "
        "where a fleet-wide average would flag anyone who happens to run long routes."
    )

    st.write("")
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.subheader("Where Phase 3 fits")
        matched = P["total_segments"] - P["phase3_segments"]
        fig = go.Figure()
        fig.add_bar(y=["Segments"], x=[matched], orientation="h", marker_color="#cfcdc6",
                    name="Matched to a known route (Phases 1–2)",
                    hovertemplate="Matched to one of 6,733 route labels: %{x:,}<extra></extra>")
        fig.add_bar(y=["Segments"], x=[P["phase3_segments"]], orientation="h", marker_color=ACCENT,
                    name="No match → 35 peer groups (Phase 3)",
                    hovertemplate="Unmatched, benchmarked via peer group: %{x:,}<extra></extra>")
        fig.update_layout(barmode="stack", legend_traceorder="normal")
        fig.add_annotation(x=matched / 2, y=0, text=f"{matched / 1000:.0f}K matched", showarrow=False,
                           font=dict(color=INK))
        fig.add_annotation(x=matched + P["phase3_segments"] / 2, y=0, text=f"{P['phase3_segments'] / 1000:.0f}K → peer groups",
                           showarrow=False, font=dict(color="white"))
        fig.update_yaxes(visible=False)
        fig.update_xaxes(title=None, tickformat="~s")
        show(style(fig, 190, legend=True))
    with right:
        st.subheader("Recommendations")
        st.markdown(
            "1. **Publish a benchmark table** by running the three stored procedures over the full trip history. "
            "Dispatch and payroll can then look up an expected time for any lane.\n"
            "2. **Benchmark new lanes on day one.** Fall back to the peer-group median whenever a route "
            "has fewer than 10 historical runs.\n"
            "3. **Ground driver pay in expected time.** Pair the pace index with miles and loads so that pay "
            "rewards efficiency, not just the lanes a driver happens to be assigned.\n"
            "4. **Next iteration:** add weekend and time-of-day filters to the load and unload "
            "procedures, and refresh the peer groups each quarter."
        )

# ===========================================================================
# 2. HOW IT WORKS
# ===========================================================================
with tabs[1]:
    st.subheader("From raw GPS logs to an expected time for every segment")
    st.markdown(
        '<p class="small">A <b>trip</b> breaks into a load event, one or more <b>driving segments</b> '
        "(stop to stop), and an unload event. Each part gets a benchmark, and the parts sum to the trip benchmark.</p>",
        unsafe_allow_html=True,
    )
    c = st.columns(3, gap="medium")
    with c[0]:
        step("Phase 1", "Identical segments",
             "Segments with the same start and end location are grouped under one route label, "
             "and their median time becomes the benchmark.")
    with c[1]:
        step("Phase 2", "Similar segments",
             "Near-identical segments are merged into existing labels. Together, Phases 1 and 2 "
             f"create {P['route_labels']:,} labels.")
    with c[2]:
        step("Phase 3 · my lead", "Peer-group clustering",
             f"The ~{P['phase3_segments'] // 1000}K segments with no match are clustered on <b>duration, "
             "average speed, distance, start time and location</b> into 35 peer groups using Fuzzy C-Means.",
             highlight=True)

    st.write("")
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.subheader("Why it works: tighter comparisons")
        sp = spread.copy()
        sp["color"] = ["#cfcdc6", ACCENT, "#8a8984"]
        fig = go.Figure(go.Bar(
            x=sp["spread_min"], y=sp["approach"], orientation="h",
            marker_color=sp["color"], text=[f"±{v:.0f} min" for v in sp["spread_min"]],
            textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: typical spread ±%{x:.0f} min<extra></extra>",
        ))
        fig.update_yaxes(autorange="reversed", title=None)
        fig.update_xaxes(title="Duration spread (std dev, min)", range=[0, 185])
        show(style(fig, 260))
        takeaway(
            f"Comparing a segment with its peer group cuts the noise by <b>{1 - sp.spread_min[1] / sp.spread_min[0]:.0%}</b> "
            "against a fleet-wide average. That gets within about 10 minutes of the precision of an exact route match, "
            "for segments that have no exact match."
        )
    with right:
        st.subheader("Why fuzzy clustering")
        st.markdown(
            "- **Real segments sit between types.** For example, a 70-mile early-morning run in east Texas could be "
            "short-haul or mid-range. Fuzzy C-Means gives each segment a *degree of membership* in every group "
            "instead of forcing a hard cut.\n"
            "- **The result is still easy to operate.** Each segment is assigned to the group where its membership "
            "is highest, and that group's median becomes its benchmark.\n"
            "- **35 groups balance precision and sample size.** More groups would tighten the spread but leave "
            "thin samples. Fewer groups would blur long haul into regional work.\n"
            "- **Validated with four metrics.** The fuzzy partition coefficient of "
            f"**{P['fpc']:.2f}** (1.0 = perfectly crisp) shows the groups are well separated."
        )
        q = pd.DataFrame({
            "Metric": ["Fuzzy partition coefficient", "Silhouette", "Calinski–Harabasz", "Davies–Bouldin"],
            "Score": [f"{P['fpc']:.3f}", f"{P['silhouette']:.3f}", f"{P['calinski_harabasz']:,.0f}", f"{P['davies_bouldin']:.2f}"],
            "Plain English": ["Segments belong clearly to one group", "Groups are distinct, with some natural overlap",
                              "Groups are far apart relative to their size", "Low overlap between groups"],
        })
        st.dataframe(q, hide_index=True)

    st.subheader("How the benchmark reaches operations")
    c = st.columns(3, gap="medium")
    with c[0]:
        step("Stored procedure", "Load", "Median load time for the same event type, commodity, location and time "
             "window, after outliers are removed by IQR.")
    with c[1]:
        step("Stored procedure", "Drive",
             "Chains segments from origin to destination with a shortest-path search (Dijkstra). "
             "Each segment uses its own route median when it has ≥10 historical runs, and its "
             "<b>peer-group median</b> otherwise.", highlight=True)
    with c[2]:
        step("Stored procedure", "Unload", "Median unload time for the same event type, commodity and "
             "location, with the same outlier rules.")

# ===========================================================================
# 3. PEER GROUPS
# ===========================================================================
with tabs[2]:
    st.subheader("35 peer groups, named the way a dispatcher would describe them")
    f1, f2, f3 = st.columns(3)
    sel_band = f1.multiselect("Distance band", A.BANDS, placeholder="All bands")
    sel_region = f2.multiselect("Region", sorted(groups["region"].unique()), placeholder="All regions")
    sel_timing = f3.multiselect("Timing", ["Weekday", "Weekend"], placeholder="Weekday and weekend")

    gview = groups.copy()
    if sel_band:
        gview = gview[gview["band"].isin(sel_band)]
    if sel_region:
        gview = gview[gview["region"].isin(sel_region)]
    if sel_timing:
        gview = gview[gview["timing"].isin(sel_timing)]

    if gview.empty:
        st.info("No peer groups match these filters.")
    else:
        pts = seg_g[seg_g["group"].isin(gview["group"])]
        pts = pts.sample(min(len(pts), 15000), random_state=1)
        pts = pts.assign(band=pts["band"].astype(str))
        map_fn = px.scatter_map if hasattr(px, "scatter_map") else px.scatter_mapbox
        kwargs = {} if hasattr(px, "scatter_map") else {"mapbox_style": "carto-positron"}
        fig = map_fn(
            pts, lat="lat", lon="lng", color="band",
            category_orders={"band": A.BANDS}, color_discrete_map=BAND_COLORS,
            hover_name="name",
            hover_data={"duration_min": True, "distance_mi": True, "lat": False, "lng": False, "band": False},
            zoom=3.3, center={"lat": 36.5, "lon": -95}, opacity=0.6, **kwargs,
        )
        if hasattr(px, "scatter_map"):
            fig.update_layout(map_style="carto-positron")
        fig.update_traces(marker=dict(size=6))
        show(style(fig, 440, legend=True))
        st.markdown('<p class="small">Segment start points, sample of up to 15,000. Color shows the distance band, '
                    "from light (yard and local moves) to dark (long haul).</p>", unsafe_allow_html=True)

        table = gview.sort_values(["band", "region"])[
            ["name", "segments", "median_min", "sd_min", "mean_mi", "mean_mph", "weekend_share"]
        ]
        st.dataframe(
            table, hide_index=True,
            column_config={
                "name": st.column_config.TextColumn("Peer group", width="large"),
                "segments": st.column_config.NumberColumn("Segments", format="%d"),
                "median_min": st.column_config.NumberColumn("Benchmark (median min)", format="%.0f"),
                "sd_min": st.column_config.NumberColumn("Spread (± min)", format="%.0f"),
                "mean_mi": st.column_config.NumberColumn("Avg miles", format="%.0f"),
                "mean_mph": st.column_config.NumberColumn("Avg mph", format="%.0f"),
                "weekend_share": st.column_config.ProgressColumn("Weekend share", format="percent",
                                                                 min_value=0, max_value=1),
            },
        )

        st.subheader("Inspect a group")
        pick = st.selectbox("Peer group", gview.sort_values("group")["name"], label_visibility="collapsed")
        row = gview[gview["name"] == pick].iloc[0]
        gseg = seg_g[seg_g["group"] == row["group"]]
        m = st.columns(4)
        m[0].metric("Benchmark", f"{row['median_min']:.0f} min")
        m[1].metric("Middle 50% of runs", f"{gseg['duration_min'].quantile(.25):.0f}–{gseg['duration_min'].quantile(.75):.0f} min")
        m[2].metric("Typical distance", f"{gseg['distance_mi'].median():.0f} mi")
        m[3].metric("Drivers", f"{gseg['driver'].nunique()}")
        clip = gseg["duration_min"].quantile(.99)
        fig = px.histogram(gseg[gseg["duration_min"] <= clip], x="duration_min", nbins=50,
                           color_discrete_sequence=["#86b6ef"])
        fig.add_vline(x=row["median_min"], line_color=INK, line_width=2,
                      annotation_text=f"Benchmark {row['median_min']:.0f} min", annotation_position="top right")
        fig.update_xaxes(title="Segment duration (minutes)")
        fig.update_yaxes(title="Segments")
        fig.update_traces(hovertemplate="%{x} min: %{y:,} segments<extra></extra>", marker_line_width=0)
        show(style(fig, 280))

# ===========================================================================
# 4. TRIP BENCHMARK
# ===========================================================================
with tabs[3]:
    st.subheader("Worked example: one tanker load, Tulsa → Denison → Austin")
    c = st.columns(3)
    c[0].metric("Trip benchmark", f"{roll['total']} min", help="Load + drive + stop + unload")
    c[1].metric("Driving benchmark", f"{roll['drive']} min")
    c[2].metric("vs. Google Maps (driving)", f"{roll['gap_pct']:+.1%}", f"{roll['drive'] - roll['google']:+d} min",
                delta_color="off")

    labels = [n for n, _, _ in A.ROUTE_DEMO] + ["Trip benchmark"]
    values = [m for _, m, _ in A.ROUTE_DEMO]
    fig = go.Figure(go.Waterfall(
        x=labels, y=values + [0], measure=["relative"] * len(values) + ["total"],
        text=[f"{v} min" for v in values] + [f"{roll['total']} min"], textposition="outside",
        connector=dict(line=dict(color=RULE, width=1)),
        increasing=dict(marker=dict(color="#86b6ef")), totals=dict(marker=dict(color=ACCENT)),
        hovertemplate="%{x}: %{y} min<extra></extra>",
    ))
    fig.update_yaxes(title="Cumulative minutes", range=[0, roll["total"] * 1.15])
    show(style(fig, 360))

    legs = pd.DataFrame({
        "Leg": list(A.GOOGLE_MAPS),
        "Benchmark": [dict((n, m) for n, m, _ in A.ROUTE_DEMO)[k] for k in A.GOOGLE_MAPS],
        "Google Maps": list(A.GOOGLE_MAPS.values()),
    })
    legs["Diff (min)"] = legs["Benchmark"] - legs["Google Maps"]
    legs["Leg"] = legs["Leg"].str.replace("Drive · ", "", regex=False)
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        st.dataframe(legs, hide_index=True)
    with right:
        takeaway(
            "The benchmark is built from <b>how this fleet actually drives</b>: loaded tankers with speed limits, "
            "fuel stops and real departure times. That is why individual legs differ from Google Maps by "
            "−9 and +20 minutes, while the full run lands within about 1%. Google Maps gives a car's "
            "best case. The benchmark gives a fair expectation for a truck driver."
        )

# ===========================================================================
# 5. DRIVER VIEW
# ===========================================================================
with tabs[4]:
    st.subheader("Pace index: each driver against their own peer groups")
    st.markdown(
        '<p class="small">Pace index = median of (actual segment time ÷ peer-group benchmark) across a driver\'s segments. '
        "1.00 means on benchmark and 1.10 means typically 10% slower than peers on comparable work. "
        "Driver IDs are anonymized.</p>",
        unsafe_allow_html=True,
    )
    min_n = st.slider("Minimum segments per driver", 10, 200, 50, 10)
    dv = A.driver_index(seg_g, min_n)
    n_out = (~dv["status"].str.startswith("Within")).sum()
    c = st.columns(3)
    c[0].metric("Drivers assessed", f"{len(dv)}")
    c[1].metric("Within ±10% of benchmark", f"{(1 - n_out / max(len(dv), 1)):.0%}")
    c[2].metric("Flagged for review", f"{n_out}")

    fig = px.histogram(dv, x="pace_index", nbins=60, color_discrete_sequence=["#86b6ef"])
    fig.add_vrect(x0=0.9, x1=1.1, fillcolor=ACCENT, opacity=0.07, line_width=0,
                  annotation_text="±10% band", annotation_position="top left")
    fig.add_vline(x=1.0, line_color=INK, line_width=1.5)
    fig.update_traces(marker_line_width=0, hovertemplate="Pace %{x:.2f}: %{y} drivers<extra></extra>")
    fig.update_xaxes(title="Pace index (1.00 = on benchmark)")
    fig.update_yaxes(title="Drivers")
    show(style(fig, 300))

    takeaway(
        "Most drivers cluster tightly around 1.00. Once route mix is controlled for, pace differences "
        "are small. The few drivers outside the band are where a conversation, or a closer look at their "
        "lanes, is worth the time."
    )
    flagged = dv[~dv["status"].str.startswith("Within")]
    if not flagged.empty:
        st.dataframe(
            flagged[["driver", "pace_index", "segments", "groups_driven", "status"]],
            hide_index=True,
            column_config={
                "driver": "Driver",
                "pace_index": st.column_config.NumberColumn("Pace index", format="%.2f"),
                "segments": "Segments",
                "groups_driven": "Peer groups driven",
                "status": "Flag",
            },
        )

# ===========================================================================
# 6. METHOD & LIMITS
# ===========================================================================
with tabs[5]:
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Method")
        st.markdown(
            f"- **Data:** {len(seg):,} unmatched driving segments from the carrier's trip logs "
            f"({seg['driver'].nunique()} drivers). About 122K have every feature populated.\n"
            "- **Features:** duration, average speed, odometer distance, start hour, start latitude and longitude. "
            "All features standardized.\n"
            "- **Model:** Fuzzy C-Means with c = 35. Each segment is assigned to the group where its membership is highest.\n"
            "- **Benchmark:** the peer-group median. Medians resist the long delays common in tank-truck work.\n"
            "- **Accuracy test:** random 80/20 split. Group medians are learned on 80% of segments and scored on "
            f"{acc['test_rows']:,} hold-out segments. {acc['within_30_group']:.0%} land within 30 min of their "
            f"benchmark, against {acc['within_30_fleet']:.0%} for a fleet-wide average.\n"
            "- **Deployment:** SQL stored procedures (load, drive, unload) whose outputs sum to a trip benchmark."
        )
        st.subheader("Stack")
        st.markdown("Python · pandas · scikit-learn · Fuzzy C-Means · NetworkX (Dijkstra) · SQL stored procedures · Plotly · Streamlit")
    with right:
        st.subheader("Limits and how to read the numbers")
        st.markdown(
            "- **Duration is a clustering input.** Group medians therefore describe historical segments well. "
            "For a brand-new lane, the drive procedure first chains known segments and uses peer groups only to fill gaps.\n"
            "- **The pace index is a screening tool, not a verdict.** It does not see weather, shipper delays or "
            "equipment issues. Use it to start a review, not to set pay on its own.\n"
            "- **Validated on one demonstration trip.** The Google Maps comparison covers a single route. A wider "
            "back-test across lanes is the natural next step.\n"
            f"- **Published data is a subset.** Only the Phase 3 segments appear here, with driver IDs anonymized. "
            f"Figures for the full {P['total_segments']:,} segments come from the project's final presentation."
        )
        with st.expander("Data dictionary"):
            st.markdown(
                "`duration_min` driving time between stops · `distance_mi` odometer miles · "
                "`avg_speed_mph` · `start_hour` · `is_weekend` · `lat`/`lng` start point · "
                "`group` peer group (0–34) · `driver` anonymized ID"
            )
        st.download_button("Download segment data (CSV)", seg.to_csv(index=False).encode(),
                           "trip_segments_phase3.csv", "text/csv")

st.write("")
st.markdown(f'<p class="small">Srikaran Anand · <a href="{PORTFOLIO}">Portfolio</a> · '
            f'<a href="{REPO}">GitHub</a></p>', unsafe_allow_html=True)
