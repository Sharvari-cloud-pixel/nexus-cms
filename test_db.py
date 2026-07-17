import mysql.connector

try:
    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password=""
    )
    print("SUCCESS")
except Exception as e:
    print(f"FAILED: {e}")
