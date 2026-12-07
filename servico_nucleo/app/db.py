from contextlib import contextmanager
import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

_pool = None


def get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="projecto34_pool",
            pool_size=5,
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "projecto34_riscos"),
            charset="utf8mb4",
        )
    return _pool


def get_connection():
    return get_pool().get_connection()


@contextmanager
def get_conexao():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()