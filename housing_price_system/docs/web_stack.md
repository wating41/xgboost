# Web 管理栈

本项目使用成熟开源 Web 项目承接模型实验、数据看板和任务调度，不在第一阶段自研完整后台。

## 组件

| 组件 | 地址 | 用途 |
|---|---|---|
| PostGIS | `localhost:55432` | 业务数据库，存放小区、成交、POI、特征、预测结果 |
| MLflow | `http://localhost:5001` | 模型实验、指标、参数、模型版本和 artifact |
| Superset | `http://localhost:8088` | 房价趋势、板块成交、小区分布、误差分析看板 |
| Prefect | `http://localhost:4200` | 数据采集、特征计算、训练任务调度 |
| Portal | `http://localhost:8090` | 统一入口页 |

## 启动

```bash
cd /Users/uhi/Documents/work_code/C/xgboost/housing_price_system

# 1. 生成本地 Web 环境变量
make web-env

# 2. 检查 docker compose 配置
make web-config

# 3. 启动 Web 管理栈
make web-up

# 4. 查看服务状态
make web-ps
```

默认账号：

```text
Superset: admin / admin
```

首次启动会下载镜像并初始化数据库，可能需要几分钟。

如果是首次启动或 Superset 连接 PostgreSQL 报驱动错误，先构建本地 Superset 镜像：

```bash
make web-build
make web-up
```

本地 Superset 镜像会预装 `psycopg2-binary`，用于连接 PostGIS。

Compose 项目名固定为 `housing-price-system`，容器名为：

- `housing-postgis`
- `housing-mlflow`
- `housing-superset`
- `housing-prefect`
- `housing-portal`

## 体验闭环

启动后先打开统一入口：

```text
http://localhost:8090
```

再执行一条 MLflow 样例实验：

```bash
make demo-mlflow
```

打开 `http://localhost:5001`，进入 `housing_xian_l3_demo` experiment，可以看到一条西安 L3 模型样例 run，包括参数、MAE、MAPE、R2 和 artifact。

再执行一条 Prefect 样例流程：

```bash
make demo-prefect
```

打开 `http://localhost:4200`，可以看到本地 flow 运行记录。若本地没有安装 `prefect`，该命令会提示缺少依赖，不影响 Web 栈启动。

## 关闭

```bash
make web-down
```

如果要删除所有本地 Web 数据卷：

```bash
make web-clean
```

## 数据库连接信息

本地 PostGIS 默认连接信息：

```text
host: localhost
port: 55432
database: housing_price
username: housing
password: housing
```

容器内部连接 PostGIS 时使用：

```text
host: postgis
port: 5432
database: housing_price
username: housing
password: housing
```

## Superset 连接 PostGIS

在 Superset 里添加数据库时，可以使用 SQLAlchemy URI：

```text
postgresql+psycopg2://housing:housing@postgis:5432/housing_price
```

如果镜像缺少 PostgreSQL 驱动，后续可以改为自定义 Superset 镜像安装 `psycopg2-binary`。

第一批 SQL 模板见：

```text
docs/superset_queries.sql
```

## MLflow 使用方式

训练脚本后续会设置：

```bash
export MLFLOW_TRACKING_URI=http://localhost:5001
```

然后记录：

- 模型层级：L3 西安、L4 高新三期等。
- 数据版本。
- 特征版本。
- XGBoost/LightGBM 参数。
- MAE、MAPE、R2、误差分组指标。
- 模型文件和 SHAP 输出。

## Prefect 使用方式

Prefect 第一阶段用于登记和调度：

- 高德小区地理编码。
- POI 批量采集。
- 训练宽表生成。
- L3/L4 模型训练。

后续会把 `housing_price_system/scripts/cli.py` 的命令包装成 Prefect flow。
