COMPOSE = docker compose --env-file infra/.env.web -f infra/docker-compose.web.yml
COMPOSE_EXAMPLE = docker compose --env-file infra/.env.web.example -f infra/docker-compose.web.yml
PYTHON ?= python3
PROJECT_ROOT := $(abspath ..)

.PHONY: web-env web-config web-up web-down web-logs web-ps web-clean demo-mlflow demo-prefect check

web-env:
	@if [ ! -f infra/.env.web ]; then cp infra/.env.web.example infra/.env.web; fi
	@echo "Created/checked infra/.env.web"

web-config:
	$(COMPOSE_EXAMPLE) config

web-build: web-env
	$(COMPOSE) build

web-up: web-env
	$(COMPOSE) up -d

web-down:
	$(COMPOSE) down

web-logs:
	$(COMPOSE) logs -f --tail=120

web-ps:
	$(COMPOSE) ps

web-clean:
	$(COMPOSE) down -v

demo-mlflow:
	cd .. && MLFLOW_TRACKING_URI=http://localhost:5001 $(PYTHON) -m housing_price_system.models.run_demo_mlflow

demo-prefect:
	$(COMPOSE) exec -T -e PREFECT_API_URL=http://localhost:4200/api -w /workspace prefect \
		python -m housing_price_system.flows.demo_flow

check:
	$(PYTHON) -m py_compile \
		data_pipeline/amap_client.py \
		data_pipeline/csv_import.py \
		data_pipeline/geocode_communities.py \
		models/run_demo_mlflow.py \
		flows/demo_flow.py \
		scripts/cli.py
	$(COMPOSE_EXAMPLE) config >/tmp/housing_price_compose_config.yml
	@echo "check ok"
