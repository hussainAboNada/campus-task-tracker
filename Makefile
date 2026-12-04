.PHONY: test build run stop logs

test:
	python3 -m unittest discover -s tests -v

build:
	docker compose build

run:
	docker compose up -d --build

stop:
	docker compose down

logs:
	docker compose logs --tail 50
