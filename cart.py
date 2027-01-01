from PySide6.QtCore import QDate
from PySide6.QtWidgets import QInputDialog, QMessageBox
from PySide6.QtUiTools import QUiLoader
from db import run_query, fill_table
from orders import save_items


# order_id=None: новый заказ из корзины, иначе редактирование администратором
def cart_window(parent, items, user_id, role, order_id=None):
    window = QUiLoader().load("cart.ui", parent)
    clients = run_query("SELECT ID_пользователя, CONCAT_WS(' ', Фамилия, Имя, Отчество) "
                        "FROM Пользователь WHERE Роль_id=3")
    for client_id, full_name in clients:
        window.cb_client.addItem(full_name, client_id)
    window.cb_client.setVisible(role != 3)
    window.date_order.setDate(QDate.currentDate())
    window.date_order.setEnabled(order_id is not None)
    window.btn_cancel.setVisible(order_id is None)
    window.btn_quantity.setVisible(order_id is None)
    if order_id:
        owner, order_date = run_query(
            "SELECT Пользователь_id, Дата_заказа FROM Заказ WHERE ID_заказ=%s", (order_id,))[0]
        window.cb_client.setCurrentIndex(window.cb_client.findData(owner))
        window.cb_client.setEnabled(False)
        window.date_order.setDate(QDate(order_date.year, order_date.month, order_date.day))
        window.setWindowTitle("Редактирование заказа")

    positions = {row[0]: row[1:] for row in run_query(
        "SELECT s.ID_товар_склад, t.Наименование_товара, s.Размер_id, t.Цена, s.Доступно "
        "FROM Товар_склад s JOIN Товар t ON t.ID_товар=s.Товар_id")}

    def show_cart():
        rows = []
        for stock_id, quantity in items.items():
            name, size, price, _ = positions[stock_id]
            rows.append((stock_id, name, size, quantity, price, quantity * price))
        fill_table(window.tbl_cart, ["Код", "Модель", "Размер", "Кол-во", "Цена", "Сумма"], rows)
        window.lbl_total.setText(f"Итого: {sum(row[5] for row in rows)} руб.")

    def selected_item():
        row = window.tbl_cart.currentRow()
        if row < 0:
            QMessageBox.warning(window, "Предупреждение", "Выберите позицию")
            return None
        return int(window.tbl_cart.item(row, 0).text())

    def change_quantity():
        stock_id = selected_item()
        if stock_id:
            quantity, accepted = QInputDialog.getInt(
                window, "Количество", "Новое количество:",
                items[stock_id], 1, positions[stock_id][3])
            if accepted:
                items[stock_id] = quantity
                show_cart()

    def remove_item():
        stock_id = selected_item()
        if stock_id:
            del items[stock_id]
            show_cart()

    def cancel_order():
        items.clear()
        window.reject()

    def save_order():
        if not items:
            QMessageBox.warning(window, "Предупреждение", "В заказе нет товаров")
            return
        client_id = user_id if role == 3 else window.cb_client.currentData()
        order_date = window.date_order.date().toString("yyyy-MM-dd")
        number = order_id
        if number:
            run_query("UPDATE Заказ SET Дата_заказа=%s WHERE ID_заказ=%s", (order_date, number))
        else:
            number = run_query("INSERT INTO Заказ (Дата_заказа, Пользователь_id) "
                               "VALUES (%s, %s)", (order_date, client_id))
        save_items(number, items)
        items.clear()
        QMessageBox.information(window, "Информация", f"Заказ №{number} сохранён")
        window.accept()

    window.btn_quantity.clicked.connect(change_quantity)
    window.btn_remove.clicked.connect(remove_item)
    window.btn_cancel.clicked.connect(cancel_order)
    window.btn_save.clicked.connect(save_order)
    window.btn_back.clicked.connect(window.reject)
    show_cart()
    window.exec()
