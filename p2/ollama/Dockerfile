FROM debian:bookworm

RUN apt-get update && apt-get install -y python3 python3-pip curl zstd

RUN curl -fsSL https://ollama.com/install.sh | sh

COPY script.sh /script.sh
RUN chmod +x /script.sh

ENTRYPOINT ["/script.sh"]