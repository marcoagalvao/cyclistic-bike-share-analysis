-- Step 3: data quality log. One row per rule with the rows it affected.
-- "removed" rules drop the row; "flagged" rules keep it but exclude it from
-- the analyses that need the missing field.
CREATE OR REPLACE TABLE quality_log AS
WITH rules (step, rule, description) AS (
    VALUES
        (1, 'missing_required_field', 'ride_id, start/end time, bike type or rider type is missing or invalid'),
        (2, 'duplicate_ride_id', 'Same ride_id appears more than once (first occurrence kept)'),
        (3, 'outside_source_month', 'Trip started outside the month of its file (period boundary)'),
        (4, 'negative_duration', 'Trip ends before it starts'),
        (5, 'under_60_seconds', 'Trip shorter than 60 seconds: false start or re-docking (Divvy rule)'),
        (6, 'over_24_hours', 'Trip longer than 24 hours: lost, stolen or not docked'),
        (7, 'test_or_maintenance_station', 'Starts or ends at a test, repair, warehouse or staff station'),
        (8, 'missing_coordinates', 'Start or end latitude/longitude is missing'),
        (9, 'coordinates_outside_chicago', 'Start or end point outside the Chicago service area')
),
removed AS (
    SELECT drop_reason AS rule, count(*) AS rows_affected
    FROM trips_flagged
    WHERE drop_reason IS NOT NULL
    GROUP BY drop_reason
)
SELECT
    r.step,
    r.rule,
    r.description,
    'removed' AS action,
    coalesce(removed.rows_affected, 0) AS rows_affected
FROM rules AS r
LEFT JOIN removed USING (rule)

UNION ALL

SELECT
    10 AS step,
    'missing_station_name' AS rule,
    'Start or end station name is missing (mostly dockless e-bike trips). Kept for time, '
        || 'duration and bike-type analysis; excluded from station-level analysis' AS description,
    'flagged' AS action,
    count(*) AS rows_affected
FROM trips_flagged
WHERE drop_reason IS NULL
  AND (start_station_name IS NULL OR end_station_name IS NULL)

ORDER BY step;

-- Totals that must reconcile: raw = removed + clean.
CREATE OR REPLACE TABLE pipeline_summary AS
SELECT
    count(*)                                         AS raw_rows,
    count(*) FILTER (WHERE drop_reason IS NOT NULL)  AS removed_rows,
    count(*) FILTER (WHERE drop_reason IS NULL)      AS clean_rows,
    min(source_month)                                AS first_month,
    max(source_month)                                AS last_month
FROM trips_flagged;
