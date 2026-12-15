ALTER TABLE "On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2026_7"
RENAME TO flights;


SELECT
  Origin,
  COUNT(*) AS delayed_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(LateAircraftDelay AS REAL) > 0
GROUP BY Origin
ORDER BY knock_on_minutes DESC
LIMIT 10;


SELECT
  Origin,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes,
  ROUND(SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*), 2) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY Origin
HAVING COUNT(*) >= 500
ORDER BY minutes_per_flight DESC;


SELECT
  CAST(CRSDepTime AS INTEGER) / 100 AS dep_hour,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes,
  ROUND(SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*), 2) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY dep_hour
ORDER BY dep_hour;


SELECT
  Origin,
  CAST(CRSDepTime AS INTEGER) / 100 AS dep_hour,
  COUNT(*) AS total_flights,
  SUM(CAST(LateAircraftDelay AS REAL)) AS knock_on_minutes,
  ROUND(SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*), 2) AS minutes_per_flight
FROM flights
WHERE Reporting_Airline = 'DL'
  AND CAST(Cancelled AS REAL) = 0
GROUP BY Origin, dep_hour
HAVING COUNT(*) >= 100
ORDER BY minutes_per_flight DESC
LIMIT 10;


WITH hourly AS (
  SELECT
    Origin,
    CAST(CRSDepTime AS INTEGER) / 100 AS dep_hour,
    COUNT(*) AS total_flights,
    ROUND(SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*), 2) AS minutes_per_flight
  FROM flights
  WHERE Reporting_Airline = 'DL'
    AND CAST(Cancelled AS REAL) = 0
    AND Origin IN ('ATL', 'BOS', 'DTW', 'JFK', 'LGA', 'MCO', 'MSP', 'SLC')
  GROUP BY Origin, dep_hour
  HAVING COUNT(*) >= 100
),
ranked AS (
  SELECT
    *,
    RANK() OVER (
      PARTITION BY Origin
      ORDER BY minutes_per_flight DESC
    ) AS hour_rank
  FROM hourly
)
SELECT *
FROM ranked
WHERE hour_rank <= 3
ORDER BY Origin, hour_rank;


WITH hourly AS (
  SELECT
    Origin,
    CAST(CRSDepTime AS INTEGER) / 100 AS dep_hour,
    COUNT(*) AS total_flights,
    ROUND(SUM(CAST(LateAircraftDelay AS REAL)) / COUNT(*), 2) AS minutes_per_flight
  FROM flights
  WHERE Reporting_Airline = 'DL'
    AND CAST(Cancelled AS REAL) = 0
    AND Origin IN ('ATL', 'BOS', 'DTW', 'JFK', 'LGA', 'MCO', 'MSP', 'SLC')
  GROUP BY Origin, dep_hour
  HAVING COUNT(*) >= 100
),
ranked AS (
  SELECT
    *,
    RANK() OVER (
      PARTITION BY Origin
      ORDER BY minutes_per_flight DESC
    ) AS hour_rank
  FROM hourly
)
SELECT *
FROM ranked
WHERE hour_rank = 1
ORDER BY minutes_per_flight DESC;