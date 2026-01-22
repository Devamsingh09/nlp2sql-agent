import os
import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skipif(
    not os.getenv("GOOGLE_API_KEY"),
    reason="GOOGLE_API_KEY not set (set it in .env or env var)"
)

def test_query_endpoint():
    from app.main import app

    client = TestClient(app)

    r = client.post("/query", json={"question": "List 3 courses with highest enrollments"})
    assert r.status_code == 200

    data = r.json()
    assert "sql" in data
    assert data["sql"].strip().lower().startswith("select")
    assert "execution_time_ms" in data
