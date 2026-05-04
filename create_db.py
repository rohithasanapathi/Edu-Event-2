import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# USERS
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# EVENTS
cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    venue TEXT,
    created_by TEXT
)
""")

# REGISTRATIONS (🔥 UNIQUE CONSTRAINT ADDED)
cursor.execute("""
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    event_id INTEGER,
    status TEXT DEFAULT 'pending',
    UNIQUE(username, event_id)
)
""")

# ATTENDANCE
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    event_id INTEGER,
    status TEXT
)
""")

# DEFAULT USERS
cursor.execute("INSERT OR IGNORE INTO users VALUES (1,'admin','admin123','admin')")
cursor.execute("INSERT OR IGNORE INTO users VALUES (2,'coord','coord123','coordinator')")
cursor.execute("INSERT OR IGNORE INTO users VALUES (3,'student','student123','student')")

conn.commit()
conn.close()

print("Database created successfully!")