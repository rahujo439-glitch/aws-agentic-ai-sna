import os
import re
import platform
from datetime import datetime
from typing import Optional

import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="AWS Agentic AI API")

# Database URL environment variable se li ja rahi hai (no hardcoded password)
DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is not set.")
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS agent_runs (
            id SERIAL PRIMARY KEY,
            prompt TEXT NOT NULL,
            tool_used VARCHAR(100) NOT NULL,
            result TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    cur.close()
    conn.close()


class AgentRequest(BaseModel):
    prompt: str


def tool_calculator(expression: str) -> str:
    cleaned = re.sub(r"[^0-9+\-*/().\s]", "", expression).strip()
    if not cleaned:
        return "No valid math expression found."
    try:
        return f"Calculation Result: {eval(cleaned, {'__builtins__': {}}, {})}"
    except Exception as exc:
        return f"Calculation Error: {exc}"


def tool_system_status() -> str:
    return (
        f"System: {platform.system()} {platform.release()} | "
        f"Machine: {platform.machine()} | "
        f"Server Time (UTC): {datetime.utcnow().isoformat()}"
    )


@app.on_event("startup")
def on_startup():
    try:
        init_db()
    except Exception as exc:
        print(f"Database init warning: {exc}")


@app.get("/")
def root():
    return {
        "status": "AWS Agentic AI Running",
        "endpoints": ["/", "/run", "/history"],
    }


@app.post("/run")
def run_agent(req: AgentRequest):
    prompt_lower = req.prompt.lower()

    if any(op in req.prompt for op in ["+", "-", "*", "/"]) or "calc" in prompt_lower:
        tool_used = "calculator"
        result = tool_calculator(req.prompt)
    else:
        tool_used = "system_status"
        result = tool_system_status()

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO agent_runs (prompt, tool_used, result) VALUES (%s, %s, %s) RETURNING id;",
            (req.prompt, tool_used, result),
        )
        run_id: Optional[int] = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database error: {exc}")

    return {"id": run_id, "prompt": req.prompt, "tool_used": tool_used, "result": result}


@app.get("/history")
def get_history():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, prompt, tool_used, result, created_at FROM agent_runs ORDER BY id DESC LIMIT 10;"
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database error: {exc}")

    return [
        {
            "id": r[0],
            "prompt": r[1],
            "tool_used": r[2],
            "result": r[3],
            "created_at": str(r[4]),
        }
        for r in rows
    ]
