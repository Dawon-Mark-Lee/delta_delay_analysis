# Where Should Delta Fix Its Knock-On Delays First?

When a plane arrives late, the next flight using that plane often leaves late too. These **knock-on delays** cost US airlines millions each month. This project analyzes **91,879 Delta flights from July 2026** using SQL and Python to find where they happen, what they cost, and where a fix would save the most.

## Key finding

**Atlanta's evening departures are 8% of Delta's flights but 18% of its knock-on delay, costing an estimated $6.9M to $10.3M in July 2026.** Cutting that delay by 20% would save $1.4M to $2.1M a month, about six times as much as the same fix at Orlando, the airport with the worst rate.

![Knock-on delay by departure hour](chart1_delay_by_hour.png)

## What I found

1. **Knock-on delays build through the day.** A 7 PM flight averaged 15.8 minutes of knock-on delay, compared with 0.4 minutes at 6 AM. Flights from 5 PM to 7:59 PM were 17% of Delta's flights but 38% of its knock-on minutes.
2. **The worst rate and the biggest total are at different airports.** Orlando had the worst rate, at 13.9 minutes per flight, about twice Atlanta's 7.0. But Atlanta has 12 times as many Delta flights, so it had 6 times the total delay.
3. **The problem is in the evening everywhere.** At all 8 major airports I ranked, the worst hour was 5 PM or later.
4. **Busy doesn't mean late.** Minneapolis, Salt Lake City and Detroit, three of Delta's biggest airports, were all below Delta's average of 6.3 minutes per flight.

| Airports by delay per flight | Rate vs. total: Atlanta and Orlando |
|---|---|
| ![Airports by delay per flight](chart2_delay_by_airport.png) | ![Atlanta vs Orlando](chart3_atl_vs_mco.png) |

## Recommendation

1. **Focus on Atlanta from 4 PM to 10 PM first.** It's the largest opportunity, at $6.9M to $10.3M of knock-on delay in one month.
2. **Look upstream, not just at the evening peak.** Evening is where the delay shows up, so adding buffer time earlier in the afternoon may stop the chain before it builds.
3. **Treat Orlando as a smaller, targeted fix.** Its rate is the worst, but a 20% cut saves $0.2M to $0.3M a month.

## Cost estimate

I multiplied knock-on delay minutes by the average cost of running a plane, from [Airlines for America](https://airlines.org/dataset/u-s-passenger-carrier-delay-costs/) (2024 figures):

- **High:** $100.76 per minute, the full cost
- **Low:** $67.70 per minute, without fuel, since a plane waiting at the gate burns little

| Delta flights, July 2026 | Flights | Knock-on minutes | Estimated cost | Saving from a 20% cut |
|---|---|---|---|---|
| Atlanta, 4 PM to 9:59 PM | 7,306 | 102,284 | $6.9M to $10.3M | $1.4M to $2.1M |
| Orlando, 3 PM to 7:59 PM | 630 | 16,238 | $1.1M to $1.6M | $0.2M to $0.3M |
| All Delta flights | 91,879 | 574,314 | $38.9M to $57.9M | |

## Method

1. **Data:** I downloaded the [BTS On-Time Performance data](https://www.transtats.bts.gov/) for July 2026, with 631,970 flights across all US airlines, and imported it into SQLite.
2. **Measure:** I used the `LateAircraftDelay` column, which records the minutes a flight left late because its aircraft arrived late.
3. **Cleaning:** The CSV imported every column as text, so I converted delay values to numbers with `CAST` before filtering or adding them. I excluded cancelled flights.
4. **Fair comparisons:** I compared airports by **minutes per flight**, not just total minutes, because big airports always have bigger totals. I left out airports and hours with too few flights, where a handful of bad days could skew the result.
5. **Analysis in SQL:** I used `GROUP BY` and `HAVING` for summaries, `CASE WHEN` to group flights, and a CTE with `RANK()` to find the worst hours at each airport.
6. **Charts and cost model in Python:** pandas runs the SQL, matplotlib draws the charts, and an `assert` checks that the totals match.

## Limitations

- **One month, one airline.** July is peak season with summer storms, so these results may not hold all year. I didn't multiply them by 12 to get a yearly figure.
- **The cost is an estimate.** It applies an industry average to Delta, which is why it's a range. It doesn't include the value of passengers' lost time.
- **The 20% cut is a scenario, not a forecast.** Extra buffer time also costs money, because each plane can fly fewer flights a day. A full analysis would weigh that cost against the saving.
- **Where delays show up isn't always where they start.** A flight from Atlanta may be late because of a problem earlier in the plane's day somewhere else.

## Tools

SQL (SQLite, DB Browser for SQLite) · Python (pandas, matplotlib)

## Files

| File | What it does |
|---|---|
| [analysis.sql](analysis.sql) | All SQL queries, from first exploration to ranking |
| [chart1_delay_by_hour.py](chart1_delay_by_hour.py) | Knock-on delay by departure hour |
| [chart2_delay_by_airport.py](chart2_delay_by_airport.py) | Airports ranked by delay per flight |
| [chart3_atl_vs_mco.py](chart3_atl_vs_mco.py) | Atlanta and Orlando by rate and by total |
| [cost_estimate.py](cost_estimate.py) | Cost estimate and 20% reduction scenario |

## How to run it

The data is too large for GitHub, so download it yourself:

1. On the [BTS TranStats](https://www.transtats.bts.gov/) site, download *Reporting Carrier On-Time Performance* for July 2026 and unzip it.
2. In DB Browser for SQLite, create `flights.db` in this folder and import the CSV.
3. Run the first query in `analysis.sql` to rename the table to `flights`.
4. Install the Python packages and run any script:

```
pip install pandas matplotlib
python chart1_delay_by_hour.py
```

## Next steps

- Add more months to see whether the evening pattern holds all year.
- Follow each aircraft through its day using `LAG()`, to find where delay chains start.
- Weigh the cost of extra buffer time against the delay it would save.
