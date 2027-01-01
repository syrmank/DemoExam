import sys
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtUiTools import QUiLoader
from db import run_query
from login import login
from catalog import show_catalog
from product import product_window
from cart import cart_window
from orders import show_orders, show_items, selected_order, delete_order, old_items

STYLE = """
* {font-family: Calibri; font-size: 11pt;}
QMainWindow, QDialog {background: #FFFFFF;}
QTabWidget::pane, QHeaderView::section {background: #D2F6E7;}
QPushButton {background: #70B2AF; padding: 5px;}
"""


def show_error(error_type, error, traceback):
    QMessageBox.critical(None, "Ошибка", f"Операция не выполнена:\n{error}")


def create_main_window(user_id, role, full_name):
    window = QUiLoader().load("main.ui")
    cart = {}
    window.lbl_logo.setPixmap(QPixmap("resources/Чудо Обувь.png").scaled(
        150, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    window.lbl_user.setText(full_name)
    window.tbl_catalog.setIconSize(QSize(80, 60))
    window.tbl_catalog.verticalHeader().setDefaultSectionSize(65)
    categories = run_query("SELECT Категория FROM Категория")
    window.cb_category.addItems(["Все", *[row[0] for row in categories]])
    window.cb_sort.addItems(["Без сортировки", "Цена по возрастанию", "Цена по убыванию"])
    for widget in (window.ed_search, window.cb_category, window.cb_sort, window.btn_cart):
        widget.setVisible(role > 0)
    window.tabs.setTabVisible(1, role in (1, 2))
    window.btn_edit.setVisible(role == 1)

    def refresh():
        show_catalog(window, role)
        show_orders(window)

    def open_product(row, column):
        if not role:
            QMessageBox.information(window, "Информация", "Для заказа войдите в систему")
            return
        product_window(window, window.tbl_catalog.item(row, 0).data(Qt.UserRole), cart)

    def open_cart():
        cart_window(window, cart, user_id, role)
        refresh()

    def edit_order():
        order_id = selected_order(window)
        if order_id:
            cart_window(window, old_items(order_id), user_id, role, order_id)
            refresh()

    def remove_order():
        delete_order(window)
        show_catalog(window, role)

    window.ed_search.textChanged.connect(lambda: show_catalog(window, role))
    window.cb_category.currentIndexChanged.connect(lambda: show_catalog(window, role))
    window.cb_sort.currentIndexChanged.connect(lambda: show_catalog(window, role))
    window.tbl_catalog.cellClicked.connect(open_product)
    window.tbl_orders.itemSelectionChanged.connect(lambda: show_items(window))
    window.btn_cart.clicked.connect(open_cart)
    window.btn_edit.clicked.connect(edit_order)
    window.btn_delete.clicked.connect(remove_order)
    window.btn_logout.clicked.connect(window.close)
    refresh()
    return window


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    app.setWindowIcon(QIcon("resources/Чудо Обувь.ico"))
    sys.excepthook = show_error
    while user := login():
        window = create_main_window(*user)
        window.show()
        app.exec()


if __name__ == "__main__":
    main()
