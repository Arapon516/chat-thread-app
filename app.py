from flask import Flask, render_template, request, redirect, url_for, abort
import sqlite3
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "posts.db")

PER_PAGE = 5

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

def get_posts(page=1, per_page=PER_PAGE):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM posts")
    total = c.fetchone()[0]
    offset = (page - 1) * per_page
    c.execute(
        "SELECT id, title, body, created_at FROM posts ORDER BY id DESC LIMIT ? OFFSET ?",
        (per_page, offset),
    )
    rows = c.fetchall()
    conn.close()
    return rows, total

def get_post(post_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, title, body, created_at FROM posts WHERE id = ?", (post_id,))
    row = c.fetchone()
    conn.close()
    return row

def create_post(title, body):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO posts (title, body, created_at) VALUES (?, ?, ?)",
        (title, body, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()

def update_post(post_id, title, body):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "UPDATE posts SET title = ?, body = ? WHERE id = ?",
        (title, body, post_id),
    )
    conn.commit()
    conn.close()

def delete_post(post_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()

app = Flask(__name__)


@app.route("/")
def index():
    try:
        page = int(request.args.get("page", "1"))
    except ValueError:
        page = 1
    if page < 1:
        page = 1
    posts, total = get_posts(page=page)
    total_pages = (total + PER_PAGE - 1) // PER_PAGE if total > 0 else 1
    return render_template("index.html", posts=posts, page=page, total_pages=total_pages)


@app.route("/new")
def new():
    return render_template("new.html")


@app.route("/create", methods=["POST"])
def create():
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if not title or not body:
        return redirect(url_for("new"))
    create_post(title, body)
    return redirect(url_for("index"))


@app.route("/edit/<int:post_id>")
def edit(post_id):
    post = get_post(post_id)
    if not post:
        abort(404)
    return render_template("edit.html", post=post)


@app.route("/update/<int:post_id>", methods=["POST"])
def update(post_id):
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if not title or not body:
        return redirect(url_for("edit", post_id=post_id))
    update_post(post_id, title, body)
    return redirect(url_for("index"))


@app.route("/delete/<int:post_id>", methods=["POST"])
def delete(post_id):
    post = get_post(post_id)
    if not post:
        abort(404)
    delete_post(post_id)
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
