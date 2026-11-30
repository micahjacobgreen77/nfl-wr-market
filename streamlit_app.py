"""
The NFL Wide Receiver Market Explosion (2011–2026)
An interactive data story built from the six analysis notebooks in this repo.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page setup & shared styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="NFL WR Market Explosion",
    page_icon="🏈",
    layout="wide",
)

DATA = Path(__file__).parent / "data"

# Categorical palette (fixed order, never cycled) + neutrals
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
GREEN, RED, GRAY, DARK = "#008a17", "#ec4647", "#9c9c9c", "#444444"
ERA_COLORS = {"Pre-explosion (2011–21)": BLUE, "Post-explosion (2022–26)": ORANGE}

CAP_2026 = 301.2
TOP_WR_2026 = 42.15


def style(fig, height=430):
    """Shared, recessive chart styling: white surface, light grid, one axis."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=60, b=10),
        font=dict(size=13),
        title_font=dict(size=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        hoverlabel=dict(bgcolor="white", font=dict(color="#191919"), bordercolor="#d0d0d0"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#d0d0d0")
    fig.update_yaxes(gridcolor="#eeeeee", zeroline=False)
    return fig


@st.cache_data
def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


contracts = load("wr_contracts_clean")
growth = load("growth_index")
tier_share = load("tier_cap_share")
rankings = load("contract_value_rankings")
buckets = load("production_buckets")
wr2 = load("wr2_to_wr1_outcomes")
age_pay = load("age_pay")
age_holdup = load("age_holdup")
prod_age = load("production_by_age")
teams = load("team_wr_spending_results")
tiers = load("spending_tiers")
champs = load("champion_spending")
comps = load("star_wr_comps")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🏈 The NFL Wide Receiver Market Explosion")
st.markdown(
    "#### WR pay outgrew the salary cap, especially in the middle of the market starting in 2022. "
    "This is when it happened, who drove it, and whether paying receivers actually wins."
)
st.caption(
    "Data: nflverse (contracts from OverTheCap), 2011–2026 · Built with Python, SQL (DuckDB), Plotly & Streamlit · "
    "[Code & notebooks on GitHub](https://github.com/micahjacobgreen77/nfl-wr-market)"
)

tabs = st.tabs([
    "① The hook",
    "② The market shift",
    "③ Production vs. pay",
    "④ WR2 → WR1 & age",
    "⑤ Does it win?",
    "⑥ Epilogue: Jeremiah Smith",
])

# ---------------------------------------------------------------------------
# ① The hook — Emmanuel Sanders & the Era Translator
# ---------------------------------------------------------------------------
with tabs[0]:
    st.subheader("It started with Emmanuel Sanders")
    st.markdown(
        "In 2016, coming off back-to-back 1,000-yard seasons and a Super Bowl 50 title, Sanders signed a "
        "**3-year, $33M** extension with Denver: **$11M a year**. Today the top receiver makes **$42.15M**. "
        "How much of that gap is just the salary cap growing, and how much is the market changing?"
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sanders' 2016 APY", "$11.0M")
    c2.metric("Share of the 2016 cap", "7.08%")
    c3.metric("Same share of the 2026 cap", "$21.3M")
    c4.metric("Top WR deal in 2026", "$42.15M", help="Jaxon Smith-Njigba, Seahawks")

    st.divider()
    st.subheader("Era Translator: what's any WR contract worth today?")
    st.markdown(
        "Pick any veteran WR contract since 2011. **Cap-adjusted** keeps its share of the salary cap. "
        "**Market-adjusted** keeps its share of the top WR salary at the time, so it also accounts for how the WR market itself moved."
    )

    pool = contracts[contracts["in_study_window"] & (contracts["cap_pct"] >= 1)].copy()
    pool["label"] = pool["player"] + " · " + pool["year_signed"].astype(str) + " · " + pool["team"]
    pool = pool.sort_values(["player", "year_signed"])
    labels = pool["label"].tolist()
    default = next((i for i, l in enumerate(labels) if l.startswith("Emmanuel Sanders · 2016")), 0)
    choice = st.selectbox("Contract", labels, index=default)
    row = pool[pool["label"] == choice].iloc[0]

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Original APY", f"${row['apy']:.2f}M")
    k2.metric("Share of cap", f"{row['cap_pct']:.2f}%")
    k3.metric("2026 cap-adjusted", f"${row['apy_2026_cap_adj']:.1f}M")
    k4.metric("2026 market-adjusted", f"${row['apy_2026_market_adj']:.1f}M")
    k5.metric("Age at signing", "—" if pd.isna(row["age_at_signing"]) else f"{int(row['age_at_signing'])}")
    k6.metric("Prior-season yards", "—" if pd.isna(row["prior_receiving_yards"]) else f"{row['prior_receiving_yards']:,.0f}")

# ---------------------------------------------------------------------------
# ② The market shift — Growth Index
# ---------------------------------------------------------------------------
with tabs[1]:
    st.subheader("Every tier of the WR market grew faster than the salary cap")
    m1, m2, m3 = st.columns(3)
    m1.metric("Salary cap growth, 2015→2026", "2.1×")
    m2.metric("Top WR pay growth", "2.6×")
    m3.metric("Mid-tier WR pay growth (ranks 11–30)", "3.3×")

    names = {"salary_cap": "Salary cap", "wr1": "WR1 (highest paid)", "top_5": "Top 5 avg",
             "top_10": "Top 10 avg", "mid_tier_11_30": "Mid-tier (ranks 11–30)"}
    g = growth.rename(columns=names).melt(id_vars="season", var_name="series", value_name="index")
    colors = {"Salary cap": DARK, "WR1 (highest paid)": BLUE, "Top 5 avg": AQUA,
              "Top 10 avg": YELLOW, "Mid-tier (ranks 11–30)": ORANGE}
    fig = px.line(g, x="season", y="index", color="series", markers=True, color_discrete_map=colors,
                  title="Growth since 2015 (2015 = 100)",
                  labels={"season": "Season", "index": "Growth index"})
    fig.update_traces(line=dict(width=2), marker=dict(size=7))
    fig.update_traces(selector=dict(name="Salary cap"), line=dict(dash="dash", width=3))
    fig.add_vline(x=2022, line_dash="dot", line_color=GRAY)
    fig.add_annotation(x=2022, y=325, text="2022: Kirk starts the $20M+ wave", showarrow=False,
                       xanchor="right", font=dict(color="#666"))
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(style(fig, 470), width="stretch")
    st.caption("Index starts in 2015 because contract records are incomplete before then. "
               "Each tier is built from every WR contract in effect that season.")

    st.markdown("##### It happened in two waves")
    w1, w2 = st.columns(2)
    w1.info("**2019–20: the top resets.** Julio Jones and DeAndre Hopkins push the highest-paid WR "
            "from about 10% to about 14% of the cap.")
    w2.warning("**2022: the domino effect.** On March 14, Jacksonville gives Christian Kirk, Arizona's "
               "No. 2 receiver, $18M a year. Within weeks, eight receivers sign $20M+ deals, and mid-tier "
               "cap share jumps from 6.7% to 8.0%.")

    ts = tier_share.rename(columns=names).melt(id_vars="season", var_name="tier", value_name="pct")
    fig2 = px.line(ts, x="season", y="pct", color="tier", markers=True, color_discrete_map=colors,
                   title="Average APY as % of the salary cap, by tier",
                   labels={"season": "Season", "pct": "% of salary cap"})
    fig2.update_traces(line=dict(width=2), marker=dict(size=7))
    fig2.add_vline(x=2022, line_dash="dot", line_color=GRAY)
    fig2.update_layout(hovermode="x unified")
    st.plotly_chart(style(fig2), width="stretch")

    with st.expander("Show the data"):
        st.dataframe(growth.round(1), width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
# ③ Production vs. pay
# ---------------------------------------------------------------------------
with tabs[2]:
    st.subheader("The same production costs more since 2022")
    p1, p2, p3 = st.columns(3)
    p1.metric("Post-2022 premium for identical production", "+1.26% of cap", help="From the regression model in Notebook 3")
    p2.metric("In 2026 dollars", "≈ $3.8M / year")
    p3.metric("Model fit (R²)", "0.73")

    df = rankings.copy()
    df["best_yards"] = df[["yards_last", "yards_2_ago"]].max(axis=1)

    f1, f2 = st.columns(2)
    yr = f1.slider("Signing year", 2011, 2026, (2011, 2026))
    min_yds = f2.slider("Minimum receiving yards (best of the 2 seasons before signing)", 300, 1500, 300, step=50)
    view = df[df["year_signed"].between(*yr) & (df["best_yards"] >= min_yds)]

    fig = px.scatter(
        view, x="best_yards", y="cap_pct", color="era", color_discrete_map=ERA_COLORS,
        hover_name="player",
        hover_data={"team": True, "year_signed": True, "apy": ":.2f", "expected_cap_pct": ":.2f",
                    "gap_2026_dollars_m": ":.1f", "era": False, "best_yards": ":,.0f", "cap_pct": ":.2f"},
        trendline="ols",
        title=f"Production vs. cap share ({len(view)} multi-year contracts)",
        labels={"best_yards": "Receiving yards (best of 2 seasons before signing)", "cap_pct": "APY as % of cap",
                "gap_2026_dollars_m": "Over/under expected ($M, 2026)", "expected_cap_pct": "Expected cap %"},
    )
    fig.update_traces(marker=dict(size=9, opacity=0.75, line=dict(width=1, color="white")), selector=dict(mode="markers"))
    st.plotly_chart(style(fig, 480), width="stretch")
    st.caption("If the orange (post-2022) trendline sits above the blue one, the same yards cost more now.")

    fig_b = px.bar(buckets, x="production_bucket", y="avg_cap_pct", color="era", barmode="group",
                   color_discrete_map=ERA_COLORS, text="avg_cap_pct", hover_data={"contracts": True},
                   title="Average cap share for the same production",
                   labels={"production_bucket": "Receiving yards", "avg_cap_pct": "Avg % of cap"})
    fig_b.update_traces(texttemplate="%{text:.1f}%", textposition="outside", marker_line_color="white", marker_line_width=2)
    st.plotly_chart(style(fig_b, 400), width="stretch")

    st.markdown("##### Biggest bargains and overpays")
    st.caption("Gap = actual pay minus what the model expected from production, age and era, in 2026 dollars per year.")
    cols = ["player", "team", "year_signed", "apy", "cap_pct", "expected_cap_pct", "gap_2026_dollars_m", "best_yards", "age_at_signing"]
    nice = {"player": "Player", "team": "Team", "year_signed": "Year", "apy": "APY ($M)", "cap_pct": "Cap %",
            "expected_cap_pct": "Expected cap %", "gap_2026_dollars_m": "Gap ($M, 2026)",
            "best_yards": "Best yards", "age_at_signing": "Age"}
    b, o = st.columns(2)
    b.markdown("**🟢 Bargains:** paid less than production suggested")
    b.dataframe(df.nsmallest(10, "gap_2026_dollars_m")[cols].rename(columns=nice), hide_index=True, width="stretch")
    o.markdown("**🔴 Overpays:** paid more than production suggested")
    o.dataframe(df.nlargest(10, "gap_2026_dollars_m")[cols].rename(columns=nice), hide_index=True, width="stretch")
    st.caption("Top-end \"overpays\" like Fitzgerald, Hill and Hopkins mostly reflect a star premium a simple model can't capture.")

    st.markdown("##### Case studies")
    cs = df[((df["player"] == "Emmanuel Sanders") & (df["year_signed"] == 2016)) |
            ((df["player"] == "Christian Kirk") & (df["year_signed"] == 2022))]
    a1, a2 = st.columns(2)
    for col, (_, r) in zip([a1, a2], cs.sort_values("year_signed").iterrows()):
        verdict = "under" if r["gap_2026_dollars_m"] < 0 else "over"
        col.metric(f"{r['player']} ({r['year_signed']})", f"${abs(r['gap_2026_dollars_m']):.1f}M/yr {verdict} value",
                   help=f"Percentile {r['residual_percentile']:.0f} (0 = biggest bargain, 100 = biggest overpay)")

# ---------------------------------------------------------------------------
# ④ WR2 → WR1 & the age curve
# ---------------------------------------------------------------------------
with tabs[3]:
    st.subheader("Paying a WR2 like a WR1 rarely creates a WR1")
    s = (wr2.assign(became=lambda d: d["rank_after"] == 1)
            .groupby("role_before")
            .agg(contracts=("player", "size"), became_wr1=("became", "mean"),
                 share_before=("share_before", "mean"), share_after=("share_after", "mean"))
            .reset_index())
    was1 = s[s["role_before"] == "Was WR1"].iloc[0]
    was2 = s[s["role_before"] == "Was WR2 or lower"].iloc[0]
    r1, r2, r3 = st.columns(3)
    r1.metric("WR1-money contracts, 2011–2025", f"{len(wr2)}")
    r2.metric("Former WR1s who stayed the top target", f"{was1['became_wr1']:.0%}")
    r3.metric("Former WR2s who became the top target", f"{was2['became_wr1']:.0%}")
    st.caption("\"WR1 money\" = at least 50% of the top WR salary at the time. Role = rank in targets per game on his team "
               "over the 2 seasons before signing. \"Became WR1\" = most targets among his team's WRs in the first season of the deal.")

    fig = px.scatter(
        wr2, x="share_before", y="share_after", color="role_before", symbol="move",
        color_discrete_map={"Was WR1": BLUE, "Was WR2 or lower": ORANGE},
        hover_name="player", hover_data={"year_signed": True, "team_before": True, "team_after": True,
                                         "apy": ":.2f", "yards_before": True, "yards_after": True,
                                         "role_before": False, "move": False},
        title="Target share before vs. after signing",
        labels={"share_before": "Target share, season before", "share_after": "Target share, first season of deal",
                "role_before": "Role before", "move": ""},
    )
    fig.add_shape(type="line", x0=0.05, y0=0.05, x1=0.35, y1=0.35, line=dict(dash="dash", color=GRAY))
    fig.update_traces(marker=dict(size=10, line=dict(width=1, color="white")))
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(style(fig, 470), width="stretch")
    st.caption("Dots above the dashed line got a bigger role after signing. Christian Kirk (2022): 18% → 23% and Jacksonville's WR1, the gamble that worked.")

    with st.expander("Every former WR2 who got WR1 money"):
        t = wr2[wr2["role_before"] == "Was WR2 or lower"].copy()
        t["Became WR1?"] = (t["rank_after"] == 1).map({True: "Yes", False: "No"})
        st.dataframe(t[["player", "year_signed", "team_before", "team_after", "apy", "yards_before", "yards_after", "Became WR1?"]]
                     .sort_values("year_signed"), hide_index=True, width="stretch")

    st.divider()
    st.subheader("The age curve: shorter, more guaranteed deals, and teams pay for youth")
    metric = st.radio("Show", ["Avg % of cap", "Avg contract length (years)", "Avg guaranteed % of value"], horizontal=True)
    col = {"Avg % of cap": "avg_cap_pct", "Avg contract length (years)": "avg_years",
           "Avg guaranteed % of value": "avg_guaranteed_pct"}[metric]
    fig = px.bar(age_pay, x="age_group", y=col, color="era", barmode="group", color_discrete_map=ERA_COLORS,
                 text=col, hover_data={"contracts": True}, title=f"{metric} by age at signing",
                 labels={"age_group": "Age at signing", col: metric})
    fig.update_traces(textposition="outside", marker_line_color="white", marker_line_width=2)
    st.plotly_chart(style(fig, 400), width="stretch")

    h1, h2 = st.columns(2)
    fig = px.bar(age_holdup, x="age_group", y="pct_of_best_kept", text="pct_of_best_kept",
                 color_discrete_sequence=[BLUE], title="Share of pre-signing yards kept in year 1 of the deal",
                 labels={"age_group": "Age at signing", "pct_of_best_kept": "% of best pre-signing yards"})
    fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
    h1.plotly_chart(style(fig, 360), width="stretch")
    fig = px.line(prod_age, x="age", y="yards_per_game", markers=True, color_discrete_sequence=[BLUE],
                  hover_data={"player_seasons": True}, title="Yards per game by age (regular contributors)",
                  labels={"age": "Age", "yards_per_game": "Yards per game"})
    h2.plotly_chart(style(fig, 360), width="stretch")
    st.caption("Receivers signed at 30+ keep the least of their production. The right-hand chart looks flat at older ages "
               "because of survivorship bias: only the best receivers are still playing in their 30s.")

# ---------------------------------------------------------------------------
# ⑤ Does it win?
# ---------------------------------------------------------------------------
with tabs[4]:
    st.subheader("Spending on receivers doesn't win games")
    corr = teams["wr_pct"].corr(teams["win_pct"])
    d1, d2, d3 = st.columns(3)
    d1.metric("Team-seasons analyzed (2015–2025)", f"{len(teams)}")
    d2.metric("Correlation: WR spending vs. win %", f"{corr:.2f}")
    d3.metric("Champions ranked 11th+ in WR spending", "9 of 11")

    t = teams.copy()
    t["result"] = t["made_playoffs"].map({1: "Made playoffs", 0: "Missed playoffs"})
    t.loc[t["won_super_bowl"] == 1, "result"] = "Won Super Bowl"
    fig = px.scatter(
        t, x="wr_pct", y="win_pct", color="result",
        color_discrete_map={"Missed playoffs": "#c9c9c9", "Made playoffs": BLUE, "Won Super Bowl": ORANGE},
        category_orders={"result": ["Won Super Bowl", "Made playoffs", "Missed playoffs"]},
        hover_name="team", hover_data={"season": True, "wr_pct": ":.1f", "qb_pct": ":.1f", "result": False},
        title="WR spending vs. regular-season win % (each dot = one team-season)",
        labels={"wr_pct": "WR room cap hits as % of cap", "win_pct": "Win %", "qb_pct": "QB % of cap"},
    )
    fig.update_traces(marker=dict(size=9, line=dict(width=1, color="white")))
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(style(fig, 470), width="stretch")

    e1, e2 = st.columns(2)
    fig = px.bar(tiers, x="spend_quartile", y="playoff_rate_pct", text="playoff_rate_pct",
                 color_discrete_sequence=[BLUE], hover_data={"wr_spend_range": True, "avg_win_pct": True, "super_bowls": True},
                 title="Playoff rate by WR spending quartile", labels={"spend_quartile": "Quartile (1 = lowest spending)",
                                                                       "playoff_rate_pct": "Made playoffs (%)"})
    fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
    fig.update_xaxes(dtick=1)
    e1.plotly_chart(style(fig, 380), width="stretch")

    cs = champs.copy()
    fig = go.Figure()
    fig.add_bar(x=cs["season"].astype(str) + " " + cs["team"], y=cs["wr_pct"], name="Champion",
                marker_color=ORANGE, marker_line_color="white", marker_line_width=2,
                customdata=cs["wr_spend_rank"], hovertemplate="%{x}: %{y:.1f}% (rank %{customdata} of 32)<extra></extra>")
    fig.add_scatter(x=cs["season"].astype(str) + " " + cs["team"], y=cs["league_avg_wr_pct"], name="League average",
                    mode="markers", marker=dict(color=DARK, size=10, symbol="line-ew-open", line=dict(width=3)))
    fig.update_layout(title="Super Bowl champions' WR spending (% of cap)", yaxis_title="% of cap")
    e2.plotly_chart(style(fig, 380), width="stretch")

    st.success("**The exception:** the 2015 Broncos ranked **2nd** in WR spending with Demaryius Thomas and "
               "**Emmanuel Sanders** and won Super Bowl 50, the season this project started from.")
    st.caption("Total WR room spending stayed near 10% of the cap from 2015–2023 and fell to ~8.8% in 2024–25: teams pay one star "
               "and fill the room with cheap players. Once QB spending is controlled for, WR spending isn't statistically significant (p = 0.15).")

# ---------------------------------------------------------------------------
# ⑥ Epilogue — Jeremiah Smith
# ---------------------------------------------------------------------------
with tabs[5]:
    st.subheader("The next market reset: Jeremiah Smith")
    st.markdown(
        "Ohio State's Jeremiah Smith (6'4\", 223 lbs) is a projected top-3 pick in the 2027 draft, with scouts comparing him to "
        "Calvin Johnson and Julio Jones. Rookie deals are fixed by draft slot, but the WR market keeps climbing. "
        "**If he's as good as advertised, how big a bargain is he?** *(A projection, not a prediction.)*"
    )
    j1, j2, j3, j4 = st.columns(4)
    j1.metric("College career", "3,875 yds · 42 TD", help="Through Nov. 14, 2026 (39 games)")
    j2.metric("2026 season", "1,317 yds · 15 TD", help="10 games, through Nov. 14, 2026")
    j3.metric("Honors", "All-American", help="Unanimous All-American (2025) · CFP national champion (2024) · 2026 Heisman favorite")
    j4.metric("Age at the 2027 draft", "21")

    st.markdown("##### Adjust the assumptions")
    slot_2026 = {1: 14.32, 2: 13.67, 3: 13.26, 4: 12.78, 5: 11.96}  # 2026 rookie APY by pick ($M)
    scenarios = {
        "Good WR1": comps["second_cap_pct"].median(),
        "Elite (Jefferson / Lamb / Chase)": comps["second_cap_pct"].nlargest(3).median(),
        "Best in the NFL (record share)": comps["second_cap_pct"].max(),
    }
    a, b, c = st.columns(3)
    pick = a.select_slider("Draft pick", options=[1, 2, 3, 4, 5], value=1)
    growth_rate = b.slider("Salary cap growth per year", 3.0, 12.0, 7.5, step=0.5, format="%.1f%%") / 100
    scen = c.selectbox("How good does he become?", list(scenarios), index=1)

    seasons = [2027, 2028, 2029, 2030]
    caps = {s: CAP_2026 * (1 + growth_rate) ** (s - 2026) for s in seasons}
    rookie_apy = slot_2026[pick] * caps[2027] / CAP_2026
    market = [scenarios[scen] / 100 * caps[s] for s in seasons]
    surplus = [m - rookie_apy for m in market]

    x1, x2, x3 = st.columns(3)
    x1.metric("Projected rookie APY", f"${rookie_apy:.1f}M", help=f"{rookie_apy / caps[2027] * 100:.2f}% of the projected 2027 cap")
    x2.metric("Market value (4 years)", f"${sum(market):.0f}M", help=f"{scenarios[scen]:.1f}% of the cap each season")
    x3.metric("Surplus value to his team", f"${sum(surplus):.0f}M", help=f"About ${sum(surplus) / 4:.0f}M per season")

    fig = go.Figure()
    fig.add_bar(x=seasons, y=[rookie_apy] * 4, name="What he's paid (rookie deal)", marker_color=BLUE,
                marker_line_color="white", marker_line_width=2, hovertemplate="%{x}: $%{y:.1f}M<extra></extra>")
    fig.add_bar(x=seasons, y=surplus, name="Surplus value", marker_color=AQUA,
                marker_line_color="white", marker_line_width=2, hovertemplate="%{x}: $%{y:.1f}M<extra></extra>")
    fig.update_layout(barmode="stack", legend_traceorder="normal",
                      title=f"Rookie pay vs. market value — {scen}, pick {pick}",
                      xaxis=dict(dtick=1, title="Season"), yaxis_title="$M per season")
    st.plotly_chart(style(fig, 420), width="stretch")

    st.markdown("##### What star receivers got once they were free")
    fig = go.Figure()
    for _, r in comps.iterrows():
        fig.add_scatter(x=[r["rookie_cap_pct"], r["second_cap_pct"]], y=[r["player"]] * 2, mode="lines",
                        line=dict(color="#d9d9d9", width=3), showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=comps["rookie_cap_pct"], y=comps["player"], mode="markers", name="Rookie deal",
                    marker=dict(size=11, color=BLUE, line=dict(width=2, color="white")),
                    hovertemplate="%{y}: %{x:.1f}% of cap<extra>Rookie deal</extra>")
    fig.add_scatter(x=comps["second_cap_pct"], y=comps["player"], mode="markers", name="Second contract",
                    marker=dict(size=11, color=ORANGE, line=dict(width=2, color="white")),
                    hovertemplate="%{y}: %{x:.1f}% of cap<extra>Second contract</extra>")
    fig.update_layout(title="Rookie deal vs. second contract (% of cap)", xaxis_title="% of salary cap",
                      yaxis=dict(autorange="reversed"))
    st.plotly_chart(style(fig, 430), width="stretch")

    st.markdown("##### Full circle")
    fc = pd.DataFrame([
        {"Contract": "Emmanuel Sanders · 2016 extension", "APY ($M)": 11.00, "% of cap": 7.08},
        {"Contract": "Jaxon Smith-Njigba · 2026 (top WR deal)", "APY ($M)": 42.15, "% of cap": 13.99},
        {"Contract": f"Jeremiah Smith · 2027 rookie deal, pick {pick} (projected)", "APY ($M)": round(rookie_apy, 2),
         "% of cap": round(rookie_apy / caps[2027] * 100, 2)},
    ])
    st.dataframe(fc, hide_index=True, width="stretch")
    st.markdown(
        "A generational receiver on a rookie deal would cost a **smaller share of the cap than Sanders' \"cheap\" 2016 extension**, "
        "the deal that started this project. The WR market explosion is exactly what makes him such a bargain."
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.markdown(
    "**Bottom line:** the WR market really did explode beyond cap growth, especially in the middle tier, "
    "but paying receivers isn't what wins. Full methods, SQL and limitations are in the "
    "[GitHub notebooks](https://github.com/micahjacobgreen77/nfl-wr-market)."
)
st.caption("Built by [micahjacobgreen77](https://github.com/micahjacobgreen77) · Data: nflverse / OverTheCap · Jeremiah Smith section is a projection based on stated assumptions.")
