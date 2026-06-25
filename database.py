import sqlite3
from tabulate import tabulate
from sqlite3 import Error

DB_NAME = 'kent.db'

def sql_connect():
    try:
        con = sqlite3.connect('kent.db')
        return con
    except Error:
        print(Error)


def sql_table_create():
    with sqlite3.connect(DB_NAME) as con:
        cursorObj = con.cursor()
        cursorObj.execute("""
            CREATE TABLE IF NOT EXISTS kents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,          -- Имя/Прозвище кента
                skills TEXT NOT NULL,        -- Сильные стороны / Скиллы
                status TEXT DEFAULT 'Кент'   -- Звание (например: Пахан, Суетолог, Спившийся)
            )
        """)
        con.commit()


def sql_table_drop():
    with sqlite3.connect(DB_NAME) as con:
        cursorObj = con.cursor()
        cursorObj.execute(
            """INSERT INTO kents (name, skills, status) 
               VALUES (?, ?, ?, ?)""",
            (name, float(skills), status)
        )
        con.commit()

def sql_table_insert():
    with sqlite3.connect(DB_NAME) as con:
        cursorObj = con.cursor()
        cursorObj.execute("SELECT id, name, status FROM kents")
        rows = cursorObj.fetchall()
        return rows

def sql_table_select_one():
    with sqlite3.connect(DB_NAME) as con:
        cursorObj = con.cursor()
        cursorObj.execute("SELECT id, name, skills, status FROM kents WHERE id = ?", (kent_id,))
        return cursorObj.fetchone()


def sql_table_delete(kent_id):
    with sqlite3.connect(DB_NAME) as con:
        cursor = con.cursor()
        cursor.execute("SELECT id FROM kents WHERE id = ?", (kent_id,))
        if cursor.fetchone() is None:
            return False
        cursor.execute("DELETE FROM kents WHERE id = ?", (kent_id,))
        con.commit()
        return True


con = sql_connect()
sql_table_create()
sql_table_insert()