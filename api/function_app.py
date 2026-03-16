import azure.functions as func
import json
import logging
from datetime import datetime, timezone

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Health check called.")
    body = json.dumps({"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()})
    return func.HttpResponse(body=body, status_code=200, mimetype="application/json")
