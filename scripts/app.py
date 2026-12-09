import sqlite3
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.car_rental.crud import (  # noqa: E402
    add_child,
    add_parent,
    delete_record,
    get_all,
    get_by_id,
    search_child_by_keyword,
    update_record,
)
from src.core.config import DB_PATH  # noqa: E402

CARS_COLUMNS = ("id", "brand", "model", "reg_number")
CARS_HEADERS = {
    "id": "№",
    "brand": "Марка",
    "model": "Модель",
    "reg_number": "Гос. номер",
}

CLIENTS_COLUMNS = (
    "id",
    "first_name",
    "last_name",
    "patronymic",
    "license_number",
    "phone",
    "car_id",
    "rental_date",
)
CLIENTS_HEADERS = {
    "id": "№",
    "first_name": "Имя",
    "last_name": "Фамилия",
    "patronymic": "Отчество",
    "license_number": "Вод. удостоверение",
    "phone": "Телефон",
    "car_id": "ID авто",
    "rental_date": "Дата проката",
}


class CarRentalApp:
    """Графический интерфейс на Tkinter для БД проката автомобилей (ЛР8)."""

    def __init__(self, root: tk.Tk, db_path: Path = DB_PATH) -> None:
        self.root = root
        self.db_path = db_path
        self.root.title("Прокат автомобилей — ЛР8")
        self.root.geometry("1020x660")

        self._build_ui()
        self._refresh_all()

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=10)
        container.pack(fill=tk.BOTH, expand=True)

        # --- Родительская таблица: cars ---
        cars_frame = ttk.LabelFrame(container, text="Автомобили (cars)", padding=8)
        cars_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        cars_toolbar = ttk.Frame(cars_frame)
        cars_toolbar.pack(fill=tk.X, pady=(0, 6))

        ttk.Button(
            cars_toolbar, text="Новый автомобиль", command=self.on_add_parent
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            cars_toolbar, text="Правка", command=self.on_edit_selected
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            cars_toolbar, text="Удалить", command=self.on_delete_selected
        ).pack(side=tk.LEFT)

        self.cars_tree = ttk.Treeview(
            cars_frame, columns=CARS_COLUMNS, show="headings", height=7
        )
        for col in CARS_COLUMNS:
            self.cars_tree.heading(col, text=CARS_HEADERS[col])
            width = 60 if col == "id" else 220
            anchor = tk.CENTER if col == "id" else tk.W
            self.cars_tree.column(col, width=width, anchor=anchor)

        cars_scroll = ttk.Scrollbar(
            cars_frame, orient=tk.VERTICAL, command=self.cars_tree.yview
        )
        self.cars_tree.configure(yscrollcommand=cars_scroll.set)
        self.cars_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cars_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.cars_tree.bind("<<TreeviewSelect>>", self._on_cars_select)

        # --- Дочерняя таблица: clients ---
        clients_frame = ttk.LabelFrame(container, text="Клиенты (clients)", padding=8)
        clients_frame.pack(fill=tk.BOTH, expand=True)

        clients_toolbar = ttk.Frame(clients_frame)
        clients_toolbar.pack(fill=tk.X, pady=(0, 6))

        ttk.Button(
            clients_toolbar, text="Добавить клиента", command=self.on_add_child
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            clients_toolbar, text="Правка", command=self.on_edit_selected
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            clients_toolbar, text="Удалить", command=self.on_delete_selected
        ).pack(side=tk.LEFT, padx=(0, 18))

        ttk.Label(clients_toolbar, text="Поиск по фамилии:").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            clients_toolbar, textvariable=self.search_var, width=24
        )
        self.search_entry.pack(side=tk.LEFT, padx=(0, 6))
        self.search_entry.bind("<Return>", lambda _event: self.on_search())

        ttk.Button(clients_toolbar, text="Искать", command=self.on_search).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        ttk.Button(clients_toolbar, text="Показать все", command=self.on_reset).pack(
            side=tk.LEFT
        )

        self.clients_tree = ttk.Treeview(
            clients_frame, columns=CLIENTS_COLUMNS, show="headings", height=9
        )
        for col in CLIENTS_COLUMNS:
            self.clients_tree.heading(col, text=CLIENTS_HEADERS[col])
            if col in ("id", "car_id"):
                width, anchor = 70, tk.CENTER
            else:
                width, anchor = 135, tk.W
            self.clients_tree.column(col, width=width, anchor=anchor)

        clients_scroll = ttk.Scrollbar(
            clients_frame, orient=tk.VERTICAL, command=self.clients_tree.yview
        )
        self.clients_tree.configure(yscrollcommand=clients_scroll.set)
        self.clients_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        clients_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.clients_tree.bind("<<TreeviewSelect>>", self._on_clients_select)

    def _on_cars_select(self, _event=None) -> None:
        if self.cars_tree.selection() and self.clients_tree.selection():
            self.clients_tree.selection_remove(self.clients_tree.selection())

    def _on_clients_select(self, _event=None) -> None:
        if self.clients_tree.selection() and self.cars_tree.selection():
            self.cars_tree.selection_remove(self.cars_tree.selection())

    @staticmethod
    def _fill_tree(tree: ttk.Treeview, rows: list) -> None:
        tree.delete(*tree.get_children())
        for row in rows:
            formatted = tuple("" if val is None else val for val in row)
            tree.insert("", tk.END, values=formatted)

    def _refresh_all(self) -> None:
        cars_rows = get_all(self.db_path, "cars")
        clients_rows = get_all(self.db_path, "clients")
        self._fill_tree(self.cars_tree, cars_rows)
        self._fill_tree(self.clients_tree, clients_rows)

    def _get_selected_record(self) -> tuple[str, int] | None:
        car_sel = self.cars_tree.selection()
        if car_sel:
            record_id = int(self.cars_tree.item(car_sel[0], "values")[0])
            return "cars", record_id

        client_sel = self.clients_tree.selection()
        if client_sel:
            record_id = int(self.clients_tree.item(client_sel[0], "values")[0])
            return "clients", record_id

        return None

    def _get_selected_car_id(self) -> str:
        car_sel = self.cars_tree.selection()
        if not car_sel:
            return ""
        values = self.cars_tree.item(car_sel[0], "values")
        return str(values[0]) if values else ""

    def _ask_modal_fields(
        self,
        title: str,
        field_specs: list[tuple[str, str, bool]],
        initial: dict[str, str] | None = None,
    ) -> dict[str, str] | None:
        """Открывает модальное окно Toplevel.
        field_specs: список (ключ, подпись, обязательное_ли_поле).
        """
        initial = initial or {}
        result: dict[str, str] | None = None
        entries: dict[str, ttk.Entry] = {}

        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        for row_idx, (key, label, required) in enumerate(field_specs):
            mark = " *" if required else ""
            ttk.Label(frame, text=f"{label}{mark}:").grid(
                row=row_idx, column=0, sticky=tk.W, pady=4, padx=(0, 8)
            )
            entry = ttk.Entry(frame, width=32)
            entry.grid(row=row_idx, column=1, sticky=tk.EW, pady=4)
            if key in initial and initial[key]:
                entry.insert(0, str(initial[key]))
            entries[key] = entry
            if row_idx == 0:
                entry.focus_set()

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(
            row=len(field_specs), column=0, columnspan=2, pady=(10, 0), sticky=tk.E
        )

        def on_ok() -> None:
            nonlocal result
            collected: dict[str, str] = {}
            for key, label, required in field_specs:
                val = entries[key].get().strip()
                if required and not val:
                    messagebox.showerror(
                        "Ошибка ввода",
                        f"Поле «{label}» обязательно для заполнения.",
                        parent=dialog,
                    )
                    return
                collected[key] = val
            result = collected
            dialog.destroy()

        def on_cancel() -> None:
            dialog.destroy()

        dialog.bind("<Return>", lambda _e: on_ok())
        dialog.bind("<Escape>", lambda _e: on_cancel())

        ttk.Button(btn_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_frame, text="Отмена", command=on_cancel).pack(side=tk.LEFT)

        self.root.wait_window(dialog)
        return result

    # --- Обработчики кнопок (граница приложения) ---

    def on_add_parent(self) -> None:
        try:
            specs = [
                ("brand", "Марка", True),
                ("model", "Модель", True),
                ("reg_number", "Гос. номер", True),
            ]
            data = self._ask_modal_fields("Новый автомобиль", specs)
            if data is None:
                return

            car_id = add_parent(
                self.db_path,
                brand=data["brand"],
                model=data["model"],
                reg_number=data["reg_number"],
            )
            self._refresh_all()
            messagebox.showinfo(
                "Успешно", f"Автомобиль добавлен (ID: {car_id})."
            )
        except sqlite3.IntegrityError as e:
            messagebox.showerror(
                "Ошибка целостности БД",
                f"Не удалось добавить автомобиль (возможно, гос. номер уже существует): {e}",
            )
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить автомобиль: {e}")

    def on_add_child(self) -> None:
        try:
            selected_car_id = self._get_selected_car_id()
            specs = [
                ("first_name", "Имя", True),
                ("last_name", "Фамилия", True),
                ("patronymic", "Отчество", False),
                ("license_number", "Вод. удостоверение", True),
                ("phone", "Телефон", True),
                ("rental_date", "Дата проката (ГГГГ-ММ-ДД)", True),
                ("car_id", "ID автомобиля", True),
            ]
            initial = {"car_id": selected_car_id} if selected_car_id else {}
            data = self._ask_modal_fields("Новый клиент", specs, initial=initial)
            if data is None:
                return

            try:
                car_id = int(data["car_id"])
            except ValueError as exc:
                raise ValueError("Ошибка ввода: ID автомобиля должен быть целым числом.") from exc

            patronymic = data["patronymic"] if data["patronymic"] else None

            client_id = add_child(
                self.db_path,
                first_name=data["first_name"],
                last_name=data["last_name"],
                patronymic=patronymic,
                license_number=data["license_number"],
                phone=data["phone"],
                rental_date=data["rental_date"],
                car_id=car_id,
            )
            if client_id is None:
                messagebox.showerror(
                    "Ошибка внешнего ключа",
                    f"Не удалось добавить клиента: автомобиля с ID={car_id} не существует.",
                )
                return

            self._refresh_all()
            messagebox.showinfo("Успешно", f"Клиент добавлен (ID: {client_id}).")
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Ошибка целостности БД", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить клиента: {e}")

    def on_edit_selected(self) -> None:
        try:
            selected = self._get_selected_record()
            if selected is None:
                messagebox.showinfo("Редактирование", "Выберите запись")
                return

            table_name, record_id = selected
            row = get_by_id(self.db_path, table_name, record_id)
            if row is None:
                messagebox.showerror("Ошибка", "Запись не найдена в базе данных.")
                self._refresh_all()
                return

            if table_name == "cars":
                # row: (id, brand, model, reg_number)
                fields_meta = [
                    ("brand", "Марка", row[1], "str", True),
                    ("model", "Модель", row[2], "str", True),
                    ("reg_number", "Гос. номер", row[3], "str", True),
                ]
            else:
                # row: (id, first_name, last_name, patronymic, license_number, phone, car_id, rental_date)
                fields_meta = [
                    ("first_name", "Имя", row[1], "str", True),
                    ("last_name", "Фамилия", row[2], "str", True),
                    ("patronymic", "Отчество", row[3] or "", "str", False),
                    ("license_number", "Вод. удостоверение", row[4], "str", True),
                    ("phone", "Телефон", row[5], "str", True),
                    ("car_id", "ID автомобиля", row[6], "int", True),
                    ("rental_date", "Дата проката", row[7], "str", True),
                ]

            updates: dict[str, object] = {}
            for col_name, label, current_val, col_type, required in fields_meta:
                new_raw = simpledialog.askstring(
                    "Редактирование записи",
                    f"{label} (ID={record_id}):",
                    initialvalue="" if current_val is None else str(current_val),
                    parent=self.root,
                )
                if new_raw is None:
                    return
                val = new_raw.strip()
                if required and not val:
                    raise ValueError(f"Ошибка ввода: поле «{label}» не может быть пустым.")
                if col_type == "int":
                    try:
                        updates[col_name] = int(val)
                    except ValueError as exc:
                        raise ValueError(
                            f"Ошибка ввода: «{label}» должно быть целым числом."
                        ) from exc
                else:
                    updates[col_name] = val if val else None

            ok = update_record(self.db_path, table_name, record_id, **updates)
            if not ok:
                messagebox.showerror(
                    "Ошибка обновления",
                    "Не удалось обновить запись (проверьте уникальность гос. номера и существование ID авто).",
                )
                return

            self._refresh_all()
            messagebox.showinfo("Успешно", "Запись успешно обновлена.")
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Ошибка целостности БД", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отредактировать запись: {e}")

    def on_delete_selected(self) -> None:
        try:
            selected = self._get_selected_record()
            if selected is None:
                messagebox.showinfo("Удаление", "Выберите запись")
                return

            table_name, record_id = selected
            entity_label = "автомобиль" if table_name == "cars" else "клиента"
            if not messagebox.askyesno(
                "Подтверждение удаления",
                f"Вы действительно хотите удалить {entity_label} с ID={record_id}?",
            ):
                return

            deleted = delete_record(self.db_path, table_name, record_id)
            if not deleted:
                messagebox.showerror(
                    "Ошибка удаления",
                    "Нельзя удалить: сначала удалите связанные записи",
                )
                return

            self._refresh_all()
            messagebox.showinfo("Успешно", "Запись удалена.")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Ошибка целостности БД", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить запись: {e}")

    def on_search(self) -> None:
        try:
            keyword = self.search_var.get().strip()
            rows = search_child_by_keyword(self.db_path, keyword)
            self._fill_tree(self.clients_tree, rows)

            if not rows:
                messagebox.showinfo("Поиск", "Найдено: 0")
        except Exception as e:
            messagebox.showerror("Ошибка поиска", f"Не удалось выполнить поиск: {e}")

    def on_reset(self) -> None:
        try:
            self.search_var.set("")
            self._refresh_all()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сбросить фильтр: {e}")


def main() -> None:
    root = tk.Tk()
    CarRentalApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
