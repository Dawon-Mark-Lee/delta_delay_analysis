import sqlite3

import pandas as pd

# Cost per minute of aircraft time, from Airlines for America (2024 figures)
HIGH_COST = 100.76          # full cost, including fuel
LOW_COST = 100.76 - 33.06   # without fuel, since a plane waiting at the gate burns little
REDUCTION = 0.20            # scenario: knock-on delay falls by 20%

# 1. Total knock-on minutes for three groups of Delta flights
query = """
SELECT
  CASE
    WHEN Origin = 'ATL' AND CAST(CRSDepTime AS INTEGER) / 100 BETWEEN 16 AND 21 THEN 'Atlanta, 4 PM to 9:59 PM'
    WHEN Origin = 'MCO' AND CAST(CRSDepTime AS INTEGER) / 100 BETWEEN 15 AND 19 THEN 'Orlando, 3 PM to 7:59 PM'
    ELSE 'All other flights'
  END AS flight_group,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY flight_group
ORDER BY knock_on_minutes DESC;
"""
conn = sqlite3.connect("flights.db")
df = pd.read_sql(query, conn)
conn.close()

# 2. Add a row for all of Delta
total = pd.DataFrame([{"flight_group": "All Delta flights",
                       "total_flights": df["total_flights"].sum(),
                       "knock_on_minutes": df["knock_on_minutes"].sum()}])
df = pd.concat([df, total], ignore_index=True)

# 3. Turn minutes into dollars
df["cost_low"] = df["knock_on_minutes"] * LOW_COST
df["cost_high"] = df["knock_on_minutes"] * HIGH_COST

# 4. Scenario: what a 20% cut in knock-on delay would save
df["saving_low"] = df["cost_low"] * REDUCTION
df["saving_high"] = df["cost_high"] * REDUCTION

# Check: the three groups must add up to Delta's July total from your earlier query
assert df.loc[df["flight_group"] == "All Delta flights", "knock_on_minutes"].item() == 574314

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", "{:,.0f}".format)
print(df)
