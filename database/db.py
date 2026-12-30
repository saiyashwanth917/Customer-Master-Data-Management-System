from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "customer_mdm.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()

def fetch_customers(include_inactive=True):
    sql = "SELECT * FROM customers"
    if not include_inactive:
        sql += " WHERE status = 'Active'"
    sql += " ORDER BY customer_id DESC"
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(sql).fetchall()]

def get_customer(customer_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
        return dict(row) if row else None

def insert_customer(data):
    fields = ("external_id", "customer_name", "email", "phone", "address",
              "city", "state", "postal_code", "country", "status")
    values = [data.get(k) for k in fields]
    with get_connection() as conn:
        cur = conn.execute(
            f"INSERT INTO customers ({','.join(fields)}) VALUES ({','.join(['?']*len(fields))})",
            values
        )
        customer_id = cur.lastrowid
        conn.execute(
            "INSERT INTO audit_logs(customer_id, action, details) VALUES (?, ?, ?)",
            (customer_id, "CREATE", f"Created customer: {data.get('customer_name','')}")
        )
        conn.commit()
        return customer_id

def update_customer(customer_id, data):
    fields = ("external_id", "customer_name", "email", "phone", "address",
              "city", "state", "postal_code", "country", "status")
    assignments = ", ".join(f"{f} = ?" for f in fields)
    values = [data.get(k) for k in fields] + [customer_id]
    with get_connection() as conn:
        conn.execute(
            f"UPDATE customers SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE customer_id = ?",
            values
        )
        conn.execute(
            "INSERT INTO audit_logs(customer_id, action, details) VALUES (?, ?, ?)",
            (customer_id, "UPDATE", f"Updated customer: {data.get('customer_name','')}")
        )
        conn.commit()

def deactivate_customer(customer_id):
    with get_connection() as conn:
        conn.execute(
            "UPDATE customers SET status='Inactive', updated_at=CURRENT_TIMESTAMP WHERE customer_id=?",
            (customer_id,)
        )
        conn.execute(
            "INSERT INTO audit_logs(customer_id, action, details) VALUES (?, ?, ?)",
            (customer_id, "DEACTIVATE", "Customer marked inactive")
        )
        conn.commit()

def log_action(action, details, customer_id=None):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO audit_logs(customer_id, action, details) VALUES (?, ?, ?)",
            (customer_id, action, details)
        )
        conn.commit()

def fetch_audit_logs():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM audit_logs ORDER BY log_id DESC LIMIT 1000"
        ).fetchall()]

def save_import_history(filename, total, imported, rejected):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO import_history(filename,total_rows,imported_rows,rejected_rows) VALUES(?,?,?,?)",
            (filename, total, imported, rejected)
        )
        conn.commit()

def fetch_import_history():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM import_history ORDER BY import_id DESC"
        ).fetchall()]
