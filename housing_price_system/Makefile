COMPOSE = docker compose --env-file infra/.env.web -f infra/docker-compose.web.yml
COMPOSE_EXAMPLE = docker compose --env-file infra/.env.web.example -f infra/docker-compose.web.yml

.PHONY: web-env web-config web-up web-down web-logs web-ps web-clean

web-env:
	@if [ ! -f infra/.env.web ]; then cp infra/.env.web.example infra/.env.web; fi
	@echo "Created/checked infra/.env.web"

web-config:
	$(COMPOSE_EXAMPLE) config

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

