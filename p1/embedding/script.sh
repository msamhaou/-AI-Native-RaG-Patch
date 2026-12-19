. /.venv/bin/activate

apt install -y netcat-openbsd

which python3

while ! nc -z chromadb 8000; do sleep 1; done

uv run main.py

uv run watcher.py

while true; do sleep 1; done