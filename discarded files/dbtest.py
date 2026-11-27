import mysql.connector

conn = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="6jgR22Bv90Server$$",
    database="bankheistdb"
)

print("connected:", conn.is_connected())
