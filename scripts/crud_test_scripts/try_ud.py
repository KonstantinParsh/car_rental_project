from src.core.config import DB_PATH
from src.car_rental.crud import (
    add_parent, add_child, get_by_id, update_record, delete_record,
)

car_id = add_parent(DB_PATH, "Test", "Car", "T000TT64")
client_id = add_child(DB_PATH, "Тест", "Тестов", None, "9999 999999",
                      "+79009999999", "2026-12-07", car_id)

assert update_record(DB_PATH, "clients", client_id, phone="+79001112233") is True
assert get_by_id(DB_PATH, "clients", client_id)[5] == "+79001112233"   # поле phone изменилось
assert update_record(DB_PATH, "clients", 99999, phone="+7") is False   # записи нет

try:
    update_record(DB_PATH, "clients", client_id, **{"phone = 'x' --": 1})
except ValueError as e:
    print("Защита от инъекции через имя поля сработала:", e)

assert delete_record(DB_PATH, "cars", car_id) is False      # у машины есть клиент
assert delete_record(DB_PATH, "clients", client_id) is True # сначала клиент
assert delete_record(DB_PATH, "cars", car_id) is True       # теперь машина
assert delete_record(DB_PATH, "cars", car_id) is False      # уже удалена

print("Все проверки пройдены.")