import hashlib
import os
import sqlite3
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from flask import Flask, redirect, render_template_string, request, session, url_for
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "mock_dms.db"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".png"}
DMS_USER = os.getenv("MOCK_DMS_USER", "sharar19")
DMS_PASS = os.getenv("MOCK_DMS_PASS", "DocuFlow@123")

app = Flask(__name__)
app.secret_key = os.getenv("MOCK_DMS_SECRET", "docuflow-local-mock-dms-key")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dms_record_id TEXT UNIQUE,
                document_type TEXT NOT NULL,
                title TEXT NOT NULL,
                reference_no TEXT NOT NULL UNIQUE,
                doc_date TEXT NOT NULL,
                file_name TEXT NOT NULL,
                sha256 TEXT NOT NULL UNIQUE,
                uploaded_at TEXT NOT NULL
            )
            """
        )


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)

    return wrapper


LOGIN_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Mock DMS — Sign In</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f4f6f8; display: flex; justify-content: center; padding-top: 80px; }
    .card { background: #fff; padding: 28px; border-radius: 8px; width: 340px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
    h2 { margin-top: 0; }
    label { display: block; margin-top: 12px; font-weight: 600; font-size: 14px; }
    input { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
    button { margin-top: 18px; width: 100%; padding: 10px; background: #1d4ed8; color: #fff; border: 0; border-radius: 5px; cursor: pointer; }
    .error { background: #fee2e2; color: #991b1b; padding: 10px; border-radius: 5px; margin-bottom: 12px; font-size: 14px; }
  </style>
</head>
<body>
  <div class="card">
    <h2>Mock DMS Login</h2>
    {% if error %}
      <div id="login-error" data-testid="login-error" class="error">{{ error }}</div>
    {% endif %}
    <form method="post">
      <label for="username">Username</label>
      <input id="username" data-testid="username" name="username" type="text" required>
      <label for="password">Password</label>
      <input id="password" data-testid="password" name="password" type="password" required>
      <button id="login-btn" data-testid="login-btn" type="submit">Sign In</button>
    </form>
  </div>
</body>
</html>
"""

DASHBOARD_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Mock DMS — Archive</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f4f6f8; margin: 0; padding: 24px; }
    .container { max-width: 1020px; margin: 0 auto; }
    .topbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
    .card { background: #fff; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 1px 6px rgba(0,0,0,.06); }
    .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
    label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 4px; }
    input, select { width: 100%; padding: 8px; box-sizing: border-box; }
    button { padding: 9px 16px; background: #1d4ed8; color: #fff; border: 0; border-radius: 5px; cursor: pointer; }
    .btn-secondary { background: #475569; text-decoration: none; color: #fff; padding: 8px 14px; border-radius: 5px; font-size: 14px; }
    .alert-ok { background: #dcfce7; color: #166534; padding: 12px; border-radius: 6px; margin-bottom: 16px; }
    .alert-err { background: #fee2e2; color: #991b1b; padding: 12px; border-radius: 6px; margin-bottom: 16px; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { border-bottom: 1px solid #e2e8f0; padding: 10px 8px; text-align: left; }
    th { background: #f8fafc; }
    .search-row { display: flex; gap: 8px; margin-bottom: 14px; }
    .search-row input { max-width: 320px; }
  </style>
</head>
<body>
  <div class="container">
    <div class="topbar">
      <h1>Mock DMS — Test Repository</h1>
      <div>
        <span style="margin-right:12px;">Signed in as <strong>{{ user }}</strong></span>
        <a id="logout-btn" data-testid="logout-btn" class="btn-secondary" href="{{ url_for('logout') }}">Logout</a>
      </div>
    </div>

    {% if success %}
      <div id="status-success" data-testid="status-success" class="alert-ok">
        Document archived successfully. Record ID:
        <strong id="dms-record-id" data-testid="dms-record-id">{{ success }}</strong>
      </div>
    {% endif %}

    {% if error %}
      <div id="status-error" data-testid="status-error" class="alert-err">{{ error }}</div>
    {% endif %}

    <div class="card">
      <h3>Upload &amp; Archive Document</h3>
      <form method="post" action="{{ url_for('upload') }}" enctype="multipart/form-data">
        <div class="grid">
          <div>
            <label for="document-type">Document Type</label>
            <select id="document-type" data-testid="document-type" name="document_type">
              <option value="contract">contract</option>
              <option value="invoice">invoice</option>
              <option value="certificate">certificate</option>
            </select>
          </div>
          <div>
            <label for="reference-no">Reference No</label>
            <input id="reference-no" data-testid="reference-no" name="reference_no" type="text" placeholder="REF-001">
          </div>
          <div>
            <label for="title">Title</label>
            <input id="title" data-testid="title" name="title" type="text" placeholder="Test Contract">
          </div>
          <div>
            <label for="doc-date">Document Date</label>
            <input id="doc-date" data-testid="doc-date" name="doc_date" type="text" placeholder="2026-12-01">
          </div>
          <div style="grid-column: span 2;">
            <label for="file-input">File (PDF / JPG / PNG)</label>
            <input id="file-input" data-testid="file-input" name="file" type="file" accept=".pdf,.jpg,.png">
          </div>
        </div>
        <button id="upload-btn" data-testid="upload-btn" type="submit" style="margin-top:14px;">Archive Document</button>
      </form>
    </div>

    <div class="card">
      <h3>Archived Documents ({{ docs|length }})</h3>
      <form method="get" action="{{ url_for('dashboard') }}" class="search-row">
        <input id="search-input" data-testid="search-input" name="q" type="text" value="{{ query }}" placeholder="Search by Reference No or Title">
        <button id="search-btn" data-testid="search-btn" type="submit">Search</button>
        <a id="clear-search-btn" data-testid="clear-search-btn" class="btn-secondary" href="{{ url_for('dashboard') }}">Reset</a>
      </form>

      <table id="documents-table" data-testid="documents-table">
        <thead>
          <tr>
            <th>Record ID</th>
            <th>Reference No</th>
            <th>Title</th>
            <th>Type</th>
            <th>Date</th>
            <th>Filename</th>
            <th>Uploaded (UTC)</th>
          </tr>
        </thead>
        <tbody>
          {% for doc in docs %}
            <tr data-testid="doc-row" data-reference="{{ doc['reference_no'] }}">
              <td data-testid="cell-record-id">{{ doc['dms_record_id'] }}</td>
              <td data-testid="cell-reference-no">{{ doc['reference_no'] }}</td>
              <td data-testid="cell-title">{{ doc['title'] }}</td>
              <td data-testid="cell-type">{{ doc['document_type'] }}</td>
              <td data-testid="cell-date">{{ doc['doc_date'] }}</td>
              <td data-testid="cell-filename">{{ doc['file_name'] }}</td>
              <td data-testid="cell-uploaded-at">{{ doc['uploaded_at'] }}</td>
            </tr>
          {% else %}
            <tr><td id="no-results" data-testid="no-results" colspan="7">No archived documents found.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == DMS_USER and password == DMS_PASS:
            session["logged_in"] = True
            session["user"] = username
            return redirect(url_for("dashboard"))
        error = "DMS_LOGIN_FAILED: Invalid username or password."
    return render_template_string(LOGIN_HTML, error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def dashboard():
    query = request.args.get("q", "").strip()
    success = request.args.get("success")
    error = request.args.get("error")

    with get_db() as conn:
        if query:
            like = f"%{query}%"
            docs = conn.execute(
                "SELECT * FROM documents WHERE reference_no LIKE ? OR title LIKE ? ORDER BY id DESC",
                (like, like),
            ).fetchall()
        else:
            docs = conn.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()

    return render_template_string(
        DASHBOARD_HTML,
        user=session.get("user"),
        docs=docs,
        query=query,
        success=success,
        error=error,
    )


@app.route("/upload", methods=["POST"])
@login_required
def upload():
    doc_type = request.form.get("document_type", "").strip()
    title = request.form.get("title", "").strip()
    ref_no = request.form.get("reference_no", "").strip()
    doc_date = request.form.get("doc_date", "").strip()
    uploaded_file = request.files.get("file")

    if not all([doc_type, title, ref_no, doc_date]) or not uploaded_file or not uploaded_file.filename:
        return redirect(url_for("dashboard", error="MISSING_METADATA: All metadata fields and a file are required."))

    ext = Path(uploaded_file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return redirect(url_for("dashboard", error=f"INVALID_FILE_TYPE: {ext} is not allowed."))

    file_bytes = uploaded_file.read()
    sha256 = hashlib.sha256(file_bytes).hexdigest()
    safe_name = secure_filename(uploaded_file.filename)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    with get_db() as conn:
        existing = conn.execute(
            "SELECT dms_record_id FROM documents WHERE reference_no = ? OR sha256 = ?",
            (ref_no, sha256),
        ).fetchone()
        if existing:
            return redirect(
                url_for(
                    "dashboard",
                    error=f"DUPLICATE_DOCUMENT: Already archived as {existing['dms_record_id']}.",
                )
            )

        cursor = conn.execute(
            """
            INSERT INTO documents (document_type, title, reference_no, doc_date, file_name, sha256, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (doc_type, title, ref_no, doc_date, safe_name, sha256, now_iso),
        )
        row_id = cursor.lastrowid
        record_id = f"MOCK-DMS-{row_id:04d}"
        conn.execute("UPDATE documents SET dms_record_id = ? WHERE id = ?", (record_id, row_id))

    (UPLOAD_DIR / f"{record_id}_{safe_name}").write_bytes(file_bytes)
    return redirect(url_for("dashboard", success=record_id))


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5050, debug=True)