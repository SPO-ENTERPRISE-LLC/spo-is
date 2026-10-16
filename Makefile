COMPOSE = docker compose -f deploy/docker/docker-compose.yml

.PHONY: up down logs restart reset test-edu test-auth

up:       
	$(COMPOSE) up --build -d

down:      
	$(COMPOSE) down

reset:    
	$(COMPOSE) down -v

logs:
	$(COMPOSE) logs -f

logs-auth:
	$(COMPOSE) logs -f auth-api

logs-edu:
	$(COMPOSE) logs -f education-api

restart:
	$(COMPOSE) restart auth-api education-api

test-edu:      
	$(COMPOSE) --env-file services/education/.env exec education-api bash scripts/api_test.sh

test-auth:      
	$(COMPOSE) exec auth-api bash services/auth/scripts/api_test.sh
