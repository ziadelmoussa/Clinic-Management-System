import pymysql
import hashlib

def connect_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='clinic_db'
    )


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
