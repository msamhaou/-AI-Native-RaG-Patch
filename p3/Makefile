


all: up


build:
	podman compose build

makedir:
	mkdir -p /goinfre/msamhaou/chroma_data
up: makedir
	podman compose up -d

down:
	podman compose down

recreate: makedir
	podman compose up -d --build --force-recreate

prune:
	podman system prune -f

clear:
	podman compose down -v
	podman system prune -f

phony: all build up down recreate prune clear