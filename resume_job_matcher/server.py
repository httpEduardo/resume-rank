import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .engine import BM25

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "resumes.json"
WEB_DIR = BASE_DIR / "web"

ENGINE = BM25()


def load_resumes():
    if not DATA_PATH.exists():
        return []
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def save_resumes(resumes):
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(resumes, indent=2), encoding="utf-8")


def seed_resumes():
    resumes = [
        {
            "id": 1,
            "name": "Avery",
            "text": "Python developer with NLP, text classification, and data pipelines.",
        },
        {
            "id": 2,
            "name": "Jordan",
            "text": "Frontend engineer with React, TypeScript, design systems, and UX research.",
        },
        {
            "id": 3,
            "name": "Casey",
            "text": "ML engineer focused on model deployment, monitoring, and cloud infrastructure.",
        },
        {
            "id": 4,
            "name": "Taylor",
            "text": "Product analyst with SQL, dashboards, experimentation, and growth analytics.",
        },
    ]
    save_resumes(resumes)
    return resumes


def train_engine():
    resumes = load_resumes()
    if not resumes:
        resumes = seed_resumes()
    ENGINE.fit([resume["text"] for resume in resumes])
    return resumes


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def log_message(self, format, *args):
        return

    def _send_json(self, payload, status=HTTPStatus.OK):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8"))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/rank":
            payload = self._read_json()
            job_text = payload.get("job_text", "")
            top_k = int(payload.get("top_k", 3))
            resumes = load_resumes()
            ENGINE.fit([resume["text"] for resume in resumes])
            scores = []
            for idx, resume in enumerate(resumes):
                score = ENGINE.score(job_text, idx)
                scores.append({"id": resume["id"], "name": resume["name"], "score": round(score, 4)})
            scores.sort(key=lambda item: item["score"], reverse=True)
            self._send_json({"results": scores[:top_k]})
            return
        if parsed.path == "/api/seed":
            resumes = seed_resumes()
            ENGINE.fit([resume["text"] for resume in resumes])
            self._send_json({"count": len(resumes)})
            return
        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_GET(self):
        if self.path.startswith("/api/"):
            self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        super().do_GET()


def run(host="127.0.0.1", port=5173):
    train_engine()
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Resume Job Matcher running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Resume Job Matcher")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5173)
    args = parser.parse_args()

    run(host=args.host, port=args.port)
