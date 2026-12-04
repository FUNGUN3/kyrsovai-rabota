"""Работа с PostgreSQL: единая точка подключения."""

import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "game_shop",
    "user": "shop_user",
    "password": "shop_pass",
}


def get_connection():
    """Открыть новое соединение с БД."""
    return psycopg2.connect(**DB_CONFIG)


def query(sql, params=None, fetch=True):
    """Выполнить SELECT и вернуть строки."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params or ())
            return cur.fetchall() if fetch else cur.rowcount
    finally:
        conn.close()


def execute(sql, params=None):
    """Выполнить INSERT/UPDATE/DELETE с фиксацией."""
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql, params or ())
                return cur.rowcount
    finally:
        conn.close()