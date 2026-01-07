import sqlite3

def get_connection():
    conn = sqlite3.connect("helpdesk.db")
    return conn
