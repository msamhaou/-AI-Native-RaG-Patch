# Index Studio

HTMX and server-rendered EJS views for the local code index. Node 22 serves the HTML, Tailwind CSS, Lucide icons and HTMX scripts without a CDN.

Run `npm ci` and `npm run dev` for http://localhost:5173. The default API is http://localhost:8080. Set `API_URL` to change it. The existing Compose variable `VITE_API_PROXY_TARGET` is also supported. Rebuild CSS with `npm run build` after changing Tailwind classes.

From the parent directory, `docker compose up -d --build --no-deps --renew-anon-volumes frontend` replaces the old frontend and its anonymous dependency volume. The API must already be running. Open http://localhost:3000.

The dashboard uses GET /status and /files. Ask posts each question independently to /retriever/ask with query and top_k. The frontend server holds a one-use request ID for up to 60 seconds before the browser connects via SSE. The API returns raw text. The server renders sanitized Markdown as it arrives. Reloading clears the conversation. Use a single frontend process for this local setup.

Run `npm run lint` and `npm test` with Node 22. Tests use a temporary loopback API.
