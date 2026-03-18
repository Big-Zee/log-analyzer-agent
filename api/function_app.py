import os
import json
import logging
import time
from datetime import datetime, timezone

import azure.functions as func
from openai import AzureOpenAI

from db import run_query
from sql_guard import validate_sql
from query_log import log_query

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

SCHEMA_DESCRIPTION = """
Table: dbo.soc_logs
  Timestamp    nvarchar — ISO 8601 string, e.g. '2025-05-17T00:04:06+00:00'. Use string comparison for filtering.
  system_name  nvarchar — server/host name, e.g. 'iam-server-02'
  component    nvarchar — log source category, e.g. 'IAM', 'EDR'
  log_level    nvarchar — severity: 'DEBUG', 'INFO', 'WARN', 'ERROR', 'CRITICAL'
  corr_id      nvarchar — GUID correlation ID
  user_ID      nvarchar — user type, e.g. 'SUPERUSER', 'STANDARDUSER'
  message      nvarchar — log message text (max 150 chars)
"""

SYSTEM_PROMPT = f"""You are an expert log analysis assistant for a Security Operations Center (SOC).

You have access to a live SQL database containing application logs.

{SCHEMA_DESCRIPTION}

QUERYING RULES:
- Use the run_sql_query tool whenever the user asks about specific log entries, counts,
  error rates, components, users, time windows, or any question needing real data.
- Default to TOP 50 unless the user specifies otherwise.
- Timestamp is stored as nvarchar in ISO 8601 format — use string comparisons:
    "recent"      → Timestamp >= '2025-01-01' (adjust to actual data range)
    "last N rows" → ORDER BY Timestamp DESC and use TOP N
- Use LIKE for partial text matches. Use GROUP BY for counts/aggregates.
- Order event lists by Timestamp DESC; order aggregates by count DESC.

RESPONSE RULES:
- After a query, always write a brief conversational summary of the findings.
- If 0 rows returned, say so clearly and suggest possible reasons.
- If a query is rejected by the safety guard, explain what you cannot do.
- For conceptual questions, answer from knowledge — do not query unnecessarily.
- Be concise and precise. Assume a technical audience."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_sql_query",
            "description": (
                "Execute a read-only SQL SELECT query against dbo.soc_logs "
                "to answer questions about application logs."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": (
                            "A valid T-SQL SELECT statement querying only dbo.soc_logs. "
                            "Use TOP N. Never use DROP, DELETE, UPDATE, INSERT or DDL."
                        ),
                    }
                },
                "required": ["sql"],
            },
        },
    }
]


@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Health check called.")
    body = json.dumps({"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()})
    return func.HttpResponse(body=body, status_code=200, mimetype="application/json")


@app.route(route="chat", methods=["POST"])
def chat(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Chat called.")
    try:
        try:
            body = req.get_json()
        except ValueError:
            body = {}
        messages = body.get("messages", [])
        if not messages:
            return func.HttpResponse(
                body=json.dumps({"error": "messages array is required"}),
                status_code=400, mimetype="application/json"
            )

        client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_KEY"],
            api_version="2024-02-01",
        )

        conv = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

        # First turn: allow AI to decide whether to call a tool
        first = client.chat.completions.create(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            messages=conv,
            tools=TOOLS,
            tool_choice="auto",
        )
        choice = first.choices[0]
        table_data = None

        if choice.finish_reason == "tool_calls":
            tool_call = choice.message.tool_calls[0]
            tool_args = json.loads(tool_call.function.arguments)
            sql = tool_args.get("sql", "")

            try:
                validate_sql(sql)
                t0 = time.monotonic()
                table_data = run_query(sql)
                duration_ms = int((time.monotonic() - t0) * 1000)
                log_query(sql, status="ok", row_count=table_data["row_count"], duration_ms=duration_ms)
                tool_result = json.dumps({"row_count": table_data["row_count"]})
            except ValueError as guard_err:
                log_query(sql, status="rejected", error=str(guard_err))
                tool_result = json.dumps({"error": str(guard_err)})
                table_data = None
            except Exception as db_err:
                duration_ms = int((time.monotonic() - t0) * 1000) if 't0' in dir() else None
                logging.error(f"DB query error: {db_err}")
                log_query(sql, status="error", error=str(db_err), duration_ms=duration_ms)
                tool_result = json.dumps({"error": f"Database error: {db_err}"})
                table_data = None

            # Build assistant message preserving tool_calls
            assistant_msg = {
                "role": "assistant",
                "content": choice.message.content,
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                ],
            }
            tool_msg = {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result,
            }

            conv = conv + [assistant_msg, tool_msg]

            # Second turn: narrate findings, no tools
            second = client.chat.completions.create(
                model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
                messages=conv,
            )
            reply = second.choices[0].message.content
        else:
            reply = choice.message.content

        return func.HttpResponse(
            body=json.dumps({
                "message": {"role": "assistant", "content": reply},
                "table": table_data,
            }),
            status_code=200,
            mimetype="application/json",
        )

    except KeyError as e:
        logging.error(f"Missing env var: {e}")
        return func.HttpResponse(
            body=json.dumps({"error": f"Server misconfiguration: missing {e}"}),
            status_code=500, mimetype="application/json"
        )
    except Exception as e:
        logging.error(f"Chat error: {e}")
        return func.HttpResponse(
            body=json.dumps({"error": str(e)}),
            status_code=500, mimetype="application/json"
        )
