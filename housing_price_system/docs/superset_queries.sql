-- Superset SQL templates for the housing price system.
-- Connect Superset to:
-- postgresql+psycopg2://housing:housing@postgis:5432/housing_price

-- 1. City yearly macro and population inflow
SELECT
  c.city_name,
  s.stat_year,
  s.resident_population,
  s.resident_population_delta,
  s.estimated_net_inflow,
  s.estimated_net_inflow_rate,
  s.urbanization_rate,
  s.gdp,
  s.gdp_growth_rate
FROM city_yearly_stat s
JOIN city c ON c.city_id = s.city_id
ORDER BY s.stat_year DESC;

-- 2. Transaction trend by month
SELECT
  date_trunc('month', deal_date)::date AS deal_month,
  city_id,
  count(*) AS transaction_count,
  avg(deal_unit_price) AS avg_unit_price,
  percentile_cont(0.5) WITHIN GROUP (ORDER BY deal_unit_price) AS median_unit_price
FROM housing_transaction
GROUP BY 1, 2
ORDER BY 1 DESC;

-- 3. Communities waiting for geocode review
SELECT
  q.review_id,
  c.community_name,
  q.query_text,
  q.status,
  q.reason,
  q.created_at
FROM geocode_review_queue q
LEFT JOIN community c ON c.community_id = q.community_id
ORDER BY q.created_at DESC;

-- 4. Model prediction error overview
SELECT
  r.model_level,
  r.model_version,
  count(p.prediction_id) AS prediction_count,
  avg(p.abs_error) AS avg_abs_error,
  avg(p.pct_error) AS avg_pct_error
FROM model_prediction p
JOIN model_registry r ON r.model_version = p.model_version
GROUP BY 1, 2
ORDER BY prediction_count DESC;

