import sqlite3
import pandas as pd

DB_NAME = "kmrl.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS passenger_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        station TEXT,
        time_slot TEXT,
        passenger_count INTEGER
    )
    """)

    conn.commit()
    conn.close()

def insert_data(station, time_slot, passenger_count):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO passenger_data (station, time_slot, passenger_count)
    VALUES (?, ?, ?)
    """, (station, time_slot, passenger_count))

    conn.commit()
    conn.close()

def fetch_data():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM passenger_data", conn)
    conn.close()
    return df
