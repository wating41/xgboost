CREATE TABLE IF NOT EXISTS data_source (
    source_id TEXT PRIMARY KEY,
    source_name TEXT NOT NULL,
    source_type TEXT NOT NULL,
    trust_level INTEGER NOT NULL,
    base_url TEXT,
    enabled BOOLEAN NOT NULL DEFAULT true,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS collection_job (
    job_id BIGSERIAL PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES data_source(source_id),
    city_id TEXT REFERENCES city(city_id),
    job_type TEXT NOT NULL,
    target_name TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    checkpoint JSONB,
    result_summary JSONB,
    error_message TEXT,
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_collection_job_source_status
    ON collection_job(source_id, status);

CREATE INDEX IF NOT EXISTS idx_collection_job_city_type
    ON collection_job(city_id, job_type);

CREATE TABLE IF NOT EXISTS geocode_review_queue (
    review_id BIGSERIAL PRIMARY KEY,
    community_id TEXT REFERENCES community(community_id),
    city_id TEXT REFERENCES city(city_id),
    query_text TEXT NOT NULL,
    provider TEXT NOT NULL DEFAULT 'amap',
    status TEXT NOT NULL DEFAULT 'pending',
    candidate_payload JSONB,
    reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_geocode_review_queue_status
    ON geocode_review_queue(status);

INSERT INTO data_source (source_id, source_name, source_type, trust_level, base_url, notes)
VALUES
    ('lianjia', '链家/贝壳已成交', 'market_transaction', 5, 'https://xa.lianjia.com', '二手房成交核心来源，仅采集公开页面并限速。'),
    ('amap', '高德地图 API', 'poi_route_geocode', 5, 'https://restapi.amap.com', 'POI、地理编码、路线和通勤时间。'),
    ('xian_statistics', '西安市统计局', 'official_statistics', 5, 'https://tjj.xa.gov.cn', '统计公报、人口、GDP、就业、房地产市场。'),
    ('official_registration', '官方网签/备案', 'official_registration', 5, NULL, '城市网签和备案数据，按城市配置具体入口。'),
    ('anjuke', '安居客', 'market_listing', 3, 'https://xa.anjuke.com', '挂牌、小区和覆盖补充来源。')
ON CONFLICT (source_id) DO UPDATE SET
    source_name = EXCLUDED.source_name,
    source_type = EXCLUDED.source_type,
    trust_level = EXCLUDED.trust_level,
    base_url = EXCLUDED.base_url,
    notes = EXCLUDED.notes,
    updated_at = now();
