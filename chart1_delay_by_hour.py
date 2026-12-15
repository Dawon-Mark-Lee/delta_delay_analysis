import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

# 1. Run the SQL query and load the result into a pandas table
query = """
SELECT
  CAST(CRSDepTime AS INTEGER) / 100 AS dep_hour,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY dep_hour
HAVING COUNT(*) >= 500
ORDER BY dep_hour;
"""
conn = sqlite3.connect("flights.db")
df = pd.read_sql(query, conn)
conn.close()
print(df.round(2))

# 2. Highlight the 5 PM to 7 PM hours in blue, everything else in gray
colors = ["#2a78d6" if 17 <= hour <= 19 else "#b8b7b2" for hour in df["dep_hour"]]

# 3. Draw the chart
fig, ax = plt.subplots(figsize=(10, 5.5))
bars = ax.bar(df["dep_hour"], df["minutes_per_flight"], color=colors, width=0.7)

# 4. Label only the highlighted bars
labels = [f"{m:.1f}" if 17 <= h <= 19 else "" for h, m in zip(df["dep_hour"], df["minutes_per_flight"])]
ax.bar_label(bars, labels=labels, padding=3)

# 5. Add titles and tidy up
ax.set_title("Delta's knock-on delays peak in the early evening", loc="left", fontsize=15, fontweight="bold")
ax.set_xlabel("Scheduled departure hour (local time, 24-hour clock)")
ax.set_ylabel("Knock-on delay (minutes per flight)")
ax.set_xticks(df["dep_hour"])
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.01, "Source: US Bureau of Transportation Statistics, July 2026. Hours with under 500 flights not shown.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, 0.04, 1, 1))

# 6. Save the chart as an image
fig.savefig("chart1_delay_by_hour.png", dpi=150)
print("Saved chart1_delay_by_hour.png")
