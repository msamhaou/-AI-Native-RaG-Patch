# Index Studio

Index Studio is the React dashboard for the codebase embedding index. It displays
the configured embedding model, total indexed chunks, per-file chunk counts and
shares, and Markdown-rendered source chunks.

Run the services from the repository root:

```sh
docker compose up --build
```

Open [http://localhost:3000](http://localhost:3000). The Vite dev server proxies
`/api/status` and `/api/files` to the FastAPI service, so browser requests stay
same-origin. The `frontend/src` directory is bind-mounted into the container;
source edits trigger Vite hot reload without rebuilding the image.
