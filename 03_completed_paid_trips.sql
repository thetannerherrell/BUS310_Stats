-- 03_completed_paid_trips.sql
-- Stream B: Completed & Successfully Paid Trips (n = 16,359)
-- Used for Branch 1A (Gross Fare), Branch 1B (OLS Regression), and Branch 2 (Unit Economics)
SELECT
    t.trip_id,
    t.requested_at,
    t.distance_km,
    t.duration_mins,
    t.surge_multiplier,
    t.total_fare,
    t.payment_method,
    lp.zone_type AS pickup_zone,
    ld.zone_type AS dropoff_zone,
    lp.city AS city,
    CASE
        WHEN lp.zone_type = 'airport' OR ld.zone_type = 'airport' THEN 'Airport'
        ELSE 'Non-Airport'
    END AS is_airport,
    (t.total_fare / t.distance_km) AS rev_per_km,
    (t.total_fare / t.duration_mins) AS rev_per_min,
    r.rating AS rider_rating,
    r.total_trips AS rider_total_trips,
    d.rating AS driver_rating
FROM trips t
JOIN locations lp ON t.pickup_location_id = lp.location_id
JOIN locations ld ON t.dropoff_location_id = ld.location_id
JOIN payments p ON t.trip_id = p.trip_id
LEFT JOIN riders r ON t.rider_id = r.rider_id
LEFT JOIN drivers d ON t.driver_id = d.driver_id
WHERE t.status = 'completed'
  AND p.status = 'success';
