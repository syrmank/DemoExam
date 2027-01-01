from PySide6.QtWidgets import QInputDialog
from db import run_query


def login():
    users = run_query("SELECT Логин, ID_пользователя, Роль_id, "
                      "CONCAT_WS(' ', Фамилия, Имя, Отчество) FROM Пользователь")
    accounts = {row[0]: row[1:] for row in users}
    name, accepted = QInputDialog.getItem(None, "Чудо Обувь: вход", "Логин:",
                                          ["Гость", *accounts], 0, False)
    if not accepted:
        return None
    return accounts.get(name, (None, 0, "Гость"))
