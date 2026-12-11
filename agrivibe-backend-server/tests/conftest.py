import os
from pathlib import Path
from typing import LiteralString, cast

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql

from agrivibe.dependencies import get_settings

# Settings need both keys to exist. The fakes below mean neither is ever used.
os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("PINECONE_API_KEY", "test-key")
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost/test")

settings = get_settings()

TEST_DATABASE_URL = (
    settings.test_database_url.get_secret_value()
    if settings.test_database_url is not None
    else "postgresql://test:test@localhost/test"
)

from agrivibe.core.database import SCHEMA
from agrivibe.dependencies import get_knowledge_service
from agrivibe.main import app
from agrivibe.service.knowledge import KnowledgeService
from tests.fakes import FakeVectorStore

SAMPLES = Path(__file__).parent.parent / "samples"


@pytest.fixture(scope="session", autouse=True)
def test_database_schema():
    assert TEST_DATABASE_URL is not None
    with psycopg.connect(TEST_DATABASE_URL) as conn:
        conn.execute(sql.SQL(cast(LiteralString, SCHEMA)), prepare=False)
        conn.execute("DELETE FROM turns")
        conn.execute("DELETE FROM threads")
        conn.execute("DELETE FROM farmers")


@pytest.fixture
def vector_store():
    return FakeVectorStore()


@pytest.fixture
def client(vector_store):
    app.dependency_overrides[get_knowledge_service] = lambda: KnowledgeService(vector_store, 1000, 150)
    yield TestClient(app)
    app.dependency_overrides.clear()


def upload(client, filename, category):
    with open(SAMPLES / filename, "rb") as f:
        return client.post("/documents", files={"file": (filename, f, "application/pdf")}, data={"category": category})
