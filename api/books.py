"""Stateless Vercel function for public synthetic fixtures only."""
import json
from http.server import BaseHTTPRequestHandler

from agent import Agent
from sample import TITLE


def execute(payload):
    if not isinstance(payload, dict):
        raise ValueError
    operation = payload.get("operation")
    if operation not in ("search", "show", "export"):
        raise ValueError
    field = "query" if operation == "search" else "id"
    if set(payload) != {"operation", field} or not isinstance(payload[field], str):
        raise ValueError
    agent = Agent()
    owner = "fixture"
    rows = agent.search(owner, payload.get("query", TITLE))
    result = []
    for row in rows:
        ref = row.pop("ref")
        row["id"] = str(row["year"])
        if operation == "search":
            result.append(row)
        elif payload["id"] == row["id"]:
            if operation == "show":
                return row
            return agent.receive(owner, agent.request(owner, ref), "POST")
    if operation != "search":
        raise LookupError
    return result


class handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Avoid recording request URLs in application logs.

    def reply(self, status, data):
        file = isinstance(data, bytes)
        body = data if file else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/epub+zip" if file else "application/json")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Content-Length", str(len(body)))
        if file:
            self.send_header("Content-Disposition", 'attachment; filename="muestra.epub"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(200, {"mode": "mock", "status": "ok"})

    def do_POST(self):
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"error": "json_required"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 2048:
                return self.reply(413, {"error": "too_large"})
            if length <= 0:
                raise ValueError
            data = execute(json.loads(self.rfile.read(length).decode("utf-8")))
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "invalid_request"})
        except LookupError:
            return self.reply(404, {"error": "unknown_edition"})
        self.reply(200, data)
