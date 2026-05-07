# 全国房价预测系统 TODO 计划

> 目标：基于《全国房价预测系统_融合落地方案_V1.1》，先完成“西安 L3 城市模型 + 高新三期 L4 板块子模型”的 MVP 闭环，再扩展到城市群与全国模型。

## 0. 当前共识

- 全国化不是复制单板块模型，而是建设统一数据标准、特征标准、训练流程和评估框架。
- 最终模型体系采用 L1 全国基础模型、L2 城市群模型、L3 城市精调模型、L4 热门板块子模型。
- 落地顺序反过来执行：先做西安 L3 和高新三期 L4，再做关中/代表城市 L2，最后做全国 L1。
- 第一阶段不追求全国覆盖，先把西安数据、特征、模型、解释、评估完整跑通。

## 1. Phase 0：项目骨架与技术决策

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 确认当前仓库是否作为房价系统主仓库，还是另建新仓库 | 仓库策略 | 明确代码目录和后续提交位置 |
| P0 | 确定技术栈版本 | Python、PostgreSQL/PostGIS、XGBoost/LightGBM、FastAPI 版本清单 | 本地开发环境可复现 |
| P0 | 设计目录结构 | `data_pipeline/`、`features/`、`models/`、`api/`、`configs/`、`docs/` | 目录职责清晰 |
| P0 | 建立配置规范 | `.env.example`、城市配置、数据源配置、模型配置 | 敏感信息不入库 |
| P1 | 建立任务运行方式 | Makefile / task runner / CLI 入口 | 采集、特征、训练、评估可用命令启动 |

## 2. Phase 1：西安数据底座

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 设计 PostgreSQL + PostGIS Schema | `city`、`district`、`business_area`、`community`、`housing_transaction` 等表 | 能表达城市-板块-小区-成交四级结构 |
| P0 | 建立西安行政区与板块基础数据 | 西安 `district`、`business_area` 初版 | 高新、曲江、经开、浐灞、长安等板块可识别 |
| P0 | 建立小区标准库 | `community` 表 | 小区名、地址、坐标、行政区、板块可归一 |
| P0 | 采集/导入西安成交数据 | `housing_transaction` 表 | 至少 5,000–10,000 条可训练样本 |
| P0 | 建立数据来源方案 | 数据源分层、获取方式、可信度、更新频率 | 清楚回答“数据从哪里来” |
| P0 | 导入城市人口流入数据 | `city_yearly_stat` 表 | 支持常住人口增量、估算净流入、流入率 |
| P0 | 房源字段标准化 | 面积、户型、楼层、朝向、装修、电梯、建成年份 | 异常值和缺失值有统一规则 |
| P1 | 采集挂牌快照 | `listing_snapshot` 表 | 支持挂牌周期、降价次数、折扣率特征 |
| P1 | 建立数据质量报告 | 缺失率、异常率、重复率、小区匹配率 | 每次导入可生成质量摘要 |

## 3. Phase 1：空间与市场特征

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 接入高德 POI 数据 | `poi` 表 | 地铁、商业、学校、医院、公园、产业园分类可用 |
| P0 | 计算基础距离特征 | `community_feature` 表 | 最近地铁、医院、公园、商场等距离可计算 |
| P0 | 计算多圈层 POI 特征 | 300m、500m、1km、3km、5km 统计 | 商业、餐饮、便利店、学校等计数可用 |
| P0 | 计算空间锚点特征 | 同小区中位价、周边小区均价、板块均价 | 训练样本无未来数据泄漏 |
| P0 | 计算市场月度特征 | `market_monthly_stat` 表 | 城市/板块月均价、成交量、折扣率可用 |
| P1 | 通勤时间特征 | 到主中心、产业中心、商圈的驾车/公交耗时 | 可先用距离兜底 |
| P1 | 教育资源等级 | 学校白名单、重点学校距离、学区等级 | 支持人工维护和版本字段 |

## 4. Phase 1：西安 L3 城市模型

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 建立训练数据集生成脚本 | 训练宽表 | 特征、标签、样本时间切分清楚 |
| P0 | 建立 XGBoost 基线模型 | L3 西安模型 | 可输出单价预测 |
| P0 | 做时间外样本验证 | 训练集/测试集按时间切分 | 避免随机切分导致乐观评估 |
| P0 | 输出核心评估指标 | MAE、MAPE、R²、误差≤5%/10% 占比 | MVP：MAPE < 12%–15% |
| P0 | 分组误差分析 | 按板块、价格段、面积段、月份 | 无明显系统性偏差 |
| P1 | 引入 LightGBM 对照 | LGBM 基线 | 比较速度与精度 |
| P1 | 引入 Optuna 调参 | 调参报告 | 优于默认参数基线 |

## 5. Phase 1：高新三期 L4 板块子模型

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 定义高新三期板块边界 | L4 样本筛选规则 | CID/丝路科学城相关小区可识别 |
| P0 | 训练高新三期子模型 | L4 模型 | 与 L3 城市模型同口径对比 |
| P0 | 对比 L4 vs L3 精度 | 对比报告 | L4 MAE 降幅 > 30% 则建议推广子模型 |
| P0 | 检查高价段误差 | 3万+ 房源专项分析 | 判断是否需要豪宅子模型 |
| P1 | 输出板块因子解释 | 高新三期 SHAP 全局分析 | 产业、交通、学区、空间锚点贡献合理 |

