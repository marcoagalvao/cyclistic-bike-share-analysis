-- Step 5: small aggregated tables ("marts") for the dashboard and the README.
-- They are a few MB in total, so they can be versioned and deployed with the
-- app, while the 6M-row clean table stays local.

-- Trips by month x rider x bike x weekday x hour: drives every time chart.
CREATE OR REPLACE TABLE mart_trips AS
SELECT
    month,
    rider_type,
    rideable_type,
    day_of_week,
    start_hour,
    count(*)                                              AS trips,
    sum(duration_min)                                     AS total_minutes,
    count(*) FILTER (WHERE is_round_trip)                 AS round_trips,
    count(*) FILTER (WHERE is_round_trip IS NOT NULL)     AS trips_with_stations,
    count(*) FILTER (WHERE is_commute_like)               AS commute_like_trips
FROM trips_clean
GROUP BY ALL;

-- Trip length distribution in fixed bins (medians cannot be re-aggregated
-- after filtering, bins can).
CREATE OR REPLACE TABLE mart_duration AS
SELECT
    month,
    rider_type,
    rideable_type,
    CASE
        WHEN duration_min < 5 THEN 0
        WHEN duration_min < 10 THEN 5
        WHEN duration_min < 15 THEN 10
        WHEN duration_min < 20 THEN 15
        WHEN duration_min < 30 THEN 20
        WHEN duration_min < 45 THEN 30
        WHEN duration_min < 60 THEN 45
        ELSE 60
    END AS duration_bin_min,
    count(*) AS trips
FROM trips_clean
GROUP BY ALL;

-- One coordinate per station: median of classic-bike starts, which are
-- docked and therefore precise (e-bike points are rounded to 0.01 degrees).
CREATE OR REPLACE TABLE dim_stations AS
SELECT
    start_station_name AS station_name,
    coalesce(median(start_lat) FILTER (WHERE rideable_type = 'classic_bike'), median(start_lat)) AS lat,
    coalesce(median(start_lng) FILTER (WHERE rideable_type = 'classic_bike'), median(start_lng)) AS lng
FROM trips_clean
WHERE start_station_name IS NOT NULL
GROUP BY start_station_name;

-- Trips by start station, for rankings and the map.
CREATE OR REPLACE TABLE mart_stations AS
SELECT
    t.month,
    t.rider_type,
    t.rideable_type,
    t.start_station_name AS station_name,
    s.lat,
    s.lng,
    count(*)                                AS trips,
    count(*) FILTER (WHERE t.is_weekend)    AS weekend_trips,
    count(*) FILTER (WHERE t.is_commute_like) AS commute_like_trips
FROM trips_clean AS t
JOIN dim_stations AS s ON s.station_name = t.start_station_name
GROUP BY ALL;

-- Station-to-station routes that casual riders use like commuters, for the
-- targeting recommendation. "active_weekdays" counts distinct dates, a proxy
-- for repeat use (the data has no rider id).
CREATE OR REPLACE TABLE mart_commute_routes AS
SELECT
    start_station_name,
    end_station_name,
    count(*)                                 AS casual_commute_trips,
    count(DISTINCT CAST(started_at AS DATE)) AS active_weekdays,
    round(median(duration_min), 1)           AS median_minutes,
    round(median(distance_km), 2)            AS median_km
FROM trips_clean
WHERE rider_type = 'casual'
  AND is_commute_like
  AND has_stations
GROUP BY ALL
ORDER BY casual_commute_trips DESC
LIMIT 500;
