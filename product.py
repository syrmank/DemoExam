from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QMessageBox
from PySide6.QtUiTools import QUiLoader
from db import run_query
from catalog import CATALOG_SQL, picture_path


def product_window(parent, product_id, cart):
    window = QUiLoader().load("product.ui", parent)
    product = next(row for row in run_query(CATALOG_SQL) if row[0] == product_id)
    window.lbl_photo.setPixmap(QPixmap(picture_path(product[1])).scaled(
        250, 200, Qt.KeepAspectRatio))
    window.lbl_info.setText(
        f"{product[2]}\n{product[3]}, {product[4]}\n{product[5]}\n\n"
        f"{product[6]}\n\nСостав: {product[7]}\n\nЦена: {product[8]} руб.")

    stock = run_query("SELECT ID_товар_склад, Размер_id, Доступно FROM Товар_склад "
                      "WHERE Товар_id=%s ORDER BY Размер_id", (product_id,))
    free = {}
    for stock_id, size, available in stock:
        left = available - cart.get(stock_id, 0)
        if left > 0:
            free[stock_id] = left
            window.cb_size.addItem(f"{size}", stock_id)

    def limit_quantity():
        window.sp_quantity.setMaximum(free.get(window.cb_size.currentData(), 1))

    def add_to_cart():
        stock_id = window.cb_size.currentData()
        cart[stock_id] = cart.get(stock_id, 0) + window.sp_quantity.value()
        QMessageBox.information(window, "Информация", "Товар добавлен в заказ")
        window.accept()

    window.btn_add.setEnabled(bool(free))
    window.cb_size.currentIndexChanged.connect(limit_quantity)
    window.btn_add.clicked.connect(add_to_cart)
    window.btn_back.clicked.connect(window.reject)
    limit_quantity()
    window.exec()
