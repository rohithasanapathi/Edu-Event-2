import sqlite3

conn = sqlite3.connect('database.db')
cur = conn.cursor()

cur.execute("DELETE FROM attendance")
cur.execute("DELETE FROM registrations")
cur.execute("DELETE FROM users WHERE role='student'")

conn.commit()
conn.close()

print("All student data deleted!")