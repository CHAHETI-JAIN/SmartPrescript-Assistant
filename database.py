import sqlite3

DB_NAME = "patient_history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prescriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            raw_text TEXT,
            structured_json TEXT,
            plain_english TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_prescription(raw_text, structured_json, plain_english):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO prescriptions (raw_text, structured_json, plain_english)
        VALUES (?, ?, ?)
    ''', (raw_text, structured_json, plain_english))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, structured_json, plain_english FROM prescriptions ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    init_db()
    print("Database setup complete! A new file named 'patient_history.db' has been created.")