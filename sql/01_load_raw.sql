-- Step 1: load every monthly CSV exactly as published.
-- All columns are read as text so one malformed value cannot break the load;
-- types are enforced in step 2, where failures are counted instead of hidden.
CREATE OR REPLACE TABLE raw_trips AS
SELECT
    * EXCLUDE (filename),
    regexp_extract(filename, '(\d{6})-divvy-tripdata', 1) AS source_month
FROM read_csv(
    getvariable('raw_glob'),
    header = true,
    all_varchar = true,
    union_by_name = true,
    filename = true
);
