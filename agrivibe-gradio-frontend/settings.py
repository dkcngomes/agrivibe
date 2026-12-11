# Project: AgriVibes MCP Multi Agent Orchestration
# Maintained By: D.K.C.N Gomes
# Year: 2026

"""Settings from the shared AgriVibe root .env; environment variables take precedence."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_ENV = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ROOT_ENV)

API = os.getenv("AGRIVIBE_API", "http://127.0.0.1:8000")
# Seconds to wait for one chat turn. A decision question whose knowledge agent runs many searches
# has taken two minutes, and a timeout looks like a broken app.
TIMEOUT = float(os.getenv("AGRIVIBE_TIMEOUT", "180"))
DEPLOYMENT_VERSION = os.getenv("DEPLOYMENT_VERSION", "")

# Who the backend acts for. The backend decides this from the shared .env; this copy, kept in sync by
# hand, is only for the page and the log. It is never sent: the backend would not accept it anyway.
FARMER_ID = os.getenv("FARMER_ID", "frm_gampaha_007")
FARMER_NAME = os.getenv("FARMER_NAME", "Domingo")

# Shown on the empty chat; a click sends the question. The last three fail or stall on purpose.
SUGGESTIONS = [
    "What are my registered fields?",
    "Is my Minneriya paddy field stressed?",
    "Should I spray fungicide on my Minneriya field this week?",
    "What is the urea rate for Bg 352?",
    "Is field SL-PADDY-SAT-FAIL stressed?",
    "Has it rained much on field SL-PADDY-WEATHER-FAIL?",
    "Should I apply urea on field SL-PADDY-SLOW this week?",
    "Should I spray?",
    
]
