"""Optional same-origin Putz-Pegel server for a trusted home network."""
import argparse
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address
import json
from pathlib import Path
import re
import sqlite3
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DAY_MS = 86_400_000
MAX_BODY = 256_000
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/copy.js": ("copy.js", "text/javascript; charset=utf-8"),
    **{
        f"/fonts/{name}.woff2": (f"fonts/{name}.woff2", "font/woff2")
        for name in ("Zuricc-Regular", "Zuricc-Black", "ZuriccDisplay-Black")
    },
}


def valid_rooms(rooms):
    if not isinstance(rooms, list) or len(rooms) > 500:
        return False
    required = {"id", "name", "interval", "last", "previous"}
    optional = {"preset", "due", "done"}
    presets = {"lawn", "parents", "sheets", "dental", "plants", "bills", "entry", "kitchen", "bathroom", "living"}
    ids = set()
    for room in rooms:
        if not isinstance(room, dict) or not required <= room.keys() <= required | optional:
            return False
        room_id, name, interval = room["id"], room["name"], room["interval"]
        last, previous = room["last"], room["previous"]
        if not isinstance(room_id, str) or not re.fullmatch(r"[a-f0-9]{32}", room_id) or room_id in ids:
            return False
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60:
            return False
        if type(interval) is not int or not 1 <= interval <= 3650:
            return False
        if type(last) is not int or not 0 <= last <= 8_640_000_000_000_000:
            return False
        if previous is not None and (type(previous) is not int or not 0 <= previous <= last):
            return False
        if "preset" in room and (not isinstance(room["preset"], str) or room["preset"] not in presets):
            return False
        if "due" in room:
            due = room["due"]
            if type(due) is not int or not 0 <= due <= 8_640_000_000_000_000 or type(room.get("done")) is not bool:
                return False
        elif "done" in room:
            return False
        ids.add(room_id)
    return True


def read_household(db):
    revision, rooms = db.execute("SELECT revision, rooms FROM household WHERE id = 1").fetchone()
    return {"revision": revision, "rooms": json.loads(rooms) if rooms is not None else None}


def urgency(room, now):
    if "due" in room:
        return max(0, 1 + (now - room["due"]) / DAY_MS)
    return max(0, now - room["last"]) / (DAY_MS * room["interval"])


def summary(rooms):
    now = time.time_ns() // 1_000_000
    levels = [
        (urgency(room, now) * 100, room)
        for room in rooms or [] if not room.get("done")
    ]
    levels.sort(key=lambda entry: entry[0], reverse=True)
    return {
        "initialized": rooms is not None,
        "due_count": sum(level >= 100 for level, _ in levels),
        "next_room": levels[0][1]["name"] if levels else None,
        "levels": [
            {"name": room["name"], "percent": int(level), "due": level >= 100}
            for level, room in levels
        ],
    }


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def json(self, status, payload):
        self.respond(status, json.dumps(payload).encode(), "application/json")

    def valid_host(self):
        try:
            hostname = urlsplit("//" + self.headers.get("Host", "")).hostname
            return hostname == "localhost" or (hostname is not None and ip_address(hostname).is_private)
        except ValueError:
            return False

    def do_GET(self):
        if not self.valid_host():
            self.json(403, {"error": "invalid_host"})
            return
        path = urlsplit(self.path).path
        if path in STATIC:
            filename, content_type = STATIC[path]
            self.respond(200, (ROOT / filename).read_bytes(), content_type)
        elif path in ("/api/household", "/api/status"):
            with closing(sqlite3.connect(self.server.database)) as db:
                household = read_household(db)
            self.json(200, household if path == "/api/household" else summary(household["rooms"]))
        else:
            self.json(404, {"error": "not_found"})

    def do_PUT(self):
        if self.path != "/api/household":
            self.json(404, {"error": "not_found"})
            return
        # Direct LAN access only. Require a matching browser origin on writes.
        if not self.valid_host() or self.headers.get("Origin") != f'http://{self.headers.get("Host")}':
            self.json(403, {"error": "invalid_origin"})
            return
        if self.headers.get_content_type() != "application/json":
            self.json(415, {"error": "invalid_content_type"})
            return
        self.connection.settimeout(5)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise ValueError
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict) or type(payload.get("revision")) is not int or not valid_rooms(payload.get("rooms")):
                raise ValueError
        except (ValueError, TimeoutError, RecursionError):
            self.json(400, {"error": "invalid_household"})
            return

        with closing(sqlite3.connect(self.server.database)) as db, db:
            cursor = db.execute(
                "UPDATE household SET revision = revision + 1, rooms = ? WHERE id = 1 AND revision = ?",
                (json.dumps(payload["rooms"]), payload["revision"] if 0 <= payload["revision"] <= 2**63 - 1 else -1),
            )
            household = read_household(db)
        self.json(200 if cursor.rowcount else 409, household)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--database", type=Path, default=Path("household.sqlite3"))
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database)) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS household (id INTEGER PRIMARY KEY, revision INTEGER NOT NULL, rooms TEXT)"
        )
        db.execute("INSERT OR IGNORE INTO household (id, revision) VALUES (1, 0)")
    with ThreadingHTTPServer((args.bind, args.port), Handler) as server:
        server.database = args.database
        print(f"Clean Now läuft auf http://{args.bind}:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
