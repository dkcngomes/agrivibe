# Project: AgriVibes MCP Multi Agent Orchestration
# Maintained By: D.K.C.N Gomes
# Year: 2026

"""ASGI app for hosting the live server behind uvicorn or a platform such as Vercel.

uv run uvicorn fieldsat.asgi:app --port 8001
"""

from pathlib import Path

from dotenv import load_dotenv

from fieldsat.runtime import create_live_server

# Read the shared .env at the AgriVibe root. Platform variables win.
root_env = Path(__file__).resolve().parents[3] / ".env"
load_dotenv(root_env)

app = create_live_server().http_app(stateless_http=True, json_response=True)
