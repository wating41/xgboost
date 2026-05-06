CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS city (
    city_id TEXT PRIMARY KEY,
    city_name TEXT NOT NULL,
    province TEXT NOT NULL,
    city_tier TEXT,
    population NUMERIC,
    gdp NUMERIC,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS city_yearly_stat (
    city_id TEXT NOT NULL REFERENCES city(city_id),
    stat_year INTEGER NOT NULL,
    resident_population NUMERIC,
    resident_population_delta NUMERIC,
    births NUMERIC,
    deaths NUMERIC,
    natural_population_growth NUMERIC,
    estimated_net_inflow NUMERIC,
    estimated_net_inflow_rate NUMERIC,
    urban_population NUMERIC,
    urbanization_rate NUMERIC,
    new_urban_jobs NUMERIC,
    gdp NUMERIC,
    gdp_growth_rate NUMERIC,
    gdp_per_capita NUMERIC,
    disposable_income NUMERIC,
    new_home_price_growth_rate NUMERIC,
    second_hand_home_price_growth_rate NUMERIC,
    residential_sales_area NUMERIC,
    source TEXT,
    source_url TEXT,
    published_date DATE,
    raw_payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (city_id, stat_year)
);

CREATE INDEX IF NOT EXISTS idx_city_yearly_stat_year ON city_yearly_stat(stat_year);

CREATE TABLE IF NOT EXISTS district (
    district_id TEXT PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    district_name TEXT NOT NULL,
    boundary_geom geometry(MultiPolygon, 4326),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS business_area (
    area_id TEXT PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    district_id TEXT REFERENCES district(district_id),
    area_name TEXT NOT NULL,
    area_type TEXT,
    boundary_geom geometry(MultiPolygon, 4326),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS community (
    community_id TEXT PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    district_id TEXT REFERENCES district(district_id),
    area_id TEXT REFERENCES business_area(area_id),
    community_name TEXT NOT NULL,
    aliases TEXT[],
    address TEXT,
    lng NUMERIC,
    lat NUMERIC,
    geom geometry(Point, 4326),
    build_year INTEGER,
    developer TEXT,
    property_company TEXT,
    property_fee NUMERIC,
    plot_ratio NUMERIC,
    green_ratio NUMERIC,
    source TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_community_city ON community(city_id);
CREATE INDEX IF NOT EXISTS idx_community_area ON community(area_id);
CREATE INDEX IF NOT EXISTS idx_community_geom ON community USING gist(geom);

CREATE TABLE IF NOT EXISTS housing_transaction (
    transaction_id TEXT PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    community_id TEXT REFERENCES community(community_id),
    source TEXT NOT NULL,
    source_url TEXT,
    deal_date DATE NOT NULL,
    deal_total_price NUMERIC,
    deal_unit_price NUMERIC NOT NULL,
    area_sqm NUMERIC NOT NULL,
    layout_text TEXT,
    room_count INTEGER,
    bathroom_count INTEGER,
    floor_text TEXT,
    floor_no INTEGER,
    total_floor INTEGER,
    floor_ratio NUMERIC,
    orientation TEXT,
    decoration TEXT,
    has_elevator BOOLEAN,
    build_year INTEGER,
    raw_payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_housing_transaction_city_date ON housing_transaction(city_id, deal_date);
CREATE INDEX IF NOT EXISTS idx_housing_transaction_community_date ON housing_transaction(community_id, deal_date);
CREATE INDEX IF NOT EXISTS idx_housing_transaction_unit_price ON housing_transaction(deal_unit_price);

CREATE TABLE IF NOT EXISTS listing_snapshot (
    listing_id TEXT,
    snapshot_date DATE NOT NULL,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    community_id TEXT REFERENCES community(community_id),
    source TEXT NOT NULL,
    source_url TEXT,
    listing_total_price NUMERIC,
    listing_unit_price NUMERIC,
    listing_days INTEGER,
    price_cut_count INTEGER,
    price_cut_ratio NUMERIC,
    raw_payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (listing_id, snapshot_date)
);

CREATE TABLE IF NOT EXISTS poi (
    poi_id TEXT PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    source TEXT NOT NULL,
    poi_name TEXT NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT,
    address TEXT,
    lng NUMERIC,
    lat NUMERIC,
    geom geometry(Point, 4326),
    raw_payload JSONB,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_poi_city_category ON poi(city_id, category);
CREATE INDEX IF NOT EXISTS idx_poi_geom ON poi USING gist(geom);

CREATE TABLE IF NOT EXISTS community_feature (
    community_id TEXT NOT NULL REFERENCES community(community_id),
    feature_date DATE NOT NULL,
    features JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (community_id, feature_date)
);

CREATE TABLE IF NOT EXISTS market_monthly_stat (
    stat_id BIGSERIAL PRIMARY KEY,
    city_id TEXT NOT NULL REFERENCES city(city_id),
    area_id TEXT REFERENCES business_area(area_id),
    community_id TEXT REFERENCES community(community_id),
    stat_month DATE NOT NULL,
    avg_unit_price NUMERIC,
    median_unit_price NUMERIC,
    transaction_count INTEGER,
    listing_count INTEGER,
    median_listing_days NUMERIC,
    avg_discount_ratio NUMERIC,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (city_id, area_id, community_id, stat_month)
);

CREATE TABLE IF NOT EXISTS model_registry (
    model_version TEXT PRIMARY KEY,
    model_level TEXT NOT NULL,
    city_id TEXT,
    area_id TEXT,
    algorithm TEXT NOT NULL,
    target_name TEXT NOT NULL,
    feature_config JSONB NOT NULL,
    metrics JSONB,
    artifact_uri TEXT,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS model_prediction (
    prediction_id BIGSERIAL PRIMARY KEY,
    model_version TEXT REFERENCES model_registry(model_version),
    transaction_id TEXT REFERENCES housing_transaction(transaction_id),
    predicted_unit_price NUMERIC NOT NULL,
    actual_unit_price NUMERIC,
    abs_error NUMERIC,
    pct_error NUMERIC,
    explanation JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
