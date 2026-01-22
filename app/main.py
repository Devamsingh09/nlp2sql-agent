import time
from fastapi import FastAPI
from .schemas import QueryRequest, QueryResponse, StatsResponse
from .seed import init_db, seed_data
from .agent import build_graph
from .stats import stats_store

app = FastAPI(title="NLP2SQL Agent (Gemini + LangGraph)")

graph = None

def get_graph():
    global graph
    if graph is None:
        init_db()
        seed_data()
        graph = build_graph()
    return graph

@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    start = time.perf_counter()

    g = get_graph()   # ✅ ensures graph is ready in tests and in prod

    state = {
        "question": req.question,
        "sql": "",
        "error": None,
        "retries": 0,
        "result": None,
    }

    out = g.invoke(state)

    ms = (time.perf_counter() - start) * 1000.0
    stats_store.add(req.question, out.get("sql", ""), ms)

    return QueryResponse(
        question=req.question,
        sql=out.get("sql", ""),
        result=out.get("result", None),
        execution_time_ms=ms,
        retries=out.get("retries", 0),
        error=out.get("error", None),
    )

@app.get("/stats", response_model=StatsResponse)
def stats():
    return stats_store.snapshot()
