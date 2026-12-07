from src.core.config import DB_PATH, get_connection
from src.car_rental.crud import add_parent, add_child


def count(table: str) -> int:
    conn = get_connection(DB_PATH)
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
    finally:
        conn.close()


cars_before, clients_before = count("cars"), count("clients")

# 1. родитель добавляется и возвращает id
car_id = add_parent(DB_PATH, "Skoda", "Octavia", "D444DD64")
assert isinstance(car_id, int)
assert count("cars") == cars_before + 1

# 2. дочерняя запись с существующим родителем
client_id = add_child(DB_PATH, "Олег", "Орлов", None, "4444 444444",
                      "+79004444444", "2026-12-07", car_id)
assert isinstance(client_id, int)
assert count("clients") == clients_before + 1

# 3. несуществующий родитель: None, сообщение, запись не добавлена
result = add_child(DB_PATH, "Тест", "Тестов", None, "5555 555555",
                   "+79005555555", "2026-12-07", 9999)
assert result is None
assert count("clients") == clients_before + 1

print("Все проверки пройдены.")