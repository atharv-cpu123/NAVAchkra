"""Local demo rewards. Profile selection is simulated, not authentication."""
import json
import sqlite3
from contextlib import closing
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "rewards.sqlite3"
USERS = [f"s{i}" for i in range(4)] + [f"b{i}" for i in range(8)]


def points(tenths):
    if tenths < 10:
        return 0
    if tenths <= 50:
        return 5
    if tenths <= 150:
        return 20
    return 45 if tenths <= 250 else 60


def initialize(path=DB):
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS profiles(
            demo INTEGER, user TEXT, area INTEGER, PRIMARY KEY(demo,user));
        CREATE TABLE IF NOT EXISTS exchanges(
            demo INTEGER, listing INTEGER, participants TEXT, weight INTEGER,
            points INTEGER, PRIMARY KEY(demo,listing));
        CREATE TABLE IF NOT EXISTS confirmations(
            demo INTEGER, listing INTEGER, user TEXT,
            PRIMARY KEY(demo,listing,user));
        """)


def require(condition):
    if not condition:
        raise ValueError("Invalid rewards record")


def confirm(db, demo, user, event):
    require(set(event) == {"listing","state","buyer","weights","approved"})
    number, buyer, weights = event["listing"], event["buyer"], event["weights"]
    require(type(number) is int and 1201 <= number <= 10**9)
    require(event["state"] == "Completed" and buyer in USERS[4:])
    require(isinstance(weights, dict) and weights and set(weights) <= set(USERS[:4]))
    require(all(type(w) is int and 1 <= w <= 1000000 for w in weights.values()))
    parties = sorted([buyer, *weights])
    require(user in parties and sorted(event["approved"]) == parties)
    snapshot = json.dumps([buyer, weights], sort_keys=True)
    key = (demo, number)
    db.execute("INSERT OR IGNORE INTO exchanges VALUES(?,?,?,?,NULL)",
               (*key, snapshot, sum(weights.values())))
    stored, weight = db.execute(
        "SELECT participants,weight FROM exchanges WHERE demo=? AND listing=?", key
    ).fetchone()
    require(stored == snapshot)
    db.execute("INSERT OR IGNORE INTO confirmations VALUES(?,?,?)", (*key, user))
    count = db.execute(
        "SELECT count(*) FROM confirmations WHERE demo=? AND listing=?", key
    ).fetchone()[0]
    if count == len(parties):
        db.execute("UPDATE exchanges SET points=? WHERE demo=? AND listing=? AND points IS NULL",
                   (points(weight), *key))


def rewards(data, path=DB):
    require(set(data) == {"demo","user","areas","event"})
    demo, user, areas = data["demo"], data["user"], data["areas"]
    require(type(demo) is int and 0 < demo < 2**53 and user in USERS)
    require(set(areas) == set(USERS) and all(type(z) is int and 0 <= z < 4 for z in areas.values()))
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.executemany("INSERT OR IGNORE INTO profiles VALUES(?,?,?)",
                       [(demo, u, z) for u, z in areas.items()])
        if data["event"] is not None:
            confirm(db, demo, user, data["event"])
        area = db.execute("SELECT area FROM profiles WHERE demo=? AND user=?", (demo,user)).fetchone()[0]
        rows = db.execute("""
            SELECT p.user,coalesce(sum(e.points),0),coalesce(sum(e.weight),0),count(e.points)
            FROM profiles p LEFT JOIN confirmations c ON p.demo=c.demo AND p.user=c.user
            LEFT JOIN exchanges e ON c.demo=e.demo AND c.listing=e.listing AND e.points IS NOT NULL
            WHERE p.demo=? AND p.area=? GROUP BY p.user ORDER BY 2 DESC,p.user
        """, (demo,area)).fetchall()
        history = db.execute("""
            SELECT listing,weight,points FROM exchanges JOIN confirmations USING(demo,listing)
            WHERE demo=? AND user=? ORDER BY listing DESC
        """, (demo,user)).fetchall()
        return dict(area=area, rows=rows, history=history)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "public"), **kwargs)

    def do_POST(self):
        if self.path != "/rewards":
            return self.send_error(404)
        try:
            require(self.headers.get("Origin") == "http://" + self.headers["Host"])
            require(self.headers["Host"] in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"))
            require(self.headers.get("Content-Type") == "application/json")
            size = int(self.headers["Content-Length"])
            require(0 < size <= 8192)
            result = rewards(json.loads(self.rfile.read(size)))
        except (ValueError, TypeError, KeyError, OverflowError):
            return self.send_error(400)
        except sqlite3.Error:
            return self.send_error(503)
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())


class RewardsServer(ThreadingHTTPServer):
    allow_reuse_address = False


if __name__ == "__main__":
    initialize()
    try:
        server = RewardsServer(("127.0.0.1",8000), Handler)
    except OSError as exc:
        raise SystemExit(f"Cannot start rewards server. Close any previous Navachakra server and restart. {exc}")
    server.serve_forever()
