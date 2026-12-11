-- Step 4: the clean, analysis-ready trips table (exported to Parquet).
CREATE OR REPLACE TABLE trips_clean AS
WITH kept AS (
    SELECT
        *,
        haversine_km(start_lat, start_lng, end_lat, end_lng) AS distance_km,
        duration_sec / 60.0 AS duration_min
    FROM trips_flagged
    WHERE drop_reason IS NULL
)
SELECT
    ride_id,
    rideable_type,
    member_casual                                    AS rider_type,
    started_at,
    ended_at,
    round(duration_min, 2)                           AS duration_min,
    round(distance_km, 3)                            AS distance_km,
    start_station_name,
    start_station_id,
    end_station_name,
    end_station_id,
    start_lat,
    start_lng,
    end_lat,
    end_lng,
    CAST(date_trunc('month', started_at) AS DATE)   AS month,
    season_of(started_at)                            AS season,
    isodow(started_at)                               AS day_of_week,   -- 1 = Monday
    dayname(started_at)                              AS day_name,
    hour(started_at)                                 AS start_hour,
    isodow(started_at) >= 6                          AS is_weekend,
    start_station_name IS NOT NULL
        AND end_station_name IS NOT NULL             AS has_stations,
    -- NULL when a station is missing: we cannot tell if it was a round trip.
    CASE WHEN start_station_name IS NOT NULL AND end_station_name IS NOT NULL
         THEN start_station_name = end_station_name END AS is_round_trip,
    is_commute_like(started_at, duration_min, distance_km) AS is_commute_like
FROM kept;
