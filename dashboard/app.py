"""Streamlit dashboard for the final project.

Run it locally from the repo root:
    streamlit run dashboard/app.py

It only reads files the pipeline already wrote (run_all.py), so it never touches
the licensed WRDS data:
    data/clean/event_panel.csv     one row = event x anchor x trading day (-10..+10)
    outputs/car_windows.csv        one row = event x anchor, with CARs over 3 windows
    outputs/car_summary.csv        mean CAR and t-test by sample x anchor x era x window
    outputs/magnitudes.csv         one row = event x anchor: dollar CAR, day 0 AR, spread
    outputs/announce_effective_gap.csv   one row = 2022+ addition: trading days between the day 0s
    outputs/fig_mean_car_by_era.png

The first four tabs are the Dec 1 pitch slides, with the speaker notes from pitch_notes.py.
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from pitch_notes import PITCH

ROOT = Path(__file__).resolve().parent.parent
PANEL = ROOT / "data" / "clean" / "event_panel.csv"
WINDOWS = ROOT / "outputs" / "car_windows.csv"
SUMMARY = ROOT / "outputs" / "car_summary.csv"
MAGNITUDES = ROOT / "outputs" / "magnitudes.csv"
GAPS = ROOT / "outputs" / "announce_effective_gap.csv"
FIGURE = ROOT / "outputs" / "fig_mean_car_by_era.png"
SLIDES_PDF = ROOT / "slides" / "Dream Team Dec 1 pitch.pdf"  # the Dec 1 deck, exported from PowerPoint
RECENT, HISTORY = "releases_2022on", "keydev_history"  # the two samples
EXAMPLE = "COIN_2025"  # the addition on the pitch slides

st.set_page_config(page_title="The Disappearing Index Effect", layout="wide")


@st.cache_data
def load():
    panel = pd.read_csv(PANEL)
    windows = pd.read_csv(WINDOWS)
    summary = pd.read_csv(SUMMARY)
    magnitudes = pd.read_csv(MAGNITUDES)
    gaps = pd.read_csv(GAPS, parse_dates=["announce_et", "announce_day0", "rebalance_day"])
    return panel, windows, summary, magnitudes, gaps


panel, windows, summary, magnitudes, gaps = load()


def row(anchor, era, window="CAR[0,+1]"):
    """One line of car_summary.csv (anchor and era pin down the sample)."""
    return summary.query("anchor == @anchor and era == @era and window == @window").iloc[0]


def show_notes(entry):
    """What each number on the slide means, then the speaker notes, from pitch_notes.py."""
    if entry["numbers"]:
        st.subheader("What the numbers mean")
        st.markdown("\n".join(f"- **{label}**: {meaning}" for label, meaning in entry["numbers"]))
    with st.expander("Speaker notes"):
        st.write(entry["notes"])


st.title("The Disappearing Index Effect")
st.caption("Dream Team, FIN 331, Fall 2026. Every number on this page is read from outputs/, "
           "which `python run_all.py` writes.")

pitch_tabs = [entry for entry in PITCH if entry["tab"] != "5 Live app"]  # slide 5 is this app
*pitch, intro, method, results, explore, slides_pdf = st.tabs(
    [entry["tab"] for entry in pitch_tabs] + ["Intro", "Methodology", "Results", "Explore", "Slides (PDF)"])
slide = dict(zip([entry["tab"] for entry in pitch_tabs], zip(pitch, pitch_tabs)))

# ---------------------------------------------------------------- Pitch 1: the question
tab, entry = slide["1 Question"]
with tab:
    st.header(entry["title"])
    c1, c2, c3 = st.columns(3)
    c1.markdown("**1986**  \nShleifer: stocks added to the S&P 500 jumped")
    c2.markdown("**2020s**  \nGreenwood & Sammon: the jump has mostly disappeared")
    c3.markdown("**Our test, 2022-2026**  \nIs it still there, and on which day?")
    st.subheader("Who would pay for the answer")
    c1, c2, c3 = st.columns(3)
    c1.markdown("**Index funds**  \nThey must buy at the close, so a price jump means their "
                "investors overpay")
    c2.markdown("**Hedge funds**  \nIs buying after the announcement and selling to index funds "
                "still profitable?")
    c3.markdown("**Companies**  \nDoes joining the S&P 500 still lift the stock?")
    show_notes(entry)

# ---------------------------------------------------------------- Pitch 2: two day 0s
tab, entry = slide["2 Two day 0s"]
with tab:
    st.header(entry["title"])
    example_gap = gaps.set_index("event_id").loc[EXAMPLE]
    example_car = windows.query("event_id == @EXAMPLE and anchor == 'announce'")["car_0_p1"].iloc[0]
    effective_date = pd.Timestamp(panel.query("event_id == @EXAMPLE")["effective_date"].iloc[0])
    st.subheader(f"Example: {EXAMPLE.replace('_', ', ')}")
    timeline = pd.DataFrame({
        "When": [example_gap["announce_et"].strftime("%a %b %d, %-I ") + example_gap["announce_et"].strftime("%p").lower() + " ET",
                 example_gap["announce_day0"].strftime("%a %b %d"),
                 example_gap["rebalance_day"].strftime("%a %b %d, 4 pm close"),
                 effective_date.strftime("%a %b %d")],
        "What happens": ["S&P release, after the 4 pm close",
                         f"Announcement day 0: CAR[0,+1] {example_car:+.0%}",
                         "Effective day 0: index funds buy at this close",
                         "Effective date: first day in the index"],
    })
    st.dataframe(timeline, hide_index=True)
    st.caption(f"{example_gap['gap_trading_days']} trading days between the two day 0s "
               "(outputs/announce_effective_gap.csv).")

    n_recent = windows.query("sample == @RECENT and anchor == 'announce'")["event_id"].nunique()
    n_history = windows.query("sample == @HISTORY")["event_id"].nunique()
    c1, c2 = st.columns(2)
    c1.metric("Additions since 2022, both day 0s", n_recent)
    c2.metric("Additions 2001-2021, effective day 0", n_history)

    gap_counts = gaps["gap_trading_days"].value_counts().rename_axis("gap").reset_index(name="additions")
    st.altair_chart(
        alt.Chart(gap_counts).mark_bar().encode(
            x=alt.X("gap:O", title="Trading days from announcement day 0 to effective day 0",
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("additions:Q", title=f"Additions (all {len(gaps)} since 2022)"),
            tooltip=["gap", "additions"]),
        width="stretch")
    show_notes(entry)

# ---------------------------------------------------------------- Pitch 3: results
tab, entry = slide["3 Results"]
with tab:
    st.header(entry["title"])
    headline = [("Announcement, since 2022", row("announce", "2022-2026")),
                ("Effective day, since 2022", row("effective", "2022-2026")),
                ("Effective day, 2001-07", row("effective", "2001-2007")),
                ("Effective day, 2015-21", row("effective", "2015-2021"))]
    for col, (label, r) in zip(st.columns(len(headline)), headline):
        col.metric(f"{label}, CAR[0,+1]", f"{r['mean']:+.2%}")
        col.caption(f"t = {r['t_stat']:.2f}, n = {r['n']}")

    c1, c2 = st.columns(2)
    path = (panel.query("sample == @RECENT")
            .groupby(["anchor", "event_day"], as_index=False)["car_to_date"].mean())
    c1.altair_chart(
        alt.Chart(path, title=f"Mean CAR, {n_recent} additions since 2022").mark_line(point=True).encode(
            x=alt.X("event_day:Q", title="Trading days from day 0"),
            y=alt.Y("car_to_date:Q", title="Mean cumulative abnormal return", axis=alt.Axis(format="%")),
            color=alt.Color("anchor:N", title="Day 0 is the"),
            tooltip=["anchor", "event_day", alt.Tooltip("car_to_date:Q", format="+.2%")]),
        width="stretch")
    by_era = summary.query("anchor == 'effective' and window == 'CAR[0,+1]'").sort_values("era")
    c2.altair_chart(
        alt.Chart(by_era, title="Effective CAR[0,+1] by era").mark_bar().encode(
            x=alt.X("era:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("mean:Q", title="Mean CAR[0,+1]", axis=alt.Axis(format="%")),
            tooltip=["era", "n", alt.Tooltip("mean:Q", format="+.2%"), alt.Tooltip("t_stat:Q", format=".2f")]),
        width="stretch")
    show_notes(entry)

# ---------------------------------------------------------------- Pitch 4: magnitudes
tab, entry = slide["4 Magnitudes"]
with tab:
    st.header(entry["title"])
    recent_dollars = magnitudes.query("sample == @RECENT and anchor == 'announce'")
    tradable = recent_dollars["car_day1_to_rebalance"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Per addition", f"${recent_dollars['dollar_car_0_p1_bn'].mean():.1f}B")
    c1.caption(f"market value x CAR[0,+1], median ${recent_dollars['dollar_car_0_p1_bn'].median():.1f}B")
    c2.metric("Day 0 abnormal return", f"{recent_dollars['ar_day0'].mean():+.2%}")
    c2.caption("priced from the close before the news")
    c3.metric("Left after the news", f"{tradable.mean():+.2%}")
    c3.caption(f"day 0 close to rebalance close, positive for {(tradable > 0).sum()} of {len(tradable)}")
    c4.metric("Bid-ask spread", f"{recent_dollars['quoted_spread'].median():.2%}")
    c4.caption("median on day 0")
    st.subheader("What it means")
    st.markdown(
        "- **Index fund investors pay the jump.** It's priced in before the funds buy at the rebalance close.\n"
        f"- **Traders can't capture it.** Buying after the news earns {tradable.mean():+.2%} on average.\n"
        f"- **The effect moved, not vanished.** {row('announce', '2022-2026')['mean']:+.2%} at the "
        "announcement; the effective-day jump faded to about zero.")
    st.caption("outputs/magnitudes.csv. Limits: overlapping windows, batched announcements, 2001-07 "
               "dates mostly Key Dev only (README, Threats to validity).")
    show_notes(entry)

# ---------------------------------------------------------------- Intro
with intro:
    st.header("Does a stock still jump when it joins the S&P 500?")
    st.write(
        "When a stock joins the S&P 500, index funds have to buy it at the close of the "
        "effective date. Older studies found a price jump around that day. We test whether the "
        "jump is still there for the 2022–2026 additions, and whether it now comes on the "
        "announcement day instead. Index fund investors pay for any jump when their funds buy, "
        "and traders who try to buy before the funds want to know if anything is left to capture."
    )

    # One headline example, pulled from the data so it always matches outputs/
    coin = windows.query("event_id == 'COIN_2025' and anchor == 'announce'")
    n_events = windows["event_id"].nunique()
    c1, c2, c3 = st.columns(3)
    c1.metric("Additions in the sample", n_events)
    c2.metric("Years covered", f"{panel['era'].min()[:4]}–{panel['era'].max()[-4:]}")
    if not coin.empty:
        c3.metric("Coinbase, 2 days after announcement (CAR[0,+1])",
                  f"{coin['car_0_p1'].iloc[0]:+.1%}")

# ---------------------------------------------------------------- Methodology
with method:
    st.header("Methodology")
    st.write("In short: for each addition we compare the stock's return around two dates with "
             "what the market predicted, and average the difference by era.")
    st.markdown(
        """
