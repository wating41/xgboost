# 字段字典 V0.1

## 标识字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `city_id` | string | 城市编码，优先使用行政区划代码 |
| `district_id` | string | 行政区编码 |
| `area_id` | string | 板块/商圈 ID |
| `community_id` | string | 小区标准 ID |
| `transaction_id` | string | 成交记录 ID |

## 成交字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `deal_date` | date | 成交日期 |
| `deal_total_price` | numeric | 成交总价，单位：万元 |
| `deal_unit_price` | numeric | 成交单价，单位：元/㎡ |
| `source` | string | 数据来源 |
| `source_url` | string | 原始链接 |

## 房屋属性

| 字段 | 类型 | 说明 |
|---|---|---|
| `area_sqm` | numeric | 建筑面积，单位：㎡ |
| `layout_text` | string | 原始户型文本 |
| `room_count` | integer | 室数 |
| `bathroom_count` | integer | 卫生间数 |
| `floor_text` | string | 原始楼层文本 |
| `floor_no` | integer | 所在楼层 |
| `total_floor` | integer | 总楼层 |
| `floor_ratio` | numeric | 所在楼层 / 总楼层 |
| `orientation` | string | 朝向 |
| `orientation_score` | numeric | 朝向评分 |
| `decoration` | string | 装修状态 |
| `decoration_score` | numeric | 装修评分 |
| `has_elevator` | boolean | 是否有电梯 |
| `build_year` | integer | 建成年份 |
| `age` | numeric | 房龄 |

## 小区与空间锚点

| 字段 | 类型 | 说明 |
|---|---|---|
| `community_median_price_180d` | numeric | 同小区近 180 天成交中位价 |
| `community_median_price_365d` | numeric | 同小区近 365 天成交中位价 |
| `nearby_community_median_price_500m` | numeric | 周边 500m 小区成交中位价 |
| `area_month_avg_price` | numeric | 板块月度均价 |
| `city_month_avg_price` | numeric | 城市月度均价 |

## 城市宏观与人口流入

| 字段 | 类型 | 说明 |
|---|---|---|
| `resident_population` | numeric | 年末常住人口，单位：万人 |
| `resident_population_delta` | numeric | 常住人口较上年增量，单位：万人 |
| `births` | numeric | 出生人口，单位：万人 |
| `deaths` | numeric | 死亡人口，单位：万人 |
| `natural_population_growth` | numeric | 自然增长人口，出生人口 - 死亡人口，单位：万人 |
| `estimated_net_inflow` | numeric | 机械人口流入估算，常住人口增量 - 自然增长人口，单位：万人 |
| `estimated_net_inflow_rate` | numeric | 机械人口流入率，`estimated_net_inflow / 上年常住人口` |
| `urban_population` | numeric | 城镇人口，单位：万人 |
| `urbanization_rate` | numeric | 城镇化率 |
| `new_urban_jobs` | numeric | 城镇新增就业，单位：万人 |
| `gdp` | numeric | 地区生产总值，单位：亿元 |
| `gdp_growth_rate` | numeric | GDP 同比增速 |
| `gdp_per_capita` | numeric | 人均 GDP，单位：元 |
| `new_home_price_growth_rate` | numeric | 新建商品住宅销售价格同比 |
| `second_hand_home_price_growth_rate` | numeric | 二手住宅销售价格同比 |

## 空间特征

| 字段 | 类型 | 说明 |
|---|---|---|
| `metro_dist_m` | numeric | 最近地铁站距离 |
| `mall_count_3km` | integer | 3km 内购物中心数 |
| `restaurant_count_500m` | integer | 500m 内餐饮数 |
| `school_count_1km` | integer | 1km 内学校数 |
| `key_school_dist_m` | numeric | 最近重点学校距离 |
| `hospital_dist_m` | numeric | 最近医院距离 |
| `tier3_hospital_dist_m` | numeric | 最近三甲医院距离 |
| `park_dist_m` | numeric | 最近公园距离 |
| `office_count_1km` | integer | 1km 内写字楼数量 |
