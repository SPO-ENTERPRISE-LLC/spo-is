COMPOSE = docker compose -f deploy/docker/docker-compose.yml --env-file services/education/.env

.PHONY: up down logs restart reset test

up:       
	$(COMPOSE) up --build -d

down:      
	$(COMPOSE) down

reset:    
	$(COMPOSE) down -v

logs:
	$(COMPOSE) logs -f api

restart:
	$(COMPOSE) restart api

test:
	docker compose -f deploy/docker/docker-compose.yml --env-file services/education/.env exec education-api bash scripts/api_test.sh