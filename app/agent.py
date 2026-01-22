import re
from typing import TypedDict, Optional, Any

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from .config import GOOGLE_API_KEY, MAX_RETRIES, MAX_ROWS
from .db import run_sql, explain_sql

SCHEMA_TEXT = """
You are working with a SQLite database for an EdTech platform.

Tables:
students(id, name, grade, created_at)
courses(id, name, category)
enrollments(id, student_id, course_id, enrolled_at)

Relationships:
enrollments.student_id -> students.id
enrollments.course_id -> courses.id

Rules:
- ONLY produce a single SQL SELECT query (no INSERT/UPDATE/DELETE/DROP/ALTER/CREATE).
- Prefer explicit column lists over SELECT * when possible.
- Add a reasonable LIMIT when returning rows (use LIMIT {max_rows} unless question implies aggregation).
- Use ISO dates like '2024-01-01' comparisons.
Return ONLY the SQL. No explanation.
""".strip()

class AgentState(TypedDict):
    question: str
    sql: str
    error: Optional[str]
    retries: int
    result: Any

def _clean_sql(text: str) -> str:
    t = text.strip()
    # remove markdown fences if any
    t = re.sub(r"^```(\w+)?", "", t).strip()
    t = re.sub(r"```$", "", t).strip()
    # keep only first statement
    t = t.split(";")[0].strip()
    return t

def _is_select_only(sql: str) -> bool:
    s = sql.strip().lower()
    if not s.startswith("select"):
        return False
    banned = ["insert", "update", "delete", "drop", "alter", "create", "truncate", "attach", "pragma", "reindex", "vacuum"]
    return not any(re.search(rf"\b{kw}\b", s) for kw in banned)

def _ensure_limit(sql: str, max_rows: int) -> str:
    s = sql.strip().rstrip(";")
    if re.search(r"\blimit\b", s, flags=re.IGNORECASE):
        return s
    # If it looks like an aggregate, no need to force LIMIT
    if re.search(r"\bcount\s*\(|\bavg\s*\(|\bsum\s*\(|\bmin\s*\(|\bmax\s*\(", s, flags=re.IGNORECASE):
        return s
    return f"{s} LIMIT {max_rows}"

def build_graph():
    if not GOOGLE_API_KEY:
        raise RuntimeError("Missing GOOGLE_API_KEY env var.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.0,
        google_api_key=GOOGLE_API_KEY,
    )

    def node_generate(state: AgentState) -> AgentState:
        prompt = f"{SCHEMA_TEXT}\n\nQuestion: {state['question']}\nSQL:"
        msg = llm.invoke(prompt)
        sql = _clean_sql(msg.content if hasattr(msg, "content") else str(msg))
        sql = _ensure_limit(sql, MAX_ROWS)
        return {**state, "sql": sql, "error": None}

    def node_validate(state: AgentState) -> AgentState:
        sql = state["sql"]
        if not _is_select_only(sql):
            return {**state, "error": "Only SELECT queries are allowed."}

        try:
            explain_sql(sql)  # dry-run parse/plan
        except Exception as e:
            return {**state, "error": f"SQL validation error: {e}"}

        return {**state, "error": None}

    def node_execute(state: AgentState) -> AgentState:
        try:
            rows = run_sql(state["sql"])
            return {**state, "result": rows, "error": None}
        except Exception as e:
            return {**state, "error": f"SQL execution error: {e}"}

    def route_after_validate(state: AgentState) -> str:
        if state.get("error"):
            if state["retries"] >= MAX_RETRIES:
                return "execute"  # will return error without looping forever
            return "regen"
        return "execute"

    def node_regen(state: AgentState) -> AgentState:
        # Add the error as feedback to improve the next generation
        state2 = {**state, "retries": state["retries"] + 1}
        feedback = (
            f"{SCHEMA_TEXT}\n\n"
            f"Previous SQL had an issue:\n{state['error']}\n\n"
            f"Question: {state['question']}\n"
            f"Return a corrected single SELECT SQL query only.\nSQL:"
        )
        msg = llm.invoke(feedback)
        sql = _clean_sql(msg.content if hasattr(msg, "content") else str(msg))
        sql = _ensure_limit(sql, MAX_ROWS)
        return {**state2, "sql": sql}

    g = StateGraph(AgentState)
    g.add_node("generate", node_generate)
    g.add_node("validate", node_validate)
    g.add_node("regen", node_regen)      # still part of node-1 family, but keeps 3-core stages intact
    g.add_node("execute", node_execute)

    g.set_entry_point("generate")
    g.add_edge("generate", "validate")
    g.add_conditional_edges("validate", route_after_validate, {"regen": "regen", "execute": "execute"})
    g.add_edge("regen", "validate")
    g.add_edge("execute", END)

    return g.compile()
