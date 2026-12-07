import sqlite3
from pathlib import Path

from src.core.config import get_connection, logger


ALLOWED_COLUMNS = {
    "cars": {"brand", "model", "reg_number"},
    "clients": {
        "first_name", "last_name", "patronymic",
        "license_number", "phone", "car_id", "rental_date",
    },
}
ALLOWED_TABLES = set(ALLOWED_COLUMNS)

def _check_table(table_name: str) -> None:
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Недопустимая таблица: {table_name}")


def add_parent(db_path: Path, brand: str, model: str, reg_number: str) -> int:
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO cars (brand, model, reg_number) VALUES (?, ?, ?)",
            (brand, model, reg_number),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        if conn:
            conn.close()


def add_child(
    db_path: Path,
    first_name: str,
    last_name: str,
    patronymic: str | None,
    license_number: str,
    phone: str,
    rental_date: str,
    car_id: int,
) -> int | None:
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clients "
            "(first_name, last_name, patronymic, license_number, phone, car_id, rental_date) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (first_name, last_name, patronymic, license_number, phone, car_id, rental_date),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        print(f"Не удалось добавить клиента: {e}")
        logger.error(f"add_child: {e}")
        if conn:
            conn.rollback()
        return None
    finally:
        if conn:
            conn.close()


def get_all(db_path: Path, table_name: str) -> list:
    _check_table(table_name)
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name};")
        return cursor.fetchall()
    finally:
        if conn:
            conn.close()


def get_by_id(db_path: Path, table_name: str, record_id: int):
    _check_table(table_name)
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name} WHERE id = ?;", (record_id,))
        return cursor.fetchone()
    finally:
        if conn:
            conn.close()


def update_record(db_path: Path, table_name: str, record_id: int, **fields) -> bool:
    _check_table(table_name)
    if not fields:
        raise ValueError("Не переданы поля для обновления")
    invalid = set(fields) - ALLOWED_COLUMNS[table_name]
    if invalid:
        raise ValueError(f"Недопустимые поля: {', '.join(sorted(invalid))}")

    set_part = ", ".join(f"{name} = ?" for name in fields)
    values = (*fields.values(), record_id)

    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(f"UPDATE {table_name} SET {set_part} WHERE id = ?;", values)
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError as e:
        print(f"Не удалось обновить запись: {e}")
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()


def delete_record(db_path: Path, table_name: str, record_id: int) -> bool:
    _check_table(table_name)
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {table_name} WHERE id = ?;", (record_id,))
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError as e:
        print(f"Не удалось удалить запись: {e}")
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()


def search_child_by_keyword(db_path: Path, keyword: str) -> list:
    conn = None
    try:
        conn = get_connection(db_path)
        conn.create_function("py_lower", 1, lambda s: s.lower() if s else s)
        cursor = conn.cursor()

        pattern = f"%{keyword.lower()}%"
        cursor.execute(
            "SELECT * FROM clients WHERE py_lower(last_name) LIKE ?;",
            (pattern,),
        )
        return cursor.fetchall()
    finally:
        if conn:
            conn.close()