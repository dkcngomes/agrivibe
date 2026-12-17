<img src="assets/images/logo/agri_vibe.jpeg" alt="Project Logo" width="200" />

| AgriVibe | An Industrial Grade Multi-agent MCP RAG System |
| --- | --- |
| Maintained by | D.K.C.N Gomes |
| Year | 2026 |

# AgriVibe v 0.3.1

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

## Technology stack and system design

AgriVibe combines a farmer-facing web app, a persistent multi-agent API, a
retrieval system for agricultural documents, and a separate MCP service for
live field evidence. The services are independently developed and deployed as
separate processes, even though the production image packages them together.

| Layer | Technologies | How they are used |
| --- | --- | --- |
| Web interface | Python 3.12, Gradio 6, HTTPX | Provides the chat UI and conversation history. The UI calls the backend over HTTP and does not import backend code. |
| API | FastAPI, Pydantic Settings | Exposes the chat, farmer, conversation, document indexing, and search endpoints, with request validation and generated OpenAPI docs. |
| Agent orchestration | LangChain agents and middleware, LangGraph persistence | Coordinates the orchestrator and specialist agents for weather, field context, agricultural knowledge, and advisory tasks. Conversation state can continue across requests. |
| Document RAG | OpenAI chat and embedding models, `text-embedding-3-small`, Pinecone, `pypdf`, Pinecone hosted reranking | Parses and chunks PDFs, retrieves relevant passages by vector search, re-ranks candidates with a cross-encoder model, and returns answers with source citations. |
| Field evidence | FastMCP / MCP, Copernicus Sentinel-2 L2A, Open-Meteo | Exposes field registry resources and tools that report satellite vegetation measurements, data quality, rainfall, humidity, and forecasts. |
| Geospatial data | WGS 84 / EPSG:4326 | Represents registered field boundaries for satellite statistics requests. |
| Persistence | PostgreSQL, `psycopg` connection pool, LangGraph PostgreSQL checkpointer | Stores conversations, farmer memory, turn evidence, and agent checkpoints across service restarts. |
| Safety and monitoring | LangChain guardrail middleware, OpenAI moderation, Langfuse | Applies input checks, personal data redaction, tool-output filtering, model and tool call limits, fertilizer dose checks, and optional trace reporting. |
| Evaluation and delivery | Golden-set evaluation and LLM judging, pytest, Ruff, mypy, GitHub Actions, uv, Docker Compose | Runs service checks and conditional agent evaluations in CI; builds and runs all three services in one container for deployment. |

### Request and evidence flow

```mermaid
flowchart LR
    Farmer[Farmer] --> UI[Gradio frontend]
    UI -->|HTTP| API[FastAPI backend]
    API --> Orch[Agent orchestrator]
    Orch --> Knowledge[FieldOracle RAG]
    Orch --> Weather[Weather specialist]
    Orch --> Context[Farm context specialist]
    Orch --> Advisory[Advisory specialist]
    Knowledge --> Pinecone[(Pinecone vector search and reranking)]
    Weather --> MCP[FieldSat MCP server]
    Context --> MCP
    MCP --> Satellite[Copernicus Sentinel-2]
    MCP --> Meteo[Open-Meteo]
    API --> DB[(PostgreSQL conversations and agent state)]
    API -. optional traces .-> Langfuse[Langfuse]
```

The orchestrator gathers task-specific evidence through specialist tools. The
knowledge specialist retrieves cited passages from indexed documents; the
FieldSat specialists request field measurements through MCP. The backend
persists the conversation and evidence, applies safety checks, and returns a
structured response for the frontend to render. Langfuse tracing is optional
and masks configured personal data before traces are stored.

### Architecture diagram: extensions

The SafetyNet and Ask First extensions wrap the chat flow around the existing
orchestrator. Ask First can pause a decision question and save its clarification
state before any specialist runs. SafetyNet checks prompts and retrieved content,
then sanitizes the completed turn before it is stored or returned.

```mermaid
flowchart TD
    Farmer[Farmer] --> Chat[POST /chat]
    Chat --> Load[Validate thread and load conversation]
    Load --> Redact[Redact phone numbers and NICs]
    Redact --> AskFirst{Decision question missing field or problem?}

    AskFirst -->|Yes| SaveClarification[Save clarification state in PostgreSQL]
    SaveClarification --> Clarify[Return needs_clarification with thread ID]
    AskFirst -->|No or details complete| Override{Prompt override or extraction attempt?}

    Override -->|Yes| Refuse[Refuse and record prompt_override]
    Override -->|No| Moderation[Moderate sanitized prompt]
    Moderation -->|Flagged| Refuse
    Moderation -->|Allowed| Orchestrator[Agent orchestrator]

    Orchestrator --> FieldOracle[FieldOracle searches Pinecone]
    FieldOracle --> CleanDocs[Redact PII and remove instruction-like lines]
    CleanDocs --> Orchestrator
    Orchestrator --> Specialists[Weather, farm context, and advisory specialists]
    Specialists --> MCP[FieldSat MCP]
    MCP --> Orchestrator
    Orchestrator --> Answer[Compose answer, requirements, and findings]
    Answer --> Sanitize[Redact personal data from completed turn]
    Refuse --> Sanitize

    Sanitize --> Persist[Save sanitized turn and guardrail labels]
    Persist --> Postgres[(PostgreSQL)]
    Sanitize -. masked traces and guardrail events .-> Langfuse[Optional Langfuse]
    Sanitize --> Response[Return sanitized response]
    Clarify --> Farmer
    Response --> Farmer
```

The documented extensions are described in [docs/extension.MD](docs/extension.MD).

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

## Tear down the deployment

Use this plan when retiring the hosted AgriVibe deployment. The Render web
service runs the frontend, backend, and FieldSat MCP server together. PostgreSQL
(Neon), Pinecone, and optional Langfuse are separate services; removing the
Render service does not remove their data or stop any separately billed plans.

1. **Choose what to retain.** Tell users the app is going offline and decide
   whether conversation history, farmer memory, and indexed agricultural
   documents must be retained. Export or back up anything required before
   deleting a provider resource. The Pinecone index can be rebuilt only if the
   source documents are available for re-indexing.

2. **Stop public access.** Disable or delete the AgriVibe Render web service.
   Remove any custom domain or DNS record that points to it, if configured.
   Confirm the public URL no longer serves the app.

3. **Handle persistent data deliberately.** If retaining records, keep the Neon
   project and Pinecone index, and store their credentials securely for the
   retention period. If permanently retiring them, delete the AgriVibe Neon
   project/database and its backups, then delete the AgriVibe Pinecone index.
   These deletions are destructive; confirm each resource belongs only to this
   deployment before proceeding. Also remove any Langfuse project or traces if
   they are no longer needed.

4. **Revoke credentials.** Revoke or rotate the OpenAI, Pinecone, Neon,
   Copernicus, and Langfuse credentials used by this deployment as appropriate.
   Remove the corresponding environment variables from Render after the service
   is stopped. Revoke only credentials dedicated to AgriVibe; shared credentials
   may be in use by other applications.

5. **Stop local containers, if applicable.** From the repository root, stop the
   local Compose stack:

   ```sh
   docker compose down
   ```
6. Revoke hosted service at https://render.com/ (if applicable)

   The current Compose file defines no persistent Docker volumes, so there is
   no local database volume to remove. The deployment's conversation and agent
   state live in Neon, and its document vectors live in Pinecone.

7. **Check for remaining costs and access.** Review Render and the external
   providers for any remaining services, storage, backups, custom domains, or
   paid plans associated with AgriVibe. Cancel or delete only the resources you
   intend to retire, then remove local `.env` files and any stored deployment
   secrets when they are no longer needed.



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

## Extension Demo video 

[![Watch the Extensions Explanation Video](https://img.youtube.com/vi/y_JZhw-fAp4/0.jpg)](https://www.youtube.com/watch?v=y_JZhw-fAp4)
  
- Copyright (c) 2026 D.K.C.N Gomes
  Created for [AI Engineer (GenAI 3.0)], [STEMLINK].
  All rights reserved.
  
- No permission is granted to reuse or redistribute this work.