1. **List the additions.** S&P's own press releases (2022 on) give the announcement
   time and the effective date. Capital IQ Key Dev gives effective dates for 2001–2021.
2. **Get daily returns.** CRSP through 2025, yfinance after that.
3. **Two "day 0"s per addition.** *Announce*: the first trading day after S&P's
   release (releases come out after the close). *Effective*: the rebalance close,
   when index funds buy.
4. **Abnormal return** = the stock's return minus what the market model (vs. SPY)
   predicts, using trading days −250 to −30 before the announcement.
5. **Add them up** over short windows (CAR[0,+1], CAR[−1,+1]) and a long one
   (CAR[−10,+10]), then average by era and test whether the average is zero.
"""
    )
    st.subheader("Sample")
    counts = (windows.groupby(["sample", "era", "anchor"])["event_id"]
              .nunique().reset_index(name="additions"))
    st.dataframe(counts, hide_index=True)

# ---------------------------------------------------------------- Results
with results:
    st.header("Results")
    ann = row("announce", "2022-2026", "CAR[0,+1]")
    eff = row("effective", "2022-2026", "CAR[0,+1]")
    old = row("effective", "2001-2007", "CAR[0,+1]")
    st.write(
        f"For the 2022–2026 additions the jump comes on the announcement: CAR[0,+1] averages "
        f"{ann['mean']:+.1%} (t = {ann['t_stat']:.1f}), while around the effective date it is "
        f"{eff['mean']:+.1%} (t = {eff['t_stat']:.1f}). In the 2001–2021 history, which only has "
        f"effective dates, only 2001–2007 has a significant CAR[0,+1] ({old['mean']:+.1%}, "
        f"t = {old['t_stat']:.1f}), and that number rests on dates we have not checked yet "
        "(README, Threats to validity)."
    )
    if FIGURE.exists():
        st.image(str(FIGURE), caption="Mean CAR by era (outputs/fig_mean_car_by_era.png)")

    st.subheader("Mean CAR by era (outputs/car_summary.csv)")
    window = st.radio("Window", sorted(summary["window"].unique()), horizontal=True)
    table = summary[summary["window"] == window].copy()
    table["mean"] = table["mean"].map("{:+.2%}".format)
    table["t_stat"] = table["t_stat"].round(2)
    table["p_value"] = table["p_value"].round(3)
    st.dataframe(table.drop(columns="window"), hide_index=True)
    st.caption("n counts additions. Additions with the same day 0 are not independent, so "
               "n_dates and the *_by_date columns repeat the test with one average per day 0.")
    if window == "CAR[-10,+10]":
        st.warning("For every 2022+ addition, the effective [-10,+10] window also contains the "
                   "announcement day, and it picks up other news such as earnings. Read it as the "
                   "announcement and effective-date moves together. See README, Threats to validity.")
# ---------------------------------------------------------------- Explore
with explore:
    st.header("Explore one addition")
    labels = (panel[["event_id", "ticker", "era"]].drop_duplicates()
              .sort_values(["era", "ticker"]))
    pick = st.selectbox(
        "Pick an addition",
        labels["event_id"],
        format_func=lambda e: f"{e} ({labels.set_index('event_id').loc[e, 'era']})",
    )
    one = panel[panel["event_id"] == pick]

    chart = (
        alt.Chart(one)
        .mark_line(point=True)
        .encode(
            x=alt.X("event_day:Q", title="Trading days from day 0"),
            y=alt.Y("car_to_date:Q", title="Cumulative abnormal return",
                    axis=alt.Axis(format="%")),
            color=alt.Color("anchor:N", title="Day 0 is the"),
            tooltip=["anchor", "event_day", "date",
                     alt.Tooltip("ar:Q", format="+.2%"),
                     alt.Tooltip("car_to_date:Q", format="+.2%")],
        )
    )
    rule = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(strokeDash=[4, 4]).encode(x="x:Q")
    st.altair_chart(chart + rule, width="stretch")

    st.subheader("This addition's CARs (outputs/car_windows.csv)")
    mine = windows[windows["event_id"] == pick][
        ["anchor", "day0", "car_m1_p1", "car_0_p1", "car_m10_p10", "beta", "ret_source"]
    ].copy()
    for col in ["car_m1_p1", "car_0_p1", "car_m10_p10"]:
        mine[col] = mine[col].map("{:+.2%}".format)
    st.dataframe(mine, hide_index=True)
    st.caption("car_m10_p10 for the effective anchor includes the announcement day for every "
               "2022+ addition (see README, Threats to validity).")

# ---------------------------------------------------------------- Slides (PDF)
with slides_pdf:
    st.header("The Dec 1 slides")
    st.download_button("Download the slides (PDF)", SLIDES_PDF.read_bytes(), file_name=SLIDES_PDF.name,
                       mime="application/pdf")
    st.pdf(SLIDES_PDF, height=800)
