-- Step 2: cast types and give every row at most one drop reason.
-- Rules are checked in the order of the CASE below, so each row is counted
-- once, under the first rule it breaks. The order matches the quality log.
CREATE OR REPLACE TABLE trips_flagged AS
WITH typed AS (
    SELECT
        nullif(trim(ride_id), '')            AS ride_id,
        nullif(trim(rideable_type), '')      AS rideable_type,
        nullif(trim(member_casual), '')      AS member_casual,
        try_cast(started_at AS TIMESTAMP)    AS started_at,
        try_cast(ended_at AS TIMESTAMP)      AS ended_at,
        nullif(trim(start_station_name), '') AS start_station_name,
        nullif(trim(start_station_id), '')   AS start_station_id,
        nullif(trim(end_station_name), '')   AS end_station_name,
        nullif(trim(end_station_id), '')     AS end_station_id,
        try_cast(start_lat AS DOUBLE)        AS start_lat,
        try_cast(start_lng AS DOUBLE)        AS start_lng,
        try_cast(end_lat AS DOUBLE)          AS end_lat,
        try_cast(end_lng AS DOUBLE)          AS end_lng,
        source_month
    FROM raw_trips
),
measured AS (
    SELECT
        *,
        date_diff('second', started_at, ended_at) AS duration_sec,
        row_number() OVER (PARTITION BY ride_id ORDER BY source_month, started_at) AS ride_id_rank
    FROM typed
)
SELECT
    *,
    CASE
        WHEN ride_id IS NULL OR started_at IS NULL OR ended_at IS NULL
            OR rideable_type IS NULL OR member_casual NOT IN ('member', 'casual')
            OR member_casual IS NULL
            THEN 'missing_required_field'
        WHEN ride_id_rank > 1
            THEN 'duplicate_ride_id'
        WHEN strftime(started_at, '%Y%m') <> source_month
            THEN 'outside_source_month'
        WHEN duration_sec < 0
            THEN 'negative_duration'
        WHEN duration_sec < 60
            THEN 'under_60_seconds'
        WHEN duration_sec > 24 * 60 * 60
            THEN 'over_24_hours'
        WHEN is_test_station(start_station_name) OR is_test_station(end_station_name)
            THEN 'test_or_maintenance_station'
        WHEN start_lat IS NULL OR start_lng IS NULL OR end_lat IS NULL OR end_lng IS NULL
            THEN 'missing_coordinates'
        WHEN NOT (in_chicago_area(start_lat, start_lng) AND in_chicago_area(end_lat, end_lng))
            THEN 'coordinates_outside_chicago'
    END AS drop_reason
FROM measured;
