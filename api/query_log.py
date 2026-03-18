import json
import os
from datetime import datetime, timezone

_LOG_PATH = os.path.join(os.path.dirname(__file__), "query_audit.jsonl")


def log_query(
    sql: str,
    status: str,                  # "ok" | "rejected" | "error"
    row_count: int | None = None,
    duration_ms: int | None = None,
    error: str | None = None,
) -> None:
    entry: dict = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sql": sql,
        "status": status,
    }
    if row_count is not None:
        entry["row_count"] = row_count
    if duration_ms is not None:
        entry["duration_ms"] = duration_ms
    if error is not None:
        entry["error"] = error
    try:
        with open(_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass  # logging must never crash the app