## 6. Phase 1：解释报告与估价输出

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P0 | 集成 SHAP | 全局重要性、单样本贡献 | 每次预测可解释 |
| P0 | 设计估价输出结构 | 预测单价、总价、价格区间、置信说明 | API 和报告共用同一结构 |
| P1 | 生成单套房源估价报告 | Markdown/HTML 报告 | 包含正向/负向 Top 因子 |
| P1 | 加入同小区/同板块对比 | 对比表 | 用户能理解“为什么是这个价” |
| P2 | 可视化板块热力图 | 地图/GeoJSON 输出 | 后续前端可接入 |

## 7. Phase 1：服务化原型

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P1 | 建立 FastAPI 服务 | `/predict`、`/explain`、`/health` | 本地可调用 |
| P1 | 模型加载与版本管理 | 模型注册与加载模块 | 支持指定模型版本 |
| P1 | Redis 热点缓存 | 热门小区/板块缓存 | 重复请求响应更快 |
| P2 | 简易管理页面 | 查看模型、样本、预测记录 | 内部调试可用 |

## 8. Phase 2：城市群扩展

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P1 | 接入关中城市群 | 咸阳、宝鸡、渭南、铜川 | 验证 L2 城市群模型 |
| P1 | 接入代表城市 | 成都、郑州、武汉、杭州等 | 覆盖不同城市类型 |
| P1 | 训练 L2 城市群模型 | 关中/代表城市群模型 | 新城市冷启动优于纯城市均值 |
| P1 | 建立城市宏观特征 | GDP、人口、收入、LPR、政策标签 | 支持跨城市比较 |
| P2 | 比较迁移学习收益 | L2 vs 独立小样本模型 | 输出城市群扩展结论 |

## 9. Phase 3：全国基础模型

| 优先级 | TODO | 产出 | 验收 |
|---|---|---|---|
| P2 | 扩展多城市标准化数据 | 20–50 个城市起步 | 数据标准不因城市扩展而改变 |
| P2 | 训练 L1 全国基础模型 | 全国冷启动模型 | 新城市可用，不追求单城最优 |
| P2 | 建立模型路由 | L4 → L3 → L2 → L1 回退 | 任意输入能找到可用模型 |
| P2 | 引入 MLflow | 模型版本、参数、指标、数据版本 | 可回滚、可对比 |
| P3 | 自动化定期更新 | 月度数据更新、季度模型训练 | 全流程可调度 |

## 10. 第一阶段验收标准

| 类别 | MVP 合格 | 优化目标 |
|---|---|---|
| 西安全市模型 | MAPE < 12%–15% | MAE < 2,500 元/㎡，MAPE < 10% |
| 高新三期模型 | MAPE < 8%–10% | MAE < 1,500 元/㎡ |
| 拟合能力 | R² > 0.80 | R² > 0.88 |
| 排序能力 | 主要板块价格排序基本正确 | 小区/板块均价排序稳定 |
| 解释能力 | 输出 Top 正负因子 | 生成可读估价报告 |
| 稳定性 | 无明显板块系统偏差 | 按价格段、面积段、月份误差均衡 |

## 11. 近期推荐执行顺序

1. [x] 明确仓库策略：在当前仓库中使用 `housing_price_system/` 独立目录落地。
2. [x] 建立 `docs/`、`configs/`、`data_pipeline/`、`features/`、`models/`、`api/` 目录。
3. [x] 先写数据库 Schema 和字段字典。
4. [ ] 做西安小区标准库与成交数据导入。
5. 做空间特征和小区价格锚点。
6. 训练西安 L3 基线模型。
7. 训练高新三期 L4 子模型并对比。
8. 输出 SHAP 解释和估价报告样例。
9. 再决定是否进入关中城市群扩展。

## 12. 已完成工程落地记录

| 日期 | 内容 | 文件 |
|---|---|---|
| 2026-04-28 | 建立房价系统独立目录骨架 | `housing_price_system/README.md` |
| 2026-04-28 | 建立 PostgreSQL/PostGIS 初版 Schema | `housing_price_system/sql/001_init_schema.sql` |
| 2026-04-28 | 建立西安基础 seed 脚本 | `housing_price_system/sql/002_seed_xian_base.sql` |
| 2026-04-28 | 建立字段字典和数据质量规则 | `housing_price_system/docs/` |
| 2026-04-28 | 建立小区/成交 CSV 模板与 dry-run 校验入口 | `housing_price_system/docs/templates/`、`housing_price_system/data_pipeline/csv_import.py` |
| 2026-04-29 | 补充数据来源策略和人口流入宏观因子 | `housing_price_system/docs/data_source_strategy.md`、`housing_price_system/sql/001_init_schema.sql` |
| 2026-04-29 | 建立数据来源登记、采集任务表和高德 API 客户端骨架 | `housing_price_system/sql/003_collection_jobs.sql`、`housing_price_system/data_pipeline/amap_client.py` |
| 2026-04-29 | 增加小区高德地理编码任务入口和人工复核队列表 | `housing_price_system/data_pipeline/geocode_communities.py`、`housing_price_system/sql/003_collection_jobs.sql` |
| 2026-05-02 | 引入开源 Web 管理栈：MLflow、Superset、Prefect、PostGIS | `housing_price_system/infra/docker-compose.web.yml`、`housing_price_system/docs/web_stack.md` |
| 2026-05-07 | 增加体验入口 Portal、MLflow 样例实验、Prefect 样例流程、Superset SQL 模板 | `housing_price_system/portal/`、`housing_price_system/models/run_demo_mlflow.py`、`housing_price_system/flows/demo_flow.py`、`housing_price_system/docs/superset_queries.sql` |
| 2026-05-07 | 修复 Superset PostgreSQL 驱动和本地 demo 命令模块路径 | `housing_price_system/infra/superset/Dockerfile`、`housing_price_system/Makefile` |
