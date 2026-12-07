import shutil
import sqlite3
import tempfile
from pathlib import Path
 
from src.car_rental.crud import add_parent, search_child_by_keyword
from src.core.config import DB_PATH, get_connection


EVIL_BRAND = "x', 'M', 'R'); DROP TABLE clients; --"

EVIL_KEYWORD = "zzz%' OR 1=1 --"


def make_copy(tmp_dir: Path, name: str) -> Path:
    copy_path = tmp_dir / name
    shutil.copy2(DB_PATH, copy_path)
    return copy_path


def list_tables(db_path: Path) -> list[str]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%';"
        ).fetchall()
        return [row[0] for row in rows]
    finally:
        conn.close()


def naive_add_car(
    db_path: Path, brand: str, model: str, reg_number: str, many_statements: bool
) -> None:
    sql = (
        "INSERT INTO cars (brand, model, reg_number) "
        f"VALUES ('{brand}', '{model}', '{reg_number}');"
    )
    conn = get_connection(db_path)
    try:
        if many_statements:
            conn.executescript(sql)
        else:
            conn.execute(sql)
            conn.commit()
    finally:
        conn.close()


def naive_search(db_path: Path, keyword: str) -> list:
    sql = f"SELECT * FROM clients WHERE last_name LIKE '%{keyword}%';"
    conn = get_connection(db_path)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def demo_1_naive_execute(tmp_dir: Path) -> None:
    print("\n=== Опыт 1. Склейка строк + execute() ===")
    copy = make_copy(tmp_dir, "demo1.db")
    print("Таблицы до:   ", list_tables(copy))
    try:
        naive_add_car(copy, EVIL_BRAND, "Model", "REG", many_statements=False)
        print("Запрос выполнился без ошибок.")
    except sqlite3.Error as e:
        print(f"Ошибка: {e}")
        print("-> Python-метод execute() не принимает две команды сразу, это нас спасло.")
        print("   Но это лишь случайная защита: см. опыт 2.")
    print("Таблицы после:", list_tables(copy))
 
 
def demo_2_naive_executescript(tmp_dir: Path) -> None:
    print("\n=== Опыт 2. Склейка строк + executescript() ===")
    copy = make_copy(tmp_dir, "demo2.db")
    print("Таблицы до:   ", list_tables(copy))
    naive_add_car(copy, EVIL_BRAND, "Model", "REG", many_statements=True)
    after = list_tables(copy)
    print("Таблицы после:", after)
    if "clients" not in after:
        print("-> ИНЪЕКЦИЯ СРАБОТАЛА: таблица clients удалена (на копии).")
 
 
def demo_3_parameterized(tmp_dir: Path) -> None:
    print("\n=== Опыт 3. Параметризованный запрос из crud.py ===")
    copy = make_copy(tmp_dir, "demo3.db")
    print("Таблицы до:   ", list_tables(copy))
    car_id = add_parent(copy, EVIL_BRAND, "Model", "REG-SAFE")
    print("Таблицы после:", list_tables(copy))
 
    conn = get_connection(copy)
    try:
        brand = conn.execute("SELECT brand FROM cars WHERE id = ?;", (car_id,)).fetchone()[0]
    finally:
        conn.close()
    print(f"В поле brand лежит просто текст: {brand!r}")
    print("-> Запись добавлена как обычная строка, таблицы целы: инъекция не сработала.")
 
 
def main() -> None:
    if not DB_PATH.exists():
        print(f"Не найдена БД {DB_PATH}. Сначала выполните init_db.py и seed_data.py.")
        return
 
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        demo_1_naive_execute(tmp_dir)
        demo_2_naive_executescript(tmp_dir)
        demo_3_parameterized(tmp_dir)
 
    print("\nВременные копии удалены. Рабочая БД не менялась.")
    print("Вывод: значения нужно передавать через ?, а не вклеивать в текст запроса.")
 
 
if __name__ == "__main__":
    main()