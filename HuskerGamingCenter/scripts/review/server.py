"""Local voting page for reference screenshots. Votes are saved in references/votes.json."""
import json, os, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFS = HERE.parent.parent / "references"
VOTES = Path(os.environ.get("VOTES_FILE", REFS / "votes.json"))
PORT = int(os.environ.get("PORT", 8731))
LOCK = threading.Lock()


def load_votes():
    return json.loads(VOTES.read_text()) if VOTES.exists() else {}


def library():
    out = []
    for d in sorted(p for p in (REFS / "frames").iterdir() if p.is_dir() and p.suffix != ".part"):
        info = REFS / "videos" / f"{d.name}.info.json"
        meta = json.loads(info.read_text()) if info.exists() else {}
        out.append({"id": d.name, "account": meta.get("uploader") or d.name,
                    "caption": meta.get("description") or meta.get("title") or "",
                    "url": meta.get("webpage_url") or "",
                    "frames": [f"frames/{d.name}/{f.name}" for f in sorted(d.glob("*.jpg"))]})
    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(REFS), **k)

    def log_message(self, *a):
        pass

    def reply(self, body, kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        return self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        if self.path.split("?")[0] == "/":
            return self.reply((HERE / "index.html").read_bytes(), "text/html")
        if self.path == "/api/data":
            with LOCK:
                votes = load_votes()
            return self.reply(json.dumps({"videos": library(), "votes": votes}).encode())
        if self.path.startswith("/frames/"):
            return super().do_GET()
        self.send_error(404)

    def do_POST(self):
        if not self.local() or self.path != "/api/vote" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        item = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        key, vote, note = item["id"], item.get("vote"), item.get("note", "").strip()
        known = {f for v in library() for f in v["frames"]}
        if key not in known or vote not in ("up", "down", None):
            return self.send_error(400)
        with LOCK:
            votes = load_votes()
            if vote or note:
                votes[key] = {"vote": vote, "note": note}
            else:
                votes.pop(key, None)
            tmp = VOTES.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(sorted(votes.items())), indent=2, ensure_ascii=False))
            tmp.replace(VOTES)
        self.reply(b"{}")


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. The page may already be open at http://localhost:{PORT}")
    print(f"Voting page: http://localhost:{PORT}", flush=True)
    server.serve_forever()
