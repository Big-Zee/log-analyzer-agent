import os
import azure.functions as func
import json
import logging
from datetime import datetime, timezone
from openai import AzureOpenAI

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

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
        system_msg = {
            "role": "system",
            "content": (
                "You are an expert log analysis assistant. "
                "Help the user understand, search, and diagnose issues in application logs. "
                "Be concise and precise."
            ),
        }
        completion = client.chat.completions.create(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            messages=[system_msg] + messages,
        )
        reply = completion.choices[0].message.content
        return func.HttpResponse(
            body=json.dumps({"message": {"role": "assistant", "content": reply}}),
            status_code=200, mimetype="application/json"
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
