import os
import pymysql


def get_conn():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "eidoo16"),
        database=os.getenv("DB_NAME", "libraryDB"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


def query(sql, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        conn.close()


def execute(sql, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.lastrowid
    finally:
        conn.close()


if __name__ == "__main__":
    a = query("SELECT COUNT(*) AS c FROM Author")[0]["c"]
    b = query("SELECT COUNT(*) AS c FROM Book")[0]["c"]
    r = query("SELECT COUNT(*) AS c FROM Review")[0]["c"]
    print(f"Connected: {a} authors, {b} books, {r} reviews")