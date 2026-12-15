import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

# 1. Get the rate and the total for Atlanta and Orlando
query = """
SELECT
  Origin,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes,
  SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
  AND Origin IN ('ATL', 'MCO')
GROUP BY Origin
ORDER BY Origin;
"""
conn = sqlite3.connect("flights.db")
df = pd.read_sql(query, conn)
conn.close()
print(df.round(2))

# 2. Give each airport the same color in both panels
names = {"ATL": "Atlanta", "MCO": "Orlando"}
labels = [names[airport] for airport in df["Origin"]]
colors = ["#2a78d6" if airport == "ATL" else "#eb6834" for airport in df["Origin"]]

# 3. Make two panels side by side, each with its own scale
fig, (left, right) = plt.subplots(1, 2, figsize=(10, 5.5))

# 4. Left panel: delay per flight
bars = left.bar(labels, df["minutes_per_flight"], color=colors, width=0.6)
left.bar_label(bars, fmt="%.1f", padding=3)
left.set_title("Minutes per flight", loc="left", fontweight="bold")

# 5. Right panel: total delay minutes, with commas in the numbers
bars = right.bar(labels, df["knock_on_minutes"], color=colors, width=0.6)
right.bar_label(bars, labels=[f"{m:,.0f}" for m in df["knock_on_minutes"]], padding=3)
right.set_title("Total minutes in July", loc="left", fontweight="bold")
right.yaxis.set_major_formatter(lambda value, position: f"{value:,.0f}")

# 6. Tidy up both panels
for panel in (left, right):
    panel.spines[["top", "right"]].set_visible(False)

fig.suptitle("Orlando has the worse rate, but Atlanta has 6 times the knock-on delay", x=0.01, ha="left", fontsize=15, fontweight="bold")
fig.text(0.01, 0.01, "Knock-on delay: minutes a flight left late because its aircraft arrived late. Source: US Bureau of Transportation Statistics, July 2026.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, 0.04, 1, 1))

# 7. Save the chart as an image
fig.savefig("chart3_atl_vs_mco.png", dpi=150)
print("Saved chart3_atl_vs_mco.png")
