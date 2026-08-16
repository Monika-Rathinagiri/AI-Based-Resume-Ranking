import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="12345",
        database="resume_ranking",
        charset="utf8mb4",
        collation="utf8mb4_general_ci"
    )
    return conn
