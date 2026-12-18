import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8710"))
MANIFEST = {
    "id": "contoh-minimal",
    "name": "Contoh Minimal",
    "version": "1.0.0",
    "resources": ["search", "stream"],
    "allowDownloads": 1,
    "settings": [
        {
            "key": "quality",
            "options": [
                {"value": "high", "label": "High (MP3)"},
                {"value": "low", "label": "Low (MP3)"},
            ],
        }
    ],
}
TRACKS = [
    {
        "id": "april-showers",
        "title": "April Showers",
        "artist": "ProleteR",
        "format": "mp3",
        "duration": 269,
        "url": "https://archive.org/download/DWK123/ProleteR_-_01_-_April_Showers.mp3",
    }
]


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        path = parsed.path.rstrip("/") or "/"
        if path == "/manifest.json":
            self.send_json(200, MANIFEST)
        elif path == "/search":
            query = (params.get("q") or [""])[0].lower()
            found = []
            for track in TRACKS:
                haystack = (track["title"] + " " + track["artist"]).lower()
                if all(word in haystack for word in query.split()):
                    found.append({k: track[k] for k in
                                  ("id", "title", "artist", "format", "duration")})
            self.send_json(200, {"tracks": found})
        elif path.startswith("/stream/"):
            ident = urllib.parse.unquote(path[len("/stream/"):])
            for track in TRACKS:
                if track["id"] == ident:
                    self.send_json(200, {"url": track["url"], "format": track["format"]})
                    return
            self.send_json(404, {"error": "trek tidak ditemukan"})
        elif path == "/":
            self.send_json(200, {"name": MANIFEST["name"], "manifest": "/manifest.json"})
        else:
            self.send_json(404, {"error": "tidak ditemukan"})

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args)


if __name__ == "__main__":
    print("Contoh Minimal di http://" + HOST + ":" + str(PORT) + "/manifest.json")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
