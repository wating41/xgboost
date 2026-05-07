# 全国房价预测系统

本目录用于承载全国房价预测系统的落地实现，与仓库原有 XGBoost 源码保持隔离。

## 当前阶段

Phase 0 / Phase 1 初始骨架：

- `docs/`：设计文档、字段字典、数据质量规则。
- `sql/`：PostgreSQL + PostGIS schema 和初始化脚本。
- `configs/`：城市、数据源、特征、模型配置。
- `data_pipeline/`：采集、清洗、导入、标准化流程。
- `features/`：空间特征、市场特征、训练宽表生成。
- `models/`：训练、评估、解释、模型路由。
- `api/`：估价服务原型。
- `scripts/`：本地任务入口。

## 第一阶段目标

先完成陕西省西安市的 L3 城市模型和高新三期 L4 板块子模型闭环：

1. 建立西安小区、板块、成交数据底座。
2. 计算 POI、距离、市场月度和空间锚点特征。
3. 训练西安全市 XGBoost 基线模型。
4. 训练高新三期板块子模型并与城市模型对比。
5. 输出 SHAP 解释和估价报告样例。

## 数据从哪里来

CSV 只是导入格式，真实数据来源按可信度分层管理：

- 官方统计公报/统计年鉴：城市人口、人口流入、GDP、就业、房地产开发销售等宏观因子。
- 官方网签/备案：新房成交和市场底座。
- 链家/贝壳已成交：二手房成交标签的主要来源。
- 安居客/58 等平台：挂牌、小区和覆盖盲区补充。
- 高德地图 API：POI、地理编码、路线和通勤时间。
- 人工维护：学区、重点学校、板块边界、产业锚点。

详见 `docs/data_source_strategy.md`。

采集任务和来源登记表见：

- `sql/003_collection_jobs.sql`
- `data_pipeline/sources.md`
- `data_pipeline/amap_client.py`

## 推荐运行顺序

```bash
# 1. 初始化数据库结构
psql "$DATABASE_URL" -f housing_price_system/sql/001_init_schema.sql

# 2. 查看项目任务入口
python -m housing_price_system.scripts.cli --help

# 3. 校验 CSV 模板
python -m housing_price_system.scripts.cli ingest csv communities \
  housing_price_system/docs/templates/communities.csv.example --dry-run

python -m housing_price_system.scripts.cli ingest csv city-yearly-stats \
  housing_price_system/docs/templates/city_yearly_stats.csv.example --dry-run

# 4. 使用高德 API 补齐小区坐标
python -m housing_price_system.scripts.cli ingest geocode-communities \
  --city-id 610100 --limit 20 --dry-run
```

## Web 管理栈

项目已引入开源 Web 管理栈：

- MLflow：模型实验、参数、指标、模型版本。
- Apache Superset：数据看板和误差分析。
- Prefect：采集、特征、训练任务调度。
- PostGIS：业务数据库。
- Portal：统一入口页。

启动入口：

```bash
cd housing_price_system
make web-env
make web-config
make web-build
make web-up
```

体验入口：

```text
http://localhost:8090
```

写入一条 MLflow 样例实验：

```bash
make demo-mlflow
```

运行一条 Prefect 样例流程：

```bash
make demo-prefect
```

详见 `docs/web_stack.md`。
