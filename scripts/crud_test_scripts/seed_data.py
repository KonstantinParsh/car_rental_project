import sqlite3
from pathlib import Path

from src.core.config import DB_PATH, get_connection, logger

CARS = [
    ("Toyota", "Camry", "A111AA64"),
    ("Kia", "Rio", "B222BB64"),
    ("Lada", "Vesta", "C333CC64"),
]

CLIENTS = [
    ("Иван", "Иванов", "Иванович", "1111 111111", "+79001111111", 0, "2026-12-01"),
    ("Пётр", "Петров", None, "2222 222222", "+79002222222", 0, "2026-12-02"),
    ("Анна", "Сидорова", "Олеговна", "3333 333333", "+79003333333", 1, "2026-12-03"),
]


def seed(db_path: Path) -> None:
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM cars;")
        if cursor.fetchone()[0] > 0:
            print("В таблице cars уже есть данные, заполнение пропущено.")
            return

        cursor.executemany(
            "INSERT INTO cars (brand, model, reg_number) VALUES (?, ?, ?)",
            CARS,
        )

        cursor.execute("SELECT id FROM cars ORDER BY id;")
        car_ids = [row[0] for row in cursor.fetchall()]

        clients = [
            (first, last, patr, lic, phone, car_ids[car_index], date)
            for first, last, patr, lic, phone, car_index, date in CLIENTS
        ]
        cursor.executemany(
            "INSERT INTO clients "
            "(first_name, last_name, patronymic, license_number, phone, car_id, rental_date) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            clients,
        )

        conn.commit()
        print(f"Добавлено машин: {len(CARS)}, клиентов: {len(clients)}.")
        logger.info("[УСПЕХ] БД заполнена тестовыми данными.")

    except sqlite3.Error as e:
        print(f"Ошибка при заполнении БД: {e}")
        logger.error(f"[ОШИБКА] seed: {e}")
        if conn:
            conn.rollback()

    finally:
        if conn:
            conn.close()


def main() -> None:
    seed(DB_PATH)


if __name__ == "__main__":
    main()