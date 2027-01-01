from PySide6.QtWidgets import QMessageBox
from db import run_query, fill_table


def show_orders(window):
    fill_table(window.tbl_orders, ["№", "Дата", "ФИО клиента"], run_query(
        "SELECT z.ID_заказ, z.Дата_заказа, CONCAT_WS(' ', u.Фамилия, u.Имя, u.Отчество) "
        "FROM Заказ z JOIN Пользователь u ON u.ID_пользователя=z.Пользователь_id "
        "ORDER BY z.ID_заказ"))
    window.tbl_items.setRowCount(0)
    window.lbl_total.setText("")


def selected_order(window):
    row = window.tbl_orders.currentRow()
    if row < 0:
        QMessageBox.warning(window, "Предупреждение", "Выберите заказ")
        return None
    return int(window.tbl_orders.item(row, 0).text())


def show_items(window):
    row = window.tbl_orders.currentRow()
    if row < 0:
        return
    items = run_query(
        "SELECT t.Наименование_товара, s.Размер_id, c.Количество, t.Цена, c.Количество*t.Цена "
        "FROM Товар_склад_заказ c "
        "JOIN Товар_склад s ON s.ID_товар_склад=c.Товар_склад_id "
        "JOIN Товар t ON t.ID_товар=s.Товар_id WHERE c.Заказ_id=%s",
        (int(window.tbl_orders.item(row, 0).text()),))
    fill_table(window.tbl_items, ["Модель", "Размер", "Кол-во", "Цена", "Сумма"], items)
    window.lbl_total.setText(f"Итого по заказу: {sum(item[4] for item in items)} руб.")


def old_items(order_id):
    return dict(run_query("SELECT Товар_склад_id, Количество FROM Товар_склад_заказ "
                          "WHERE Заказ_id=%s", (order_id,)))


def change_stock(stock_id, delta):
    run_query("UPDATE Товар_склад SET Доступно=Доступно+%s WHERE ID_товар_склад=%s",
              (delta, stock_id))


def save_items(order_id, items):
    for stock_id, quantity in old_items(order_id).items():
        change_stock(stock_id, quantity)
    run_query("DELETE FROM Товар_склад_заказ WHERE Заказ_id=%s", (order_id,))
    for stock_id, quantity in items.items():
        run_query("INSERT INTO Товар_склад_заказ (Заказ_id, Товар_склад_id, Количество) "
                  "VALUES (%s, %s, %s)", (order_id, stock_id, quantity))
        change_stock(stock_id, -quantity)


def delete_order(window):
    order_id = selected_order(window)
    if not order_id:
        return
    answer = QMessageBox.question(window, "Удаление",
                                  f"Удалить заказ №{order_id}? Отменить это нельзя.")
    if answer == QMessageBox.Yes:
        save_items(order_id, {})
        run_query("DELETE FROM Заказ WHERE ID_заказ=%s", (order_id,))
        show_orders(window)
