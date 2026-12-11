# AgriVibe single-container deployment

The root `compose.yaml` builds and runs FieldSat, the AgriVibe backend, and the
Gradio frontend in one container. It starts the frontend first so Render can
route its public port, then starts FieldSat and the backend, waiting for each
HTTP endpoint before starting the dependent service.

For Render, the container binds the Gradio frontend to `0.0.0.0` on Render's
`PORT` (default 10000), so the service URL opens the chat UI. Locally, it
defaults to port 7860.

Before starting, put shared service settings in the root `.env` file. At minimum,
the backend needs `OPENAI_API_KEY`,
`PINECONE_API_KEY`, and `DATABASE_URL`. Start the stack from this directory:

```sh
docker compose up --build
```

Open the frontend at <http://localhost:7860>. The backend API is available at
<http://localhost:8000>, and the MCP endpoint at <http://localhost:8001/mcp>.
FieldSat runs in demo mode by default (`AGRIVIBE_MCP_DEMO=1`).
