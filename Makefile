.PHONY: build up down logs clean

build:
	docker-compose -f docker-compose.dev.yml build

rebuild-front:
	docker compose build --no-cache frontend

rebuild-back:
	docker compose build --no-cache backend

current-bash-frontend:
	docker exec -it calorie-frontend-dev sh

current-bash-backend:
	docker exec -it calorie-backend-dev sh

current-linter-backend:
	docker exec -it calorie-backend-dev ruff  check --fix  .

up:
	docker-compose -f docker-compose.dev.yml up

down:
	docker-compose -f docker-compose.dev.yml down

logs:
	docker-compose -f docker-compose.dev.yml logs -f

	

# Для продакшена
build-prod:
	docker-compose build

up-prod:
	docker-compose up -d

down-prod:
	docker-compose down




