from src.core.config import DB_PATH
from src.car_rental.crud import get_all, get_by_id

print(get_all(DB_PATH, "cars"))
print(get_all(DB_PATH, "clients"))
print(get_by_id(DB_PATH, "cars", 1))
print(get_by_id(DB_PATH, "cars", 9999))