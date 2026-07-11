import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

# Three lightweight, unauthenticated services bound to this container's own
# loopback interface on ports that are never exposed to the host and never
# proxied by nginx — the only way to reach any of them is from inside this
# same container, i.e. via the vulnerable /integrations SSRF sink hitting
# http://localhost:<port>. This is the classic "SSRF against the local
# server" attack surface, distinct from the separate metadata-service
# container (which demonstrates SSRF reaching a *different* internal host).

INTERNAL_ADMIN_HTML = b"""<!doctype html>
<html><head><title>Internal Ops Dashboard</title></head>
<body style="font-family: sans-serif; padding: 40px;">
<h1>Internal Ops Dashboard</h1>
<p>Restricted network only &mdash; not for external access.</p>
<ul>
  <li>Deploy queue: 2 pending</li>
  <li>On-call: ops-team@alurin.internal</li>
</ul>
</body></html>
"""

INTERNAL_API_JSON = b"""{
  "service": "internal-employee-api",
  "warning": "internal use only - do not expose",
  "employees": [
    {"id": 1, "name": "Wulan Ardiyanti", "role": "Site Reliability Engineer"},
    {"id": 2, "name": "Bagas Prakoso", "role": "Backend Engineer"}
  ]
}
"""

JENKINS_BANNER_HTML = b"""<!doctype html>
<html><head><title>Dashboard [Jenkins]</title></head>
<body style="font-family: sans-serif; padding: 40px;">
<h1>Dashboard [Jenkins]</h1>
<p>Welcome to internal-ci.alurin.local. This Jenkins controller is not
internet-facing and should only be reachable from the office network.</p>
</body></html>
"""

_TARGETS = [
    (80, INTERNAL_ADMIN_HTML, "text/html"),
    (8000, INTERNAL_API_JSON, "application/json"),
    (8080, JENKINS_BANNER_HTML, "text/html"),
]


def _make_handler(body: bytes, content_type: str):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):  # noqa: A002 - stdlib signature
            pass  # keep container logs focused on the main Flask app

    return Handler


def start_internal_services() -> None:
    for port, body, content_type in _TARGETS:
        server = HTTPServer(("0.0.0.0", port), _make_handler(body, content_type))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
