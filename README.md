# AgriVibe (An Industrial Grade Multi-agent RAG System)

AgriVibe is a farm advisory application for Sri Lankan farmers. This repository
brings together three services that are maintained as separate projects and
runs them inside a single Docker container. The goal is to reduce deployment
costs by operating one deployable service instead of hosting and paying for
three separate application services.

The services still run as separate processes inside the container and
communicate over HTTP. PostgreSQL and Pinecone remain external services.

## External services

- [Neon](https://neon.com/) hosts the PostgreSQL database used to persist
  conversations, farmer memory, and agent state.
- [Pinecone](https://www.pinecone.io/) stores document vectors used by the
  backend to retrieve relevant agricultural guidance.
- [Langfuse](https://langfuse.com/) provides optional tracing and observability
  for backend and agent runs. Configure its public and secret keys to enable it;
  AgriVibe can run without Langfuse.

## MCP data sources and geospatial standards

The FieldSat MCP service uses these sources and standards to build field
evidence:

- [Open-Meteo Forecast API](https://api.open-meteo.com/v1/forecast) supplies
  hourly precipitation and relative humidity history and forecasts for
  registered fields.
- [Copernicus Earth Observation](https://eu-space.europa.eu/earth-observation/copernicus)
  provides the satellite data used by the MCP service. FieldSat requests
  Sentinel-2 L2A statistics from Copernicus Data Space to report NDVI and data
  quality for registered fields.
- [Open Geospatial Consortium (OGC)](https://www.ogc.org/) develops open
  geospatial standards. FieldSat uses the OGC WGS 84 / EPSG:4326 CRS identifier
  when submitting field geometries to the Copernicus Statistics API; OGC is a
  standards reference here, not a runtime data provider.

## Services

| Service | Role | Project README |
| --- | --- | --- |
| FieldSat MCP server | Provides field-level satellite vegetation measurements and weather context to the backend. | [agrivibe-mcp-server/README.md](agrivibe-mcp-server/README.md) |
| AgriVibe backend | FastAPI application that coordinates advisory agents, searches agricultural documents, and stores conversations and farmer memory. | [agrivibe-backend-server/README.md](agrivibe-backend-server/README.md) |
| Gradio frontend | Web chat interface used by farmers to ask questions and view conversations. | [agrivibe-gradio-frontend/README.md](agrivibe-gradio-frontend/README.md) |

Each service has its own README with service-specific setup, development, and
configuration instructions. The root [DEPLOYMENT.md](DEPLOYMENT.md) covers the
combined Docker deployment.

## Run the combined container locally

Install Docker and Docker Compose, then create a root `.env` file with the
settings required by the backend. At minimum, configure:

- `OPENAI_API_KEY`
- `PINECONE_API_KEY`
- `DATABASE_URL`

Start the application from the repository root:

```sh
docker compose up --build
```

The container starts the frontend, FieldSat MCP server, and backend, and waits
for each service to become available. FieldSat uses demo mode by default.

| Component | Local URL |
| --- | --- |
| AgriVibe web interface | <http://localhost:7860> |
| Backend API and docs | <http://localhost:8000/docs> |
| Backend health check | <http://localhost:8000/health> |
| FieldSat MCP endpoint | <http://localhost:8001/mcp> |

## Deploy to Render

Deploy this repository as a Docker web service. The entrypoint binds the Gradio
frontend to Render's `PORT` on `0.0.0.0`; Render's default port is 10000. The
MCP server and backend run on internal container ports 8001 and 8000.

Add the required backend settings in the Render service's environment
configuration. Local `.env` files are not automatically available to Render.
Use a reachable PostgreSQL connection string for `DATABASE_URL`.

## Repository layout

```text
.
├── .github/workflows/            # Service CI workflows
├── agrivibe-mcp-server/          # FieldSat MCP service and its README
├── agrivibe-backend-server/      # FastAPI backend and its README
├── agrivibe-gradio-frontend/     # Gradio UI and its README
├── docker/entrypoint.sh          # Starts and monitors all three processes
├── docs/                         # Additional project documentation
├── .env.example                  # Root environment configuration template
├── compose.yaml                  # Local single-container deployment
├── Dockerfile                    # Builds the combined image
├── DEPLOYMENT.md                 # Combined deployment notes
└── README.md                     # Project overview and local run instructions
```

## Web Site URL - Live 

- **AgriVibe (Production) :** <https://agrivibe.onrender.com/>
  
Copyright (c) 2026 D.K.C.N Gomes
Created for [AI Engineer (GenAI 3.0)], [STEMLINK].
All rights reserved. No permission is granted to reuse or redistribute this work.
