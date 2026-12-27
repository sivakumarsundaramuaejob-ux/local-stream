"""Serve one shared, simulated café stream on loopback."""
import json
import subprocess
import sys
import threading
from collections import Counter, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
lock = threading.Lock()
recent = deque(maxlen=60)
counts = Counter()
total = 0


def collect(lines):
    global total
    for line in lines:
        order = json.loads(line)
        with lock:
            total += order["amount_fils"]
            counts[order["item"]] += 1
            recent.append(order)


class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = (ROOT / "dashboard.html").read_bytes()
            mime = "text/html"
        elif self.path == "/orders":
            with lock:
                body = json.dumps(dict(total=total, counts=counts, orders=list(recent))).encode()
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_request(self, *args):
        pass


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8765), Dashboard) as server:
        print("http://127.0.0.1:8765", flush=True)
        with subprocess.Popen([sys.executable, str(ROOT / "producer.py")],
                              stdout=subprocess.PIPE) as producer:
            threading.Thread(target=collect, args=(producer.stdout,), daemon=True).start()
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                if producer.poll() is None:
                    producer.terminate()
