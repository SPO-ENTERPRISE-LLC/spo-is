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
	$(COMPOSE) exec education-api bash services/education/scripts/api_test.sh
