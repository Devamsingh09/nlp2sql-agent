import os
import pytest

pytestmark = pytest.mark.skipif(
    not os.getenv("GOOGLE_API_KEY"),
    reason="GOOGLE_API_KEY not set (set it in .env or env var)"
)

def test_smoke_graph_runs():
    from app.seed import init_db, seed_data
    from app.agent import build_graph

    init_db()
    seed_data()

    graph = build_graph()
    out = graph.invoke({
        "question": "How many total enrollments happened in 2024?",
        "sql": "",
        "error": None,
        "retries": 0,
        "result": None,
    })

    assert "sql" in out
    assert out["sql"].strip().lower().startswith("select")
    # either result or error must exist
    assert out.get("result") is not None or out.get("error") is not None
