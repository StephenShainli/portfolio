"""
Database Module for Portfolio Website
Handles database operations for contacts and visitor statistics.

- Local dev: SQLite (default)
- Production: PostgreSQL (when DATABASE_URL is set, e.g. on Render)
"""

import sqlite3
import os
from urllib.parse import urlparse

try:
    import psycopg2
    import psycopg2.extras
except Exception:
    psycopg2 = None

# Database file path
DB_PATH = os.path.join(os.path.dirname(__file__), 'portfolio.db')
DATABASE_URL = os.environ.get('DATABASE_URL', '').strip()

def _is_postgres_enabled():
    return bool(DATABASE_URL)

def _get_postgres_dsn():
    """
    Render typically provides DATABASE_URL like:
      postgres://user:pass@host:port/dbname
    psycopg2 accepts postgresql:// as well; we'll normalize.
    """
    if not DATABASE_URL:
        return None
    if DATABASE_URL.startswith('postgres://'):
        return 'postgresql://' + DATABASE_URL[len('postgres://'):]
    return DATABASE_URL

def _pg_connect():
    if psycopg2 is None:
        raise RuntimeError("psycopg2 is not installed but DATABASE_URL is set.")
    dsn = _get_postgres_dsn()
    parsed = urlparse(dsn)
    sslmode = 'require'
    # Local Postgres usually doesn't want sslmode=require
    if parsed.hostname in ('localhost', '127.0.0.1'):
        sslmode = os.environ.get('PGSSLMODE', 'prefer')
    return psycopg2.connect(dsn, sslmode=sslmode)

def _sqlite_connect():
    return sqlite3.connect(DB_PATH)

def init_database():
    """Initialize the database with required tables"""
    if _is_postgres_enabled():
        conn = _pg_connect()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW()
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stats (
                    id INTEGER PRIMARY KEY,
                    visitor_count INTEGER DEFAULT 0,
                    last_updated TIMESTAMPTZ DEFAULT NOW()
                )
            """)
            cursor.execute("""
                INSERT INTO stats (id, visitor_count)
                VALUES (1, 0)
                ON CONFLICT (id) DO NOTHING
            """)
            conn.commit()
            print("PostgreSQL initialized successfully!")
        finally:
            conn.close()
        return

    conn = _sqlite_connect()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_count INTEGER DEFAULT 0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('SELECT COUNT(*) FROM stats')
    if cursor.fetchone()[0] == 0:
        cursor.execute('INSERT INTO stats (visitor_count) VALUES (0)')

    conn.commit()
    conn.close()
    print("SQLite initialized successfully!")

def add_contact(name, email, message):
    """Add a new contact form submission"""
    try:
        if _is_postgres_enabled():
            conn = _pg_connect()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO contacts (name, email, message) VALUES (%s, %s, %s)",
                    (name, email, message),
                )
                conn.commit()
                return True
            finally:
                conn.close()

        conn = _sqlite_connect()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO contacts (name, email, message)
            VALUES (?, ?, ?)
        ''', (name, email, message))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding contact: {e}")
        return False

def get_all_contacts():
    """Retrieve all contact submissions"""
    try:
        if _is_postgres_enabled():
            conn = _pg_connect()
            try:
                cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
                cursor.execute("""
                    SELECT id, name, email, message, created_at
                    FROM contacts
                    ORDER BY created_at DESC
                """)
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()

        conn = _sqlite_connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, email, message, created_at
            FROM contacts
            ORDER BY created_at DESC
        ''')
        contacts = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return contacts
    except Exception as e:
        print(f"Error retrieving contacts: {e}")
        return []

def increment_visitor_count():
    """Increment and return the visitor count"""
    try:
        if _is_postgres_enabled():
            conn = _pg_connect()
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE stats
                    SET visitor_count = visitor_count + 1,
                        last_updated = NOW()
                    WHERE id = 1
                    RETURNING visitor_count
                """)
                row = cursor.fetchone()
                if row is None:
                    cursor.execute("INSERT INTO stats (id, visitor_count) VALUES (1, 1) ON CONFLICT (id) DO UPDATE SET visitor_count = stats.visitor_count + 1 RETURNING visitor_count")
                    row = cursor.fetchone()
                conn.commit()
                return int(row[0])
            finally:
                conn.close()

        conn = _sqlite_connect()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE stats
            SET visitor_count = visitor_count + 1,
                last_updated = CURRENT_TIMESTAMP
            WHERE id = 1
        ''')
        cursor.execute('SELECT visitor_count FROM stats WHERE id = 1')
        count = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        return count
    except Exception as e:
        print(f"Error incrementing visitor count: {e}")
        return 0

def get_visitor_count():
    """Get the current visitor count"""
    try:
        if _is_postgres_enabled():
            conn = _pg_connect()
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT visitor_count FROM stats WHERE id = 1")
                row = cursor.fetchone()
                return int(row[0]) if row else 0
            finally:
                conn.close()

        conn = _sqlite_connect()
        cursor = conn.cursor()
        cursor.execute('SELECT visitor_count FROM stats WHERE id = 1')
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except Exception as e:
        print(f"Error getting visitor count: {e}")
        return 0

# Initialize database when module is imported
if __name__ == '__main__':
    init_database()
    if _is_postgres_enabled():
        print("Database: PostgreSQL (DATABASE_URL set)")
    else:
        print(f"Database: SQLite ({DB_PATH})")
