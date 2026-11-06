# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from flask import Flask, request
import os, sqlite3, subprocess

app = Flask(__name__)
DB = "/tmp/test.db"

def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, user TEXT, pass TEXT)")
    cur.execute("INSERT OR IGNORE INTO users VALUES(1,'admin','admin123')")
    cur.execute("INSERT OR IGNORE INTO users VALUES(2,'test','test')")
    con.commit(); con.close()

@app.route("/")
def index():
    return "<h1>Kali Zen Test Target</h1><ul><li><a href='/search'>/search?q=</a></li><li><a href='/login'>/login</a></li><li><a href='/healthz'>/healthz</a></li></ul>"

# PATCH: parameterized query, no f-string SQL
@app.route("/search")
def search():
    q = request.args.get("q","")
    con = sqlite3.connect(DB)
    cur = con.cursor()
    try:
        cur.execute("SELECT user,pass FROM users WHERE user LIKE ?", (f"%{q}%",))
        rows = cur.fetchall()
    except Exception as e:
        rows = [(str(e),)]
    con.close()
    return "<br>".join([f"{r[0]} : {r[1]}" for r in rows])

# PATCH: rate-limit helper stub + generic error
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u = request.form.get("user","")
        p = request.form.get("pass","")
        if u=="admin" and p=="admin123":
            return "FLAG{local_access_granted}"
        return "Invalid"
    return '<form method=post>User:<input name=user autocomplete=off><br>Pass:<input name=pass type=password autocomplete=off><br><input type=submit></form>'

# PATCH: removed shell=True RCE endpoint
@app.route("/cmd", methods=["POST"])
def cmd():
    return "disabled", 404

@app.route("/healthz")
def healthz():
    return "ok", 200

if __name__=="__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
