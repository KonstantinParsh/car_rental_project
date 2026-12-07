from src.core.config import DB_PATH
from src.car_rental.crud import search_child_by_keyword

print(search_child_by_keyword(DB_PATH, "ван"))        
print(search_child_by_keyword(DB_PATH, "ИВАНОВ"))     
print(search_child_by_keyword(DB_PATH, ""))           
print(search_child_by_keyword(DB_PATH, "несуществует"))