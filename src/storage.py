
import sqlite3
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

STORAGE_DIR = PROJECT_ROOT / "storage"
WORKSPACES_DIR = STORAGE_DIR / "workspaces"
DATABASE_PATH = STORAGE_DIR / "metadata.db"


def initialize_storage():
    STORAGE_DIR.mkdir(exist_ok=True)
    WORKSPACES_DIR.mkdir(exist_ok=True)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workspace_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(workspace_id, filename)
            )
        """)


def validate_workspace_id(workspace_id):
    workspace_id = workspace_id.strip().lower()

    if not re.fullmatch(r"[a-z0-9_-]{1,50}", workspace_id):
        raise ValueError(
            "Workspace ID must contain only letters, "
            "numbers, hyphens, or underscores."
        )

    return workspace_id


def get_workspace_path(workspace_id):
    workspace_id = validate_workspace_id(workspace_id)

    workspace_path = WORKSPACES_DIR / workspace_id
    workspace_path.mkdir(parents=True, exist_ok=True)

    return workspace_path


def get_index_path(workspace_id):
    return get_workspace_path(workspace_id) / "faiss_index"


def register_document(workspace_id, filename, file_path):
    workspace_id = validate_workspace_id(workspace_id)

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            INSERT INTO documents (
                workspace_id, filename, file_path
            )
            VALUES (?, ?, ?)
            ON CONFLICT(workspace_id, filename)
            DO UPDATE SET file_path = excluded.file_path
        """, (workspace_id, filename, str(file_path)))


def get_documents(workspace_id):
    workspace_id = validate_workspace_id(workspace_id)

    with sqlite3.connect(DATABASE_PATH) as connection:
        rows = connection.execute("""
            SELECT filename, file_path, uploaded_at
            FROM documents
            WHERE workspace_id = ?
            ORDER BY uploaded_at DESC
        """, (workspace_id,)).fetchall()

    return rows
def get_workspaces():
    with sqlite3.connect(DATABASE_PATH) as connection:
        rows = connection.execute("""
            SELECT DISTINCT workspace_id
            FROM documents
            ORDER BY workspace_id
        """).fetchall()

    return [row[0] for row in rows]

def delete_document(workspace_id, filename):
    workspace_id = validate_workspace_id(workspace_id)

    with sqlite3.connect(DATABASE_PATH) as connection:
        row = connection.execute("""
            SELECT file_path
            FROM documents
            WHERE workspace_id = ? AND filename = ?
        """, (workspace_id, filename)).fetchone()

        if row is None:
            return False

        connection.execute("""
            DELETE FROM documents
            WHERE workspace_id = ? AND filename = ?
        """, (workspace_id, filename))

    # Delete the original PDF if it belongs to this workspace
    file_path = Path(row[0]).resolve()
    workspace_path = get_workspace_path(workspace_id).resolve()

    documents_path = (workspace_path / "documents").resolve()

    if file_path.is_relative_to(documents_path) and file_path.is_file():
        file_path.unlink()

    return True


initialize_storage()
