# The NFL Wide Receiver Market Explosion (2011–2026)

### 🏈 [**Explore the interactive app →**](https://nfl-wr-market-study.streamlit.app)

> WR pay outgrew the salary cap, especially in the middle tier starting in 2022.
> This project shows when it happened, who drove it, and whether paying receivers actually helps teams win.

## Why I built this
I was watching Emmanuel Sanders highlights from his Broncos years. He put up 1,000+ yard seasons from 2014 to 2016,
won Super Bowl 50, and in 2016 signed an extension for 3 years and $33M ($11M/year). By today's standards that felt
way too low, so I wanted to find out how much the WR market has actually changed, and why.

**Central question:** How much of today's $40M+ WR market is normal salary cap growth, and how much is a real shift
in how teams value receivers?

## Key findings
1. **WR pay outgrew the salary cap.** From 2015 to 2026 the cap grew 2.1×. Top WR pay grew about 2.6×, and mid-tier WR pay (ranks 11–30) grew **3.3×**.
2. **It happened in two waves.** The top of the market reset in 2019–20 (Julio Jones, DeAndre Hopkins). Then in 2022 **Christian Kirk's $18M/year deal was the first domino**, followed within weeks by eight $20M+ WR contracts.
3. **The same production costs more since 2022:** about **1.26% more of the cap (about $3.8M/year in 2026 money)** for identical yards, touchdowns and age.
4. **Paying WR2s like WR1s rarely creates WR1s.** Only **43%** of No. 2 receivers who got WR1 money became their new team's top target, vs. 71% of established WR1s. Kirk was one of the gambles that worked.
5. **Since 2022, contracts are shorter but more guaranteed** (guaranteed share up from about 37% to about 50%), and receivers signed at 30+ decline the most.
6. **WR spending doesn't win games.** Across 352 team-seasons, the correlation between WR spending and win % is **0.06**. 9 of 11 Super Bowl champions were average-or-lower WR spenders. The exception: the 2015 Broncos, 2nd in WR spending with Demaryius Thomas and Emmanuel Sanders.
7. **Epilogue, the next market reset:** if Ohio State's Jeremiah Smith (a projected top-3 2027 pick) becomes elite, his rookie deal (projected $15.4M/year) would give his team **about $137M of surplus value** over four years.

**The Sanders answer:** adjusted for cap growth, his 2016 deal is worth about **$21.3M/year in 2026**, roughly half of today's top WR salary ($42.15M). It was also about $4.4M/year below what his production called for.

## Project structure
| Notebook | What it does |
|---|---|
| [`01_data_setup.ipynb`](01_data_setup.ipynb) | Pulls and cleans 5,191 veteran and 2,378 rookie WR contracts, adds cap metrics and prior-season stats |
| [`02_growth_index.ipynb`](02_growth_index.ipynb) | Growth Index of WR pay vs. the salary cap by market tier; finds the 2019–20 and 2022 shifts |
| [`03_production_vs_pay.ipynb`](03_production_vs_pay.ipynb) | Production vs. pay, an "expected contract" regression, and the biggest bargains and overpays |
| [`04_wr2_to_wr1_and_age.ipynb`](04_wr2_to_wr1_and_age.ipynb) | Did paid WR2s become WR1s? How age affects pay, length, guarantees and decline |
| [`05_does_it_win.ipynb`](05_does_it_win.ipynb) | Team WR cap spending vs. wins, playoffs and Super Bowls, controlling for QB spending |
| [`06_epilogue_jeremiah_smith.ipynb`](06_epilogue_jeremiah_smith.ipynb) | Projects Jeremiah Smith's rookie deal vs. his market value under several scenarios |

## Methods and key decisions
- **Veteran deals only for market analysis.** Rookie pay is set by draft slot, not the market. Rookie deals are kept separately for the team-spending and epilogue analyses.
- **Growth Index starts in 2015** because OverTheCap's contract records are incomplete before then.
- **"Top WR APY" is a running maximum**, so a quiet signing year doesn't reset the market.
- **Production uses each player's best of his last two seasons**, so injury years don't mislabel players as overpays.
- **Multi-year deals only for valuation**, which excludes one-year RFA tenders and franchise tags.
- **A player's role (WR1 vs. WR2) uses targets per game over two seasons**, because one season can mislead (e.g., Hopkins' injury made Kirk look like Arizona's WR1 in 2021).
- **Team spending uses actual cap hits, not APY**, because cap hits are what a team really spends in a season.

## Tech stack
- **Python:** pandas, numpy, nflreadpy, scikit-learn, statsmodels
- **SQL:** DuckDB (joins, window functions like `RANK()`, `ROW_NUMBER()`, `FIRST_VALUE()`, `NTILE()`)
- **Visualization:** Plotly
- **Environment:** DataCamp DataLab
- **App:** Streamlit, deployed on Streamlit Community Cloud

## Data
[nflverse](https://github.com/nflverse) via `nflreadpy`: contract data from OverTheCap, plus player stats, rosters and schedules.
Salary cap figures from NFL.com. Jeremiah Smith research sources are linked in Notebook 6.

## Limitations
- Contract data is incomplete before 2015, and cap hits don't fully capture dead money.
- The models are deliberately simple (receiving stats, age and era) so every input is explainable.
- Correlation isn't causation: good teams also re-sign their own receivers after winning.
- The Jeremiah Smith section is a projection based on stated assumptions, not a prediction.
