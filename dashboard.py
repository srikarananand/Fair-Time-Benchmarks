"""
Fair Time Benchmarks for Unmatched Routes
Peer-group segmentation (Fuzzy C-Means) for a U.S. bulk tank-truck carrier.

Run locally:  streamlit run dashboard.py
"""
import hashlib
import html
from pathlib import Path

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

INK, INK_2, MUTED = "#1b1b1a", "#45443f", "#64635e"   # all >= 5.5:1 on white
GRID, RULE, PANEL, SURFACE = "#ecebe7", "#dcdad3", "#f6f5f2", "#ffffff"
ACCENT, ACCENT_LIGHT = "#1c5cab", "#86b6ef"
GOOD, WATCH = "#0b7a3b", "#b4540a"
BAND_COLORS = dict(zip(A.BANDS, ["#9ec5f4", "#6da7ec", "#3987e5", "#1c5cab", "#0d366b"]))
PORTFOLIO = "https://srikarananand.github.io/"
REPO = "https://github.com/srikarananand/Fair-Time-Benchmarks"
FONT = "Inter, -apple-system, 'Segoe UI', Roboto, sans-serif"

st.markdown(
    f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"], .stMarkdown, p, li, td, th, label {{font-family: {FONT};}}
  #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{display: none;}}
  header[data-testid="stHeader"] {{height: 0; background: transparent;}}
  .block-container {{max-width: 1200px; padding-top: 2.6rem; padding-bottom: 4rem;}}
  p, li {{font-size: 1rem; line-height: 1.6; color: {INK};}}
  li {{margin-bottom: .35rem;}}
  p.note {{font-size: .9rem; color: {MUTED};}}
  h1 {{font-size: 2.35rem !important; font-weight: 700 !important; letter-spacing: -0.02em; color: {INK};
       padding: 0 0 .35rem 0 !important;}}
  h3 {{font-size: 1.3rem !important; font-weight: 600 !important; color: {INK}; padding-top: .4rem !important;}}

  /* report header */
  .eyebrow {{font-size: .8rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: {ACCENT};}}
  .lede {{font-size: 1.1rem; color: {INK_2}; line-height: 1.6; max-width: 900px; margin: 0 0 1rem 0;}}
  .facts {{display: grid; grid-template-columns: repeat(5, auto); gap: .2rem 2.2rem; justify-content: start;
           border-top: 1px solid {RULE}; border-bottom: 1px solid {RULE}; padding: .75rem 0; margin-bottom: 1.1rem;}}
  .facts .k {{font-size: .72rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: {MUTED};}}
  .facts .v {{font-size: .95rem; color: {INK}; margin-top: .1rem;}}
  .facts a {{color: {ACCENT}; text-decoration: none; font-weight: 500;}}

  /* section label */
  .section {{font-size: .78rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: {MUTED};
             border-bottom: 1px solid {RULE}; padding-bottom: .4rem; margin: 1.8rem 0 .9rem 0;}}

  /* KPI cards */
  .kpi {{background: {SURFACE}; border: 1px solid {RULE}; border-radius: 8px; padding: 1.05rem 1.15rem 1rem 1.15rem;
         min-height: 215px; border-top: 3px solid {ACCENT};}}
  .kpi .k {{white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}}
  .kpi .k {{font-size: .74rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: {MUTED};}}
  .kpi .v {{font-size: 2.3rem; font-weight: 700; line-height: 1.1; margin: .45rem 0 .35rem 0; color: {INK};
            font-variant-numeric: tabular-nums;}}
  .kpi .d {{display: inline-block; font-size: .82rem; font-weight: 600; padding: .12rem .5rem; border-radius: 99px;}}
  .kpi .d.good {{background: #e6f4ec; color: {GOOD};}}
  .kpi .d.neutral {{background: #e8f0fb; color: {ACCENT};}}
  .kpi .c {{font-size: .9rem; color: {INK_2}; line-height: 1.45; margin-top: .55rem;}}

  /* executive summary rows */
  .finding {{display: grid; grid-template-columns: 2.2rem 1fr; gap: .2rem 1rem; padding: .85rem 0;
             border-bottom: 1px solid {GRID};}}
  .finding .n {{font-size: 1.05rem; font-weight: 700; color: {ACCENT};}}
  .finding .h {{font-size: 1.02rem; font-weight: 600; color: {INK};}}
  .finding .b {{grid-column: 2; font-size: .98rem; color: {INK_2}; line-height: 1.55;}}

  /* takeaway callout */
  .takeaway {{background: {PANEL}; border-left: 3px solid {ACCENT}; border-radius: 0 6px 6px 0;
              padding: .8rem 1rem; margin: .6rem 0 1.2rem 0; font-size: .98rem; line-height: 1.55; color: {INK};}}
  .takeaway .k {{display: block; font-size: .72rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase;
                 color: {ACCENT}; margin-bottom: .2rem;}}

  /* phase / procedure cards */
  .step {{border: 1px solid {RULE}; border-radius: 8px; padding: 1rem 1.1rem; height: 100%;}}
  .step .n {{font-size: .72rem; font-weight: 600; color: {MUTED}; letter-spacing: .08em; text-transform: uppercase;}}
  .step .t {{font-size: 1.05rem; font-weight: 600; margin: .3rem 0 .4rem 0; color: {INK};}}
  .step .d {{font-size: .95rem; color: {INK_2}; line-height: 1.5;}}
  .step.hl {{border-color: {ACCENT}; box-shadow: inset 0 3px 0 {ACCENT};}}
  .step.hl .n {{color: {ACCENT};}}

  /* report tables */
  table.rpt {{width: 100%; border-collapse: collapse; font-size: .93rem; margin: .3rem 0 1rem 0; border: none !important;
              font-variant-numeric: tabular-nums;}}
  table.rpt th, table.rpt td {{font-family: {FONT} !important; border-left: none !important; border-right: none !important;
              border-top: none !important; background: transparent !important; letter-spacing: normal;}}
  table.rpt tr:hover td {{background: {PANEL} !important;}}
  table.rpt th {{text-align: left; font-size: .72rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase;
                 color: {MUTED}; border-bottom: 1.5px solid {INK}; padding: .5rem .6rem; white-space: nowrap;}}
  table.rpt td {{padding: .5rem .6rem; border-bottom: 1px solid {GRID}; color: {INK}; vertical-align: top;}}
  table.rpt td.num, table.rpt th.num {{text-align: right; white-space: nowrap;}}
  table.rpt tr.total td {{font-weight: 600; border-top: 1.5px solid {INK} !important; border-bottom: none;}}
  .pill {{font-size: .8rem; font-weight: 600; padding: .1rem .5rem; border-radius: 99px; white-space: nowrap;}}
  .pill.slow {{background: #fbeee3; color: {WATCH};}}
  .pill.fast {{background: #e8f0fb; color: {ACCENT};}}

  .note {{font-size: .88rem; color: {MUTED}; line-height: 1.5; margin: .2rem 0 .8rem 0;}}
  [data-testid="stMetricLabel"] p {{font-size: .78rem !important; font-weight: 600; letter-spacing: .06em;
                                    text-transform: uppercase; color: {MUTED} !important;}}
  [data-testid="stMetricValue"] {{font-size: 1.75rem; font-weight: 700; color: {INK};}}
  [data-testid="stMetric"] {{border: 1px solid {RULE}; border-radius: 8px; padding: .7rem .9rem;}}
  .stTabs [data-baseweb="tab-list"] {{gap: 1.8rem; border-bottom: 1px solid {RULE};}}
  .stTabs [data-baseweb="tab"] {{padding: .6rem 0; }}
  .stTabs [data-baseweb="tab"] p {{font-size: 1rem; font-weight: 500;}}
  .foot {{font-size: .85rem; color: {MUTED}; border-top: 1px solid {RULE}; padding-top: .8rem; margin-top: 2.5rem;}}
  .foot a {{color: {ACCENT}; text-decoration: none;}}
  @media (max-width: 900px) {{ .facts {{grid-template-columns: repeat(2, auto);}} }}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def md(s):
    st.markdown(s, unsafe_allow_html=True)


def section(label):
    md(f'<div class="section">{label}</div>')


def kpi(label, value, badge, badge_kind, context):
    md(f'<div class="kpi"><div class="k">{label}</div><div class="v">{value}</div>'
       f'<span class="d {badge_kind}">{badge}</span><div class="c">{context}</div></div>')


def takeaway(text, label="Takeaway"):
    md(f'<div class="takeaway"><span class="k">{label}</span>{text}</div>')


def step(n, title, body, highlight=False):
    md(f'<div class="step{" hl" if highlight else ""}"><div class="n">{n}</div>'
       f'<div class="t">{title}</div><div class="d">{body}</div></div>')


def table(df, num=(), total_last=False, raw=()):
    """Render a DataFrame as a clean report table. `num` columns are right-aligned;
    `raw` columns contain trusted HTML and are not escaped."""
    head = "".join(f'<th class="{"num" if c in num else ""}">{html.escape(str(c))}</th>' for c in df.columns)
    rows = []
    for i, (_, r) in enumerate(df.iterrows()):
        cls = ' class="total"' if total_last and i == len(df) - 1 else ""
        cells = "".join(
            f'<td class="{"num" if c in num else ""}">{r[c] if c in raw else html.escape(str(r[c]))}</td>'
            for c in df.columns
        )
        rows.append(f"<tr{cls}>{cells}</tr>")
    md(f'<table class="rpt"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def style(fig, height=360, legend=False):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=40 if legend else 16, b=8),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family=FONT, size=14, color=INK_2),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None,
                    font=dict(size=13, color=INK), itemsizing="constant"),
        hoverlabel=dict(bgcolor="white", bordercolor=RULE, font=dict(color=INK, size=13, family=FONT)),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=RULE, zeroline=False, ticks="",
                     tickfont=dict(size=13, color=INK_2), title_font=dict(size=13, color=MUTED))
    fig.update_yaxes(gridcolor=GRID, linecolor=RULE, zeroline=False, ticks="",
                     tickfont=dict(size=13, color=INK_2), title_font=dict(size=13, color=MUTED))
    return fig


def show(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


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
n_within = int((drivers_50["status"] == "Within ±10% of benchmark").sum())
share_within = n_within / len(drivers_50)
n_flagged = len(drivers_50) - n_within

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
md('<div class="eyebrow">Operations analytics · KPI report · Oklahoma State University industry capstone</div>')
st.title("Fair Time Benchmarks for Unmatched Routes")
md(
    f'<p class="lede">How long <b>should</b> a trip take? A U.S. bulk tank-truck carrier needed that answer to judge '
    f'drivers on performance, not just pay. {share_unmatched:.0%} of driving segments had never been driven the '
    f'same way twice. I grouped them into {P["peer_groups"]} peer groups, which gave every segment a fair benchmark.</p>'
)
md(
    '<div class="facts">'
    '<div><div class="k">Client</div><div class="v">U.S. bulk tank-truck carrier</div></div>'
    '<div><div class="k">Engagement</div><div class="v">OSU industry capstone · team of 4</div></div>'
    '<div><div class="k">Period</div><div class="v">Spring 2025</div></div>'
    '<div><div class="k">My role</div><div class="v">All phases · led Phase 3 clustering</div></div>'
    f'<div><div class="k">Links</div><div class="v"><a href="{PORTFOLIO}">Portfolio</a> · '
    f'<a href="{REPO}">Code</a></div></div>'
    '</div>'
)

tabs = st.tabs(["Summary", "How it works", "Peer groups", "Trip benchmark", "Driver view", "Method & limits"])

# ===========================================================================
# 1. SUMMARY
# ===========================================================================
with tabs[0]:
    section("Headline KPIs")
    c = st.columns(4, gap="medium")
    with c[0]:
        kpi("Coverage added", f"{P['phase3_segments'] // 1000}K",
            f"{share_unmatched:.0%} of all segments", "neutral",
            f"Segments with no route match, out of {P['total_segments']:,}. Phase 3 benchmarks them all.")
    with c[1]:
        kpi("Benchmark error", f"{acc['mae_group']:.0f} min",
            f"▼ {acc['error_reduction']:.0%} vs. baseline", "good",
            f"Average miss on held-out segments. A single fleet-wide average misses by {acc['mae_fleet']:.0f} min.")
    with c[2]:
        kpi("Gap to Google Maps", f"{roll['gap_pct']:+.1%}",
            f"{roll['drive'] - roll['google']:+d} min on a 3-city trip", "good",
            f"Driving benchmark of {roll['drive']} min vs. Google's {roll['google']} min, Tulsa → Austin.")
    with c[3]:
        kpi("Drivers on pace", f"{share_within:.0%}",
            f"{n_within} of {len(drivers_50)} drivers", "neutral",
            f"Within ±10% of their peer benchmark. {n_flagged} drivers are flagged for review.")

    section("Executive summary")
    findings = [
        ("The real gap was coverage, not modeling.",
         f"Exact and near-exact route matching handled {1 - share_unmatched:.0%} of segments. The remaining "
         f"{P['phase3_segments'] // 1000}K were one-off combinations of distance, region and time of day, "
         "which a lookup table can never benchmark."),
        ("Peer groups make the comparison fair.",
         f"Each unmatched segment is compared with similar segments. The typical miss falls from {acc['mae_fleet']:.0f} "
         f"to {acc['mae_group']:.0f} minutes, and duration spread tightens from ±{spread.spread_min[0]:.0f} to "
         f"±{spread.spread_min[1]:.0f} min. That is close to the ±{spread.spread_min[2]:.0f} min of an exact route match."),
        ("The benchmarks hold up end to end.",
         f"On a Tulsa → Denison → Austin trip, the summed driving benchmark came within {abs(roll['gap_pct']):.1%} "
         f"of Google Maps. The full trip benchmark, with load and unload, is {roll['total']} minutes."),
        ("Most drivers are on pace.",
         f"{share_within:.0%} sit within ±10% of their peer benchmark, so performance conversations narrow to "
         f"{n_flagged} drivers. A fleet-wide average would instead flag anyone who runs long routes."),
    ]
    md("".join(f'<div class="finding"><div class="n">{i:02d}</div><div class="h">{h}</div>'
               f'<div class="b">{b}</div></div>' for i, (h, b) in enumerate(findings, 1)))

    left, right = st.columns([1.1, 1], gap="large")
    with left:
        section("Segment coverage")
        matched = P["total_segments"] - P["phase3_segments"]
        fig = go.Figure()
        fig.add_bar(y=[""], x=[matched], orientation="h", marker_color="#cfcdc6",
                    name="Matched to a known route (Phases 1–2)",
                    hovertemplate="Matched to one of 6,733 route labels: %{x:,}<extra></extra>")
        fig.add_bar(y=[""], x=[P["phase3_segments"]], orientation="h", marker_color=ACCENT,
                    name="No match → 35 peer groups (Phase 3)",
                    hovertemplate="Unmatched, benchmarked via peer group: %{x:,}<extra></extra>")
        fig.update_layout(barmode="stack", legend_traceorder="normal", bargap=0.15)
        fig.add_annotation(x=matched / 2, y=0, text=f"<b>{matched / 1000:.0f}K</b> matched ({1 - share_unmatched:.0%})",
                           showarrow=False, font=dict(color=INK, size=14))
        fig.add_annotation(x=matched + P["phase3_segments"] / 2, y=0,
                           text=f"<b>{P['phase3_segments'] / 1000:.0f}K</b> peer groups ({share_unmatched:.0%})",
                           showarrow=False, font=dict(color="white", size=14))
        fig.update_yaxes(visible=False)
        fig.update_xaxes(title="Driving segments", tickformat="~s")
        show(style(fig, 210, legend=True))
    with right:
        section("Recommendations")
        recs = pd.DataFrame({
            "#": ["1", "2", "3", "4"],
            "Action": [
                "<b>Publish a benchmark table.</b> Run the three procedures over the full history so dispatch and "
                "payroll can look up any lane.",
                "<b>Benchmark new lanes on day one.</b> Fall back to the peer-group median when a route has fewer "
                "than 10 runs.",
                "<b>Ground driver pay in expected time.</b> Pair the pace index with miles and loads.",
                "<b>Next iteration.</b> Add weekend and time-of-day filters to load and unload, and refresh the "
                "groups each quarter.",
            ],
        })
        table(recs, raw=("Action",))

# ===========================================================================
# 2. HOW IT WORKS
# ===========================================================================
with tabs[1]:
    section("From raw trip logs to an expected time for every segment")
    md('<p class="note">A <b>trip</b> breaks into a load event, one or more <b>driving segments</b> (stop to stop), '
       "and an unload event. Each part gets a benchmark, and the parts sum to the trip benchmark.</p>")
    c = st.columns(3, gap="medium")
    with c[0]:
        step("Phase 1", "Identical segments",
             "Segments with the same start and end location are grouped under one route label. "
             "The label's median time becomes the benchmark.")
    with c[1]:
        step("Phase 2", "Similar segments",
             f"Near-identical segments are merged into existing labels. Phases 1 and 2 together create "
             f"{P['route_labels']:,} labels.")
    with c[2]:
        step("Phase 3 · my lead", "Peer-group clustering",
             f"The ~{P['phase3_segments'] // 1000}K segments with no match are clustered on <b>duration, average "
             "speed, distance, start time and location</b> into 35 peer groups using Fuzzy C-Means.",
             highlight=True)

    left, right = st.columns([1, 1], gap="large")
    with left:
        section("Why it works: tighter comparisons")
        sp = spread.copy()
        fig = go.Figure(go.Bar(
            x=sp["spread_min"], y=sp["approach"], orientation="h",
            marker_color=["#cfcdc6", ACCENT, "#9a998f"],
            text=[f"±{v:.0f} min" for v in sp["spread_min"]],
            textposition="outside", cliponaxis=False, textfont=dict(size=14, color=INK),
            hovertemplate="%{y}: typical spread ±%{x:.0f} min<extra></extra>",
        ))
        fig.update_yaxes(autorange="reversed", title=None, tickfont=dict(size=14, color=INK))
        fig.update_xaxes(title="Duration spread (std dev, minutes)", range=[0, 185])
        show(style(fig, 250))
        takeaway(
            f"Comparing a segment with its peer group cuts the noise by <b>{1 - sp.spread_min[1] / sp.spread_min[0]:.0%}</b> "
            "against a fleet-wide average. That gets within about 10 minutes of the precision of an exact route match, "
            "for segments that have no exact match."
        )
    with right:
        section("Why fuzzy clustering")
        md(
            "<ul>"
            "<li><b>Real segments sit between types.</b> A 70-mile early-morning run could be short-haul or mid-range. "
            "Fuzzy C-Means gives each segment a <i>degree of membership</i> in every group instead of forcing a hard cut.</li>"
            "<li><b>The result is still easy to operate.</b> Each segment goes to the group where its membership is "
            "highest, and that group's median becomes its benchmark.</li>"
            "<li><b>35 groups balance precision and sample size.</b> More groups would leave thin samples. Fewer "
            "would blur long haul into regional work.</li>"
            "</ul>"
        )
        table(pd.DataFrame({
            "Validation metric": ["Fuzzy partition coefficient", "Silhouette", "Calinski–Harabasz", "Davies–Bouldin"],
            "Score": [f"{P['fpc']:.3f}", f"{P['silhouette']:.3f}", f"{P['calinski_harabasz']:,.0f}",
                      f"{P['davies_bouldin']:.2f}"],
            "What it means": ["Segments belong clearly to one group (1.0 = perfectly crisp)",
                              "Groups are distinct, with some natural overlap",
                              "Groups are far apart relative to their size",
                              "Low overlap between groups (lower is better)"],
        }), num=("Score",))

    section("How the benchmark reaches operations")
    c = st.columns(3, gap="medium")
    with c[0]:
        step("Stored procedure", "Load", "Median load time for the same event type, commodity, location and "
             "time window. Outliers are removed by IQR.")
    with c[1]:
        step("Stored procedure", "Drive",
             "Chains segments from origin to destination with a shortest-path search (Dijkstra). A segment uses its "
             "own route median when it has ≥10 runs, and its <b>peer-group median</b> otherwise.", highlight=True)
    with c[2]:
        step("Stored procedure", "Unload", "Median unload time for the same event type, commodity and location, "
             "with the same outlier rules.")

# ===========================================================================
# 3. PEER GROUPS
# ===========================================================================
with tabs[2]:
    section("35 peer groups, named the way a dispatcher would describe them")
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
        new_map = hasattr(px, "scatter_map")
        map_fn = px.scatter_map if new_map else px.scatter_mapbox
        fig = map_fn(
            pts, lat="lat", lon="lng", color="band",
            category_orders={"band": A.BANDS}, color_discrete_map=BAND_COLORS,
            hover_name="name",
            hover_data={"duration_min": True, "distance_mi": True, "lat": False, "lng": False, "band": False},
            labels={"duration_min": "Minutes", "distance_mi": "Miles"},
            zoom=3.3, center={"lat": 36.5, "lon": -95}, opacity=0.65,
            **({} if new_map else {"mapbox_style": "carto-positron"}),
        )
        if new_map:
            fig.update_layout(map_style="carto-positron")
        fig.update_traces(marker=dict(size=6))
        show(style(fig, 460, legend=True))
        md('<p class="note">Segment start points (sample of up to 15,000). Color shows the distance band, '
           "from light (yard and local moves) to dark (long haul).</p>")

        section(f"Peer group scorecard · {len(gview)} groups")
        t = gview.sort_values(["band", "region", "timing"])
        table(pd.DataFrame({
            "Peer group": t["name"],
            "Segments": t["segments"].map("{:,}".format),
            "Benchmark (min)": t["median_min"].map("{:.0f}".format),
            "Spread (± min)": t["sd_min"].map("{:.0f}".format),
            "Avg miles": t["mean_mi"].map("{:.0f}".format),
            "Avg mph": t["mean_mph"].map("{:.0f}".format),
            "Weekend share": t["weekend_share"].map("{:.0%}".format),
        }), num=("Segments", "Benchmark (min)", "Spread (± min)", "Avg miles", "Avg mph", "Weekend share"))

        section("Inspect a group")
        pick = st.selectbox("Peer group", gview.sort_values("group")["name"], label_visibility="collapsed")
        row = gview[gview["name"] == pick].iloc[0]
        gseg = seg_g[seg_g["group"] == row["group"]]
        m = st.columns(4)
        m[0].metric("Benchmark", f"{row['median_min']:.0f} min")
        m[1].metric("Middle 50% of runs",
                    f"{gseg['duration_min'].quantile(.25):.0f}–{gseg['duration_min'].quantile(.75):.0f} min")
        m[2].metric("Typical distance", f"{gseg['distance_mi'].median():.0f} mi")
        m[3].metric("Drivers", f"{gseg['driver'].nunique()}")
        clip = gseg["duration_min"].quantile(.99)
        fig = px.histogram(gseg[gseg["duration_min"] <= clip], x="duration_min", nbins=50,
                           color_discrete_sequence=[ACCENT_LIGHT])
        fig.add_vline(x=row["median_min"], line_color=INK, line_width=2,
                      annotation_text=f"<b>Benchmark {row['median_min']:.0f} min</b>",
                      annotation_position="top right", annotation_font=dict(size=13, color=INK))
        fig.update_xaxes(title="Segment duration (minutes)")
        fig.update_yaxes(title="Segments")
        fig.update_traces(hovertemplate="%{x} min: %{y:,} segments<extra></extra>", marker_line_width=0)
        show(style(fig, 300))

# ===========================================================================
# 4. TRIP BENCHMARK
# ===========================================================================
with tabs[3]:
    section("Worked example · one tanker load, Tulsa → Denison → Austin")
    c = st.columns(3)
    c[0].metric("Trip benchmark", f"{roll['total']} min", help="Load + drive + stop + unload")
    c[1].metric("Driving benchmark", f"{roll['drive']} min")
    c[2].metric("vs. Google Maps (driving)", f"{roll['gap_pct']:+.1%}", f"{roll['drive'] - roll['google']:+d} min",
                delta_color="off")

    labels = [n for n, _, _ in A.ROUTE_DEMO] + ["Trip benchmark"]
    values = [m for _, m, _ in A.ROUTE_DEMO]
    fig = go.Figure(go.Waterfall(
        x=labels, y=values + [0], measure=["relative"] * len(values) + ["total"],
        text=[f"{v} min" for v in values] + [f"<b>{roll['total']} min</b>"], textposition="outside",
        textfont=dict(size=14, color=INK),
        connector=dict(line=dict(color=RULE, width=1)),
        increasing=dict(marker=dict(color=ACCENT_LIGHT)), totals=dict(marker=dict(color=ACCENT)),
        hovertemplate="%{x}: %{y} min<extra></extra>",
    ))
    fig.update_yaxes(title="Cumulative minutes", range=[0, roll["total"] * 1.15])
    fig.update_xaxes(tickfont=dict(size=13, color=INK))
    show(style(fig, 380))

    left, right = st.columns([1.6, 1], gap="large")
    with left:
        section("Benchmark build-up")
        bench = dict((n, m) for n, m, _ in A.ROUTE_DEMO)
        rows = [{"Component": n, "Procedure": s.replace(" procedure", ""), "Minutes": f"{m}",
                 "Google Maps": f"{A.GOOGLE_MAPS[n]}" if n in A.GOOGLE_MAPS else "–",
                 "Difference": f"{m - A.GOOGLE_MAPS[n]:+d}" if n in A.GOOGLE_MAPS else "–"}
                for n, m, s in A.ROUTE_DEMO]
        rows.append({"Component": "Trip benchmark", "Procedure": "", "Minutes": f"{roll['total']}",
                     "Google Maps": "", "Difference": ""})
        table(pd.DataFrame(rows), num=("Minutes", "Google Maps", "Difference"), total_last=True)
    with right:
        section("Reading the result")
        takeaway(
            "The benchmark is built from <b>how this fleet actually drives</b>: loaded tankers, truck speed limits, "
            f"fuel stops and real departure times. Individual legs differ from Google Maps by −9 and +20 minutes, "
            f"but the full driving run lands within {abs(roll['gap_pct']):.1%} ({roll['drive']} vs. {roll['google']} min). "
            "Google Maps gives a car's best case. The benchmark gives a fair expectation for a truck driver."
        )

# ===========================================================================
# 5. DRIVER VIEW
# ===========================================================================
with tabs[4]:
    section("Pace index · each driver against their own peer groups")
    md('<p class="note">Pace index = median of (actual segment time ÷ peer-group benchmark) across a driver\'s '
       "segments. 1.00 means on benchmark, and 1.10 means typically 10% slower than peers on comparable work. "
       "Driver IDs are anonymized.</p>")
    min_n = st.slider("Minimum segments per driver", 10, 200, 50, 10)
    dv = A.driver_index(seg_g, min_n)
    n_out = int((~dv["status"].str.startswith("Within")).sum())
    c = st.columns(3)
    c[0].metric("Drivers assessed", f"{len(dv)}")
    c[1].metric("Within ±10% of benchmark", f"{(1 - n_out / max(len(dv), 1)):.0%}")
    c[2].metric("Flagged for review", f"{n_out}")

    fig = px.histogram(dv, x="pace_index", nbins=60, color_discrete_sequence=[ACCENT_LIGHT])
    fig.add_vrect(x0=0.9, x1=1.1, fillcolor=ACCENT, opacity=0.08, line_width=0,
                  annotation_text="<b>±10% band</b>", annotation_position="top left",
                  annotation_font=dict(size=13, color=ACCENT))
    fig.add_vline(x=1.0, line_color=INK, line_width=1.5)
    fig.update_traces(marker_line_width=0, hovertemplate="Pace %{x:.2f}: %{y} drivers<extra></extra>")
    fig.update_xaxes(title="Pace index (1.00 = on benchmark)")
    fig.update_yaxes(title="Drivers")
    show(style(fig, 320))

    takeaway(
        "Most drivers cluster tightly around 1.00. Once route mix is controlled for, pace differences are small. "
        "The few drivers outside the band are where a conversation, or a closer look at their lanes, is worth the time."
    )
    flagged = dv[~dv["status"].str.startswith("Within")]
    if not flagged.empty:
        section(f"Review list · {len(flagged)} drivers outside the ±10% band")
        pills = flagged["status"].map(lambda s: '<span class="pill slow">Slower than peers</span>'
                                      if "slower" in s else '<span class="pill fast">Faster than peers</span>')
        table(pd.DataFrame({
            "Driver": flagged["driver"],
            "Pace index": flagged["pace_index"].map("{:.2f}".format),
            "Segments": flagged["segments"].map("{:,}".format),
            "Peer groups driven": flagged["groups_driven"],
            "Flag": pills,
        }), num=("Pace index", "Segments", "Peer groups driven"), raw=("Flag",))

# ===========================================================================
# 6. METHOD & LIMITS
# ===========================================================================
with tabs[5]:
    left, right = st.columns(2, gap="large")
    with left:
        section("Method")
        table(pd.DataFrame({
            "Item": ["Data", "Features", "Model", "Benchmark", "Accuracy test", "Deployment"],
            "Detail": [
                f"{len(seg):,} unmatched driving segments ({seg['driver'].nunique()} drivers). "
                "About 122K have every feature populated.",
                "Duration, average speed, odometer distance, start hour, start latitude and longitude, all standardized.",
                "Fuzzy C-Means with c = 35. Each segment goes to the group where its membership is highest.",
                "Peer-group median. Medians resist the long delays common in tank-truck work.",
                f"Random 80/20 split, scored on {acc['test_rows']:,} hold-out segments. "
                f"{acc['within_30_group']:.0%} land within 30 min of their benchmark, vs. "
                f"{acc['within_30_fleet']:.0%} for a fleet-wide average.",
                "SQL stored procedures (load, drive, unload) whose outputs sum to a trip benchmark.",
            ],
        }))
        section("Stack")
        md("<p>Python · pandas · scikit-learn · Fuzzy C-Means · NetworkX (Dijkstra) · SQL stored procedures · "
           "Plotly · Streamlit</p>")
    with right:
        section("Limits and how to read the numbers")
        md(
            "<ul>"
            "<li><b>Duration is a clustering input.</b> Group medians therefore describe historical segments well. "
            "For a brand-new lane, the drive procedure chains known segments first and uses peer groups only to fill gaps.</li>"
            "<li><b>The pace index is a screening tool, not a verdict.</b> It doesn't see weather, shipper delays or "
            "equipment issues. Use it to start a review, not to set pay on its own.</li>"
            "<li><b>Validated on one demonstration trip.</b> The Google Maps comparison covers a single route. A "
            "multi-lane back-test is the natural next step.</li>"
            f"<li><b>Published data is a subset.</b> Only the Phase 3 segments appear here, with driver IDs "
            f"anonymized. Figures for the full {P['total_segments']:,} segments come from the project's final "
            "presentation.</li>"
            "</ul>"
        )
        section("Data")
        md('<p class="note"><code>duration_min</code> driving time between stops · <code>distance_mi</code> odometer '
           "miles · <code>avg_speed_mph</code> · <code>start_hour</code> · <code>is_weekend</code> · "
           "<code>lat</code>/<code>lng</code> start point · <code>group</code> peer group (0–34) · "
           "<code>driver</code> anonymized ID</p>")
        st.download_button("Download segment data (CSV)", seg.to_csv(index=False).encode(),
                           "trip_segments_phase3.csv", "text/csv")

md(f'<div class="foot">Srikaran Anand · <a href="{PORTFOLIO}">Portfolio</a> · <a href="{REPO}">GitHub</a> · '
   "Data anonymized; figures reproducible from <code>analysis.py</code>.</div>")
