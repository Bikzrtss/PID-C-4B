-- PostgreSQL Real-time Sink & Star Schema Warehouse for PID Topik 4B (Fleet Telematics)

CREATE TABLE IF NOT EXISTS realtime_latest (
    vehicle_id TEXT PRIMARY KEY,
    event_id TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    speed_kmh DOUBLE PRECISION,
    fuel_l DOUBLE PRECISION,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS realtime_windows (
    window_minutes INTEGER NOT NULL,
    window_start TIMESTAMPTZ NOT NULL,
    window_end TIMESTAMPTZ NOT NULL,
    vehicle_id TEXT NOT NULL,
    avg_speed_kmh DOUBLE PRECISION,
    last_speed_kmh DOUBLE PRECISION,
    event_count BIGINT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (window_minutes, window_start, window_end, vehicle_id)
);

CREATE TABLE IF NOT EXISTS realtime_signatures (
    event_id TEXT NOT NULL,
    signature_type TEXT NOT NULL,
    vehicle_id TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    measured_value DOUBLE PRECISION NOT NULL,
    threshold_value DOUBLE PRECISION NOT NULL,
    PRIMARY KEY (event_id, signature_type)
);

CREATE TABLE IF NOT EXISTS fuel_monitor_state (
    vehicle_id TEXT PRIMARY KEY,
    last_event_id TEXT,
    last_event_time TIMESTAMPTZ,
    last_fuel_l DOUBLE PRECISION,
    last_latitude DOUBLE PRECISION,
    last_longitude DOUBLE PRECISION,
    stop_start_time TIMESTAMPTZ,
    stop_start_event_id TEXT,
    stop_start_fuel_l DOUBLE PRECISION,
    stop_start_latitude DOUBLE PRECISION,
    stop_start_longitude DOUBLE PRECISION,
    alert_emitted BOOLEAN NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS realtime_fuel_alerts (
    alert_id TEXT PRIMARY KEY,
    vehicle_id TEXT NOT NULL,
    detected_at TIMESTAMPTZ NOT NULL,
    start_event_id TEXT NOT NULL,
    start_fuel_l DOUBLE PRECISION NOT NULL,
    end_fuel_l DOUBLE PRECISION NOT NULL,
    drop_pct DOUBLE PRECISION NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    rule TEXT NOT NULL
);

-- ============================================================================
-- STAR SCHEMA DIMENSIONS
-- ============================================================================

CREATE TABLE IF NOT EXISTS dim_vehicle (
    vehicle_key BIGSERIAL PRIMARY KEY,
    vehicle_id TEXT NOT NULL UNIQUE,
    device_id TEXT NOT NULL UNIQUE,
    license_plate TEXT NOT NULL DEFAULT '',
    route_id TEXT NOT NULL DEFAULT 'RTE-SBY-MLG',
    tank_capacity_l DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_driver (
    driver_key BIGSERIAL PRIMARY KEY,
    driver_id TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_route (
    route_key BIGSERIAL PRIMARY KEY,
    route_id TEXT NOT NULL UNIQUE,
    route_name TEXT NOT NULL,
    origin_city TEXT NOT NULL DEFAULT 'Surabaya',
    destination_city TEXT NOT NULL DEFAULT 'Malang',
    distance_km DOUBLE PRECISION NOT NULL DEFAULT 88.1
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    local_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL DEFAULT 1,
    is_weekend BOOLEAN NOT NULL DEFAULT false
);

CREATE OR REPLACE VIEW dim_time AS
SELECT date_key AS time_key,
       date_key,
       local_date,
       year,
       month,
       day,
       day_of_week,
       is_weekend
FROM dim_date;

CREATE TABLE IF NOT EXISTS dim_location (
    location_key BIGSERIAL PRIMARY KEY,
    grid_code TEXT NOT NULL UNIQUE,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL
);

-- ============================================================================
-- STAR SCHEMA FACTS
-- ============================================================================

CREATE TABLE IF NOT EXISTS fact_telematics (
    event_id TEXT PRIMARY KEY,
    vehicle_key BIGINT NOT NULL REFERENCES dim_vehicle(vehicle_key),
    driver_key BIGINT NOT NULL REFERENCES dim_driver(driver_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    location_key BIGINT NOT NULL REFERENCES dim_location(location_key),
    trip_id TEXT,
    event_time TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    speed_kmh DOUBLE PRECISION,
    fuel_l DOUBLE PRECISION,
    engine_temp_c DOUBLE PRECISION,
    accel_ms2 DOUBLE PRECISION,
    distance_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    fuel_consumed_l DOUBLE PRECISION NOT NULL DEFAULT 0,
    dq_status TEXT NOT NULL,
    load_run_id TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS fact_telematics_event_time_idx
    ON fact_telematics (event_time);
CREATE INDEX IF NOT EXISTS fact_telematics_date_driver_idx
    ON fact_telematics (date_key, driver_key);
CREATE INDEX IF NOT EXISTS fact_telematics_date_vehicle_idx
    ON fact_telematics (date_key, vehicle_key);

CREATE TABLE IF NOT EXISTS fact_trip (
    trip_id TEXT PRIMARY KEY,
    vehicle_key BIGINT NOT NULL REFERENCES dim_vehicle(vehicle_key),
    driver_key BIGINT NOT NULL REFERENCES dim_driver(driver_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ NOT NULL,
    distance_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    valid_fuel_used_l DOUBLE PRECISION NOT NULL DEFAULT 0,
    km_per_l DOUBLE PRECISION,
    avg_speed_kmh DOUBLE PRECISION,
    event_count BIGINT NOT NULL DEFAULT 0,
    load_run_id TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS fact_trip_date_vehicle_idx
    ON fact_trip (date_key, vehicle_key);

CREATE TABLE IF NOT EXISTS fact_driving_events (
    event_id TEXT NOT NULL,
    signature_type TEXT NOT NULL,
    vehicle_key BIGINT NOT NULL REFERENCES dim_vehicle(vehicle_key),
    driver_key BIGINT NOT NULL REFERENCES dim_driver(driver_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    event_time TIMESTAMPTZ NOT NULL,
    measured_value DOUBLE PRECISION NOT NULL,
    threshold_value DOUBLE PRECISION NOT NULL,
    penalty_points INTEGER NOT NULL,
    load_run_id TEXT NOT NULL,
    PRIMARY KEY (event_id, signature_type)
);

CREATE INDEX IF NOT EXISTS fact_driving_events_date_driver_idx
    ON fact_driving_events (date_key, driver_key);

CREATE OR REPLACE VIEW fact_driving_event AS
SELECT * FROM fact_driving_events;

CREATE TABLE IF NOT EXISTS fact_fuel_alerts (
    alert_id TEXT PRIMARY KEY,
    vehicle_key BIGINT NOT NULL REFERENCES dim_vehicle(vehicle_key),
    driver_key BIGINT REFERENCES dim_driver(driver_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    detected_at TIMESTAMPTZ NOT NULL,
    start_event_id TEXT NOT NULL,
    start_fuel_l DOUBLE PRECISION NOT NULL,
    end_fuel_l DOUBLE PRECISION NOT NULL,
    drop_pct DOUBLE PRECISION NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    rule TEXT NOT NULL,
    load_run_id TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS fact_fuel_alerts_date_vehicle_idx
    ON fact_fuel_alerts (date_key, vehicle_key);

CREATE OR REPLACE VIEW fact_alert AS
SELECT * FROM fact_fuel_alerts;

CREATE OR REPLACE VIEW driving_signature_episodes AS
WITH ordered_events AS (
    SELECT e.*,
           CASE
               WHEN LAG(event_time) OVER event_order IS NULL
                 OR event_time - LAG(event_time) OVER event_order > INTERVAL '30 seconds'
               THEN 1 ELSE 0
           END AS starts_episode
    FROM fact_driving_events e
    WINDOW event_order AS (
        PARTITION BY vehicle_key, driver_key, signature_type
        ORDER BY event_time, event_id
    )
), numbered_events AS (
    SELECT *,
           SUM(starts_episode) OVER (
               PARTITION BY vehicle_key, driver_key, signature_type
               ORDER BY event_time, event_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS episode_number
    FROM ordered_events
), episodes AS (
    SELECT vehicle_key, driver_key, signature_type, episode_number,
           (ARRAY_AGG(event_id ORDER BY event_time, event_id))[1] AS start_event_id,
           MIN(event_time) AS started_at,
           MAX(event_time) AS ended_at,
           MIN(measured_value) AS minimum_value,
           MAX(measured_value) AS maximum_value,
           MAX(threshold_value) AS threshold_value,
           MAX(penalty_points) AS penalty_points
    FROM numbered_events
    GROUP BY vehicle_key, driver_key, signature_type, episode_number
)
SELECT e.*, d.date_key
FROM episodes e
JOIN dim_date d
  ON d.local_date = (e.started_at AT TIME ZONE 'Asia/Jakarta')::date;

CREATE TABLE IF NOT EXISTS fact_driver_daily (
    driver_key BIGINT NOT NULL REFERENCES dim_driver(driver_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    vehicle_key BIGINT REFERENCES dim_vehicle(vehicle_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    distance_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    fuel_consumed_l DOUBLE PRECISION NOT NULL DEFAULT 0,
    km_per_l DOUBLE PRECISION,
    accepted_events BIGINT NOT NULL DEFAULT 0,
    harsh_braking_count BIGINT NOT NULL DEFAULT 0,
    harsh_acceleration_count BIGINT NOT NULL DEFAULT 0,
    overspeed_count BIGINT NOT NULL DEFAULT 0,
    penalty_points BIGINT NOT NULL DEFAULT 0,
    score DOUBLE PRECISION,
    load_run_id TEXT NOT NULL,
    PRIMARY KEY (driver_key, date_key)
);

CREATE OR REPLACE VIEW driver_daily_scores AS
WITH daily_distance AS (
    SELECT date_key, driver_key, SUM(distance_km) AS distance_km,
           SUM(fuel_consumed_l) AS fuel_consumed_l,
           COUNT(*) FILTER (WHERE dq_status = 'accepted') AS accepted_events
    FROM fact_telematics
    GROUP BY date_key, driver_key
), daily_penalties AS (
    SELECT date_key, driver_key, SUM(penalty_points) AS penalty_points,
           COUNT(*) FILTER (WHERE signature_type = 'harsh_braking') AS harsh_braking_count,
           COUNT(*) FILTER (WHERE signature_type = 'harsh_acceleration') AS harsh_acceleration_count,
           COUNT(*) FILTER (WHERE signature_type = 'overspeed') AS overspeed_count
    FROM driving_signature_episodes
    GROUP BY date_key, driver_key
)
SELECT d.local_date, dr.driver_id, dr.display_name,
       dd.distance_km, dd.fuel_consumed_l,
       dd.distance_km / NULLIF(dd.fuel_consumed_l, 0) AS km_per_l,
       dd.accepted_events,
       COALESCE(dp.harsh_braking_count, 0) AS harsh_braking_count,
       COALESCE(dp.harsh_acceleration_count, 0) AS harsh_acceleration_count,
       COALESCE(dp.overspeed_count, 0) AS overspeed_count,
       COALESCE(dp.penalty_points, 0) AS penalty_points,
       CASE WHEN dd.distance_km >= 10
            THEN GREATEST(0, 100 - 100.0 * COALESCE(dp.penalty_points, 0) / dd.distance_km)
            ELSE NULL
       END AS score
FROM daily_distance dd
JOIN dim_date d USING (date_key)
JOIN dim_driver dr USING (driver_key)
LEFT JOIN daily_penalties dp USING (date_key, driver_key);

-- ============================================================================
-- DATA QUALITY AUDIT & RECONCILIATION TABLES
-- ============================================================================

CREATE TABLE IF NOT EXISTS dq_runs (
    run_id TEXT PRIMARY KEY,
    interval_start TIMESTAMPTZ NOT NULL,
    interval_end TIMESTAMPTZ NOT NULL,
    extracted_count BIGINT NOT NULL,
    accepted_count BIGINT NOT NULL,
    quarantined_count BIGINT NOT NULL,
    duplicate_count BIGINT NOT NULL,
    completed_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS dq_rule_metrics (
    run_id TEXT NOT NULL REFERENCES dq_runs(run_id) ON DELETE CASCADE,
    rule_name TEXT NOT NULL,
    injected_count BIGINT,
    detected_count BIGINT NOT NULL,
    true_positive_count BIGINT DEFAULT 0,
    false_positive_count BIGINT,
    false_negative_count BIGINT DEFAULT 0,
    precision_pct DOUBLE PRECISION,
    recall_pct DOUBLE PRECISION,
    PRIMARY KEY (run_id, rule_name)
);

CREATE TABLE IF NOT EXISTS dq_audit (
    audit_id BIGSERIAL PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES dq_runs(run_id) ON DELETE CASCADE,
    event_id TEXT,
    rule_name TEXT NOT NULL,
    action TEXT NOT NULL,
    reason TEXT NOT NULL,
    UNIQUE (run_id, event_id, rule_name)
);
