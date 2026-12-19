FROM debian:bookworm

RUN apt update -y && apt install curl pip python3.11-venv -y && mkdir /workspace

RUN python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install uv  && uv pip install -U  sentence-transformers chromadb snowballstemmer watchdog

WORKDIR /workspace

COPY * .

RUN mkdir /target

CMD ["sh", "script.sh"]
