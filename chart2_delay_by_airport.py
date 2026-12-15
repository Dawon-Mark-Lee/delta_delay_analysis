import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

# 1. Get the delay rate for each airport with at least 1,000 Delta flights
airport_query = """
SELECT
  Origin,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY Origin
HAVING COUNT(*) >= 1000
ORDER BY minutes_per_flight;
"""

# 2. Get the average across all of Delta's flights, for comparison
average_query = """
SELECT SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*) AS average
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0;
"""
conn = sqlite3.connect("flights.db")
df = pd.read_sql(airport_query, conn)
average = pd.read_sql(average_query, conn)["average"].iloc[0]
conn.close()
print(df.round(2))
print("Delta average:", round(average, 2))

# 3. Highlight Orlando and Atlanta in blue, everything else in gray
colors = ["#2a78d6" if airport in ("MCO", "ATL") else "#b8b7b2" for airport in df["Origin"]]

# 4. Draw horizontal bars, with the value at the end of each one
fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.barh(df["Origin"], df["minutes_per_flight"], color=colors, height=0.7)
ax.bar_label(bars, fmt="%.1f", padding=4)

# 5. Add a dashed line for the Delta average
ax.axvline(average, color="#52514e", linestyle="--", linewidth=1)
ax.text(average + 0.1, -0.1, f"Delta average: {average:.1f}", color="#52514e", va="center")

# 6. Add titles and tidy up
ax.set_title("Orlando's knock-on delay per flight is about twice Atlanta's", loc="left", fontsize=15, fontweight="bold")
ax.set_xlabel("Knock-on delay (minutes per flight)")
ax.set_ylabel("Departure airport")
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Source: US Bureau of Transportation Statistics, July 2026. Airports with under 1,000 Delta flights not shown.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, 0.03, 1, 1))

# 7. Save the chart as an image
fig.savefig("chart2_delay_by_airport.png", dpi=150)
print("Saved chart2_delay_by_airport.png")
