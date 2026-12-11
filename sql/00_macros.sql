-- Reusable definitions shared by the cleaning and analysis steps.
-- Every business rule lives here once, so the pipeline, the tests and the
-- notebook all use the same thresholds.

-- Chicago service area used to reject impossible GPS points.
CREATE OR REPLACE MACRO in_chicago_area(lat, lng) AS
    lat BETWEEN 41.60 AND 42.10 AND lng BETWEEN -88.00 AND -87.50;

-- Internal stations: test docks, repair shops, warehouses and staff racks.
-- "Hubbard St Depot Public Rack" is a public rack and is deliberately kept.
CREATE OR REPLACE MACRO is_test_station(station_name) AS
    regexp_matches(
        lower(coalesce(station_name, '')),
        'test|repair|warehouse|staff & visitors|scooters classic|charging pillar|^hubbard st depot$'
    );

-- Great-circle distance between two points, in kilometres.
CREATE OR REPLACE MACRO haversine_km(lat1, lng1, lat2, lng2) AS
    2 * 6371.0 * asin(sqrt(
        pow(sin(radians(lat2 - lat1) / 2), 2)
        + cos(radians(lat1)) * cos(radians(lat2)) * pow(sin(radians(lng2 - lng1) / 2), 2)
    ));

-- Meteorological seasons for Chicago (Northern Hemisphere).
CREATE OR REPLACE MACRO season_of(ts) AS
    CASE
        WHEN month(ts) IN (12, 1, 2) THEN 'Winter'
        WHEN month(ts) IN (3, 4, 5) THEN 'Spring'
        WHEN month(ts) IN (6, 7, 8) THEN 'Summer'
        ELSE 'Fall'
    END;

-- A "commute-like" trip: the pattern that defines annual members.
--   * weekday (Mon-Fri)
--   * starts in a rush-hour window: 07:00-09:59 or 16:00-18:59
--   * point-to-point: at least 0.5 km between start and end
--   * short: 30 minutes or less
CREATE OR REPLACE MACRO is_commute_like(ts, duration_min, distance_km) AS
    isodow(ts) <= 5
    AND (hour(ts) BETWEEN 7 AND 9 OR hour(ts) BETWEEN 16 AND 18)
    AND distance_km >= 0.5
    AND duration_min <= 30;
