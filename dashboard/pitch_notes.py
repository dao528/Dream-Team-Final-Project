"""Speaker notes and number explanations for the Dec 1 pitch deck ("Dream Team Dec 1 pitch.pptx").

One entry per slide. app.py shows them under the pitch tabs, and the same text is written into the
deck's speaker notes, so it only lives here. The notes are drafts: whoever presents a slide says it
in their own words. Every number is from outputs/ or data/clean/event_panel.csv on main (Nov 30).
"""

PITCH = [
    {
        "tab": "1 Question",
        "title": "Does a stock still jump when it joins the S&P 500, and on which day?",
        "numbers": [
            ("1986", "Shleifer (Journal of Finance): stocks added to the S&P 500 rose in price and "
                     "didn't fall back. He read that as demand curves for stocks sloping down, "
                     "because index funds have to buy."),
            ("2020s", "Greenwood and Sammon, \"The Disappearing Index Effect\" (Journal of Finance, "
                      "2025): the abnormal return at S&P 500 additions fell from about 7.4% in the "
                      "1990s to less than 1% over the past decade."),
            ("2022-2026", "Our test: every S&P 500 addition announced in an S&P press release since "
                          "2022, set against 2001-2021."),
        ],
        "notes": (
            "Our question is simple. When a stock is added to the S&P 500, does its price still jump, "
            "and on which day? Shleifer found a clear jump in 1986. Greenwood and Sammon say it "
            "has mostly disappeared. We test it again on every addition from 2022 to 2026 and "
            "compare with 2001 to 2021.\n\n"
            "Three groups care. Index funds have to buy at the close, so a price "
            "jump is a cost their investors pay. Hedge funds want to know if buying after the "
            "announcement and selling to the index funds still pays. Companies want to know if "
            "joining the index still lifts their stock."
        ),
    },
    {
        "tab": "2 Two day 0s",
        "title": "Two day 0s: when S&P announces, and when index funds buy",
        "numbers": [
            ("Mon May 12, 6 pm ET", "The time stamp on S&P's press release for Coinbase. The 4 pm "
                                    "close was already over, so nobody could trade on it that day."),
            ("Tue May 13: announcement day 0", "The first trading day after the release."),
            ("CAR[0,+1] +24%", "Coinbase's abnormal returns on May 13 and May 14, added up "
                               "(outputs/car_windows.csv)."),
            ("Fri May 16: effective day 0", "The change is effective before the open on Monday "
                                            "May 19, so index funds buy in Friday's closing auction. "
                                            "That close is our effective day 0."),
            ("3 trading days", "Coinbase's gap between the two day 0s. Across all 84 additions the "
                               "median gap is 4 trading days and the longest is 10."),
            ("69", "Additions since 2022 with both day 0s: 84 additions in 53 S&P releases, minus 14 "
                   "spin-offs and new listings without 200 days of price history, minus VYLR, whose "
                   "release came after its rebalance day."),
            ("409", "Additions from 2001 to 2021 from Capital IQ Key Developments. 555 Key Dev rows "
                    "become 421 real additions after dropping spin-offs, a 2005 backfill, firms "
                    "already in the index and duplicates, and 12 more lack price history. Key Dev's "
                    "date is the effective date, so these only have the effective day 0."),
            ("Abnormal return", "The stock's return minus what a market model against SPY predicts. "
                                "Alpha and beta come from trading days -250 to -30 before the "
                                "announcement, so the news can't leak into the estimate."),
            ("CAR[0,+1]", "Cumulative abnormal return: the abnormal returns of day 0 and day +1 "
                          "added up."),
        ],
        "notes": (
            "Every addition has two dates. S&P publishes its press release after the close, here "
            "Monday at 6 pm. The first trading day after that is the announcement day 0. The change "
            "takes effect before the open on the effective date, so index funds buy in the closing "
            "auction the trading day before. That close is the effective day 0. For Coinbase the "
            "two are three trading days apart. Its abnormal return over the announcement day "
            "and the day after was +24%.\n\n"
            "We have two samples. Since 2022 we use S&P's own releases, which give the exact "
            "announcement time. That gives 69 additions with both day 0s. For 2001 to 2021 we only have the "
            "effective date from Capital IQ, checked against Wikipedia and old S&P releases: 409 "
            "additions.\n\n"
            "Abnormal return is the stock's return minus what the market model says it should "
            "have done that day. We add up day 0 and day +1 and call that CAR[0,+1]."
        ),
    },
    {
        "tab": "3 Results",
        "title": "The jump comes at the announcement, and the effective-day jump has faded",
        "numbers": [
            ("+4.46% announcement (t = 6.13)", "Mean CAR[0,+1] of the 69 additions since 2022, "
                                               "from the announcement day 0. A t-stat above 2 "
                                               "means the mean is different from "
                                               "zero at the 5% level. Averaged per announcement "
                                               "date first (43 dates), t is still 5.49, so "
                                               "announcements bunched on one date don't drive it."),
            ("-1.02% effective day (t = -1.90)", "The same 69 additions, from the effective day 0. "
                                                 "Not significant at 5%, and by date it is "
                                                 "t = -1.24 (42 dates)."),
            ("+0.81% 2001-07 (t = 2.59)", "Mean effective CAR[0,+1] of 142 additions from 2001 to "
                                          "2007, the only era with a significant result. But 152 of the 167 "
                                          "dates in that era rest on Key Dev alone, and with the "
                                          "old volume filter it drops to +0.31% (t = 0.93)."),
            ("-0.10% 2015-21 (t = -0.50)", "140 additions from 2015 to 2021: about zero. "
                                           "2008-2014 is -0.56% (t = -1.78, 127 additions)."),
            ("Line chart", "Mean CAR from day -10 to day +10 for the 69 additions. The announcement "
                           "line is flat and then jumps on day 0. The effective line rises before its "
                           "day 0, to +5.6% by day -1, because the announcement usually comes a few "
                           "days earlier. It then drifts down to +3.2% by day +10."),
            ("Bar chart", "Effective CAR[0,+1] by era: +0.81%, -0.56%, -0.10% and -1.02% since "
                          "2022."),
        ],
        "notes": (
            "Since 2022 the jump comes at the announcement. The average CAR over the announcement "
            "day and the day after is +4.46%, with a t-stat of 6.1, so it is clearly not zero. "
            "Many additions are announced together, so we also average by date first. It "
            "still holds: t of 5.5 over 43 dates. At the effective day, when index funds actually "
            "buy, it is -1.02% and not significant.\n\n"
            "In the line chart the effective line already rises before its day 0. That is the "
            "announcement showing up early: it comes a median of four trading days "
            "before.\n\n"
            "Before 2022 we only see the effective day. 2001 to 2007 is the only era with a "
            "significant jump, +0.81%. We don't lean on that one: most of its dates come only "
            "from Capital IQ, and with a stricter date filter it falls to +0.3%. After 2008 the "
            "effective-day jump is about zero."
        ),
    },
    {
        "tab": "4 Magnitudes",
        "title": "$2.4B moves on the announcement, before anyone can trade",
        "numbers": [
            ("$2.4B per addition", "Market value the day before day 0 times CAR[0,+1], averaged "
                                   "over the 69 additions since 2022. The median is $1.5B, and "
                                   "all 69 together are about $165B (outputs/magnitudes.csv)."),
            ("+4.68% day 0", "Mean abnormal return on the announcement day 0 alone. It is measured "
                             "from the close before the release, and the release comes after the "
                             "close, so nobody could buy at that price."),
            ("+0.22% left after the news", "Mean abnormal return from the day 0 close to the "
                                           "rebalance close: buy after the news, sell to the index "
                                           "funds. Positive for 36 of the 69."),
            ("0.04% spread", "Median quoted bid-ask spread on day 0. Trading costs are small, "
                             "and there is little left to capture."),
        ],
        "notes": (
            "In dollars the announcement jump is about $2.4 billion of market value per addition, "
            "$1.5 billion at the median. Almost all of it comes on day 0, at +4.68%. That return "
            "starts from the close before the release, and S&P releases after the close, so nobody "
            "can buy at that price.\n\n"
            "If you buy at the close of day 0 and sell to the index funds at the rebalance close, "
            "you get +0.22% on average, and it is positive for only 36 of 69. Spreads are tiny, "
            "so costs aren't what stops a trader. The price has already adjusted.\n\n"
            "Index fund investors pay for the jump, and traders can't really capture it. The "
            "effect moved to the announcement more than it disappeared. Limits we disclose: "
            "the windows overlap for 29 of 84 additions, 51 of 84 share a release, the 2001-2007 "
            "dates, and Invesco 2008 and News Corp 2004 are dropped because their older returns are "
            "only in a CRSP file we didn't get."
        ),
    },
    {
        "tab": "5 Live app",
        "title": "Explore every addition: dream-team-index-effect.streamlit.app",
        "numbers": [],
        "notes": (
            "The app starts with these slides as tabs, with the numbers explained. The Results "
            "tab shows the mean CAR and t-tests for every era, anchor and window. In Explore, pick "
            "COIN_2025: you see both day 0 lines, and the announcement line jumps by about 24% in "
            "two days."
        ),
    },
]
