import sqlite3
from pathlib import Path

from src.core.config import get_connection, logger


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