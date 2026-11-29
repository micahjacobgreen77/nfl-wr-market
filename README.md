# The NFL Wide Receiver Market Explosion (2011–2026)

> WR pay outgrew the salary cap, especially in the middle tier starting in 2022.
> This project shows when it happened, who drove it, and whether paying receivers actually helps teams win.

I was watching Emmanuel Sanders highlights from his Broncos years. He put up 1,000+ yard
seasons from 2014 to 2016 and won Super Bowl 50, and in 2016 he signed an extension for
3 years and $33M ($11M/year). By today's standards that felt way too low, so I wanted to find out how
much the WR market has actually changed.

**Central question:** How much of today's $40M+ WR market is normal salary cap growth,
and how much is a real shift in how teams value receivers?

## Early findings
- Adjusted for salary cap growth, Sanders' 2016 deal is worth about **$21.3M/year in 2026**,
  roughly half of what the top receiver makes now ($42.15M).
- Since 2015, the salary cap has grown 2.1×, but mid-tier WR pay (ranks 11–30) has grown **3.3×**.
  The biggest jump came in 2022.

## Project parts
1. **Cap growth vs. WR market growth:** when did WR pay pull away from the cap?
2. **Production vs. pay:** the biggest bargains and overpays
3. **WR2 → WR1:** do teams that pay a No. 2 receiver like a No. 1 get No. 1 production?
4. **Age curve:** how age at signing affects contracts
5. **Does it win?** WR spending vs. team success
6. **Epilogue, the next market reset:** projecting Jeremiah Smith's value vs. his future rookie deal

## Tech stack
- **Python:** pandas, nflreadpy
- **SQL:** DuckDB
- **Visualization:** Plotly
- **App:** Streamlit (coming soon)

## Status
🚧 In progress

## Data
[nflverse](https://github.com/nflverse) (contract data from OverTheCap)
