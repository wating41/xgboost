INSERT INTO city (city_id, city_name, province, city_tier)
VALUES ('610100', '西安市', '陕西省', 'new_first_tier')
ON CONFLICT (city_id) DO UPDATE SET
    city_name = EXCLUDED.city_name,
    province = EXCLUDED.province,
    city_tier = EXCLUDED.city_tier,
    updated_at = now();

INSERT INTO district (district_id, city_id, district_name)
VALUES
    ('610100-yanta', '610100', '雁塔区'),
    ('610100-gaoxin', '610100', '高新区'),
    ('610100-qujiang', '610100', '曲江新区'),
    ('610100-jingkai', '610100', '经开区'),
    ('610100-chanba', '610100', '浐灞国际港'),
    ('610100-changan', '610100', '长安区'),
    ('610100-beilin', '610100', '碑林区'),
    ('610100-lianhu', '610100', '莲湖区'),
    ('610100-weiyang', '610100', '未央区'),
    ('610100-baqiao', '610100', '灞桥区')
ON CONFLICT (district_id) DO UPDATE SET
    district_name = EXCLUDED.district_name,
    updated_at = now();

INSERT INTO business_area (area_id, city_id, district_id, area_name, area_type)
VALUES
    ('610100-gaoxin-phase3', '610100', '610100-gaoxin', '高新三期', 'L4_candidate'),
    ('610100-qujiang-phase2', '610100', '610100-qujiang', '曲江二期', 'benchmark_area'),
    ('610100-ruanjianxincheng', '610100', '610100-gaoxin', '软件新城', 'benchmark_area'),
    ('610100-jingkai-fengcheng', '610100', '610100-jingkai', '经开凤城路', 'benchmark_area'),
    ('610100-hangtiancheng', '610100', '610100-changan', '航天城', 'benchmark_area')
ON CONFLICT (area_id) DO UPDATE SET
    district_id = EXCLUDED.district_id,
    area_name = EXCLUDED.area_name,
    area_type = EXCLUDED.area_type,
    updated_at = now();

INSERT INTO city_yearly_stat (
    city_id,
    stat_year,
    resident_population,
    resident_population_delta,
    births,
    deaths,
    natural_population_growth,
    estimated_net_inflow,
    estimated_net_inflow_rate,
    urban_population,
    urbanization_rate,
    new_urban_jobs,
    gdp,
    gdp_growth_rate,
    gdp_per_capita,
    new_home_price_growth_rate,
    second_hand_home_price_growth_rate,
    source,
    source_url,
    published_date
)
VALUES (
    '610100',
    2024,
    1316.76,
    8.94,
    11.35,
    10.30,
    1.05,
    7.89,
    0.0060,
    1059.07,
    0.8043,
    18.08,
    13317.78,
    0.046,
    101485,
    0.029,
    -0.056,
    '西安市统计局 2024 年国民经济和社会发展统计公报',
    'https://tjj.xa.gov.cn/tjsj/tjgb/tjgb/1911952493551058945.html',
    '2025-04-15'
)
ON CONFLICT (city_id, stat_year) DO UPDATE SET
    resident_population = EXCLUDED.resident_population,
    resident_population_delta = EXCLUDED.resident_population_delta,
    births = EXCLUDED.births,
    deaths = EXCLUDED.deaths,
    natural_population_growth = EXCLUDED.natural_population_growth,
    estimated_net_inflow = EXCLUDED.estimated_net_inflow,
    estimated_net_inflow_rate = EXCLUDED.estimated_net_inflow_rate,
    urban_population = EXCLUDED.urban_population,
    urbanization_rate = EXCLUDED.urbanization_rate,
    new_urban_jobs = EXCLUDED.new_urban_jobs,
    gdp = EXCLUDED.gdp,
    gdp_growth_rate = EXCLUDED.gdp_growth_rate,
    gdp_per_capita = EXCLUDED.gdp_per_capita,
    new_home_price_growth_rate = EXCLUDED.new_home_price_growth_rate,
    second_hand_home_price_growth_rate = EXCLUDED.second_hand_home_price_growth_rate,
    source = EXCLUDED.source,
    source_url = EXCLUDED.source_url,
    published_date = EXCLUDED.published_date,
    updated_at = now();
