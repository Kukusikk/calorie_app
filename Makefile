.PHONY: build up down logs clean

build:
	docker-compose -f docker-compose.dev.yml build

current-bash-frontend:
	docker exec -it calorie-frontend-dev sh

current-bash-backend:
	docker exec -it calorie-backend-dev sh

up:
	docker-compose -f docker-compose.dev.yml up

up-build:
	docker-compose -f docker-compose.dev.yml up --build

down:
	docker-compose -f docker-compose.dev.yml down

logs:
	docker-compose -f docker-compose.dev.yml logs -f

clean:
	docker-compose -f docker-compose.dev.yml down -v
	docker system prune -f

# Для продакшена
build-prod:
	docker-compose build

up-prod:
	docker-compose up -d

down-prod:
	docker-compose down




