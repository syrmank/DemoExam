import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QColor
from db import run_query, fill_table

CATALOG_SQL = """
SELECT t.ID_товар, t.Изображение, t.Наименование_товара, k.Категория, pk.Подкатегория,
       p.Производство, t.Описание, t.Состав, t.Цена,
       GROUP_CONCAT(IF(s.Доступно>0, s.Размер_id, NULL) ORDER BY s.Размер_id SEPARATOR ', '),
       IFNULL(SUM(s.Доступно), 0)
FROM Товар t
JOIN Категория k ON k.ID_категория=t.Категория_id
JOIN Подкатегория pk ON pk.ID_подкатегория=t.Подкатегория_id
JOIN Производство p ON p.ID_производство=t.Производство_id
LEFT JOIN Товар_склад s ON s.Товар_id=t.ID_товар
GROUP BY t.ID_товар
"""
HEADERS = ["Фото", "Наименование", "Категория", "Подкатегория", "Производство",
           "Описание", "Состав", "Цена, руб.", "Размеры", "Наличие"]


def picture_path(file_name):
    path = f"resources/Images/{file_name}"
    return path if os.path.isfile(path) else "resources/picture.png"


def show_catalog(window, role):
    rows = run_query(CATALOG_SQL)
    if role:
        text = window.ed_search.text().lower()
        category = window.cb_category.currentText()
        sort_mode = window.cb_sort.currentIndex()
        rows = [row for row in rows
                if text in row[2].lower() and category in ("Все", row[3])]
        if sort_mode:
            rows.sort(key=lambda row: row[8], reverse=sort_mode == 2)
    table = window.tbl_catalog
    fill_table(table, HEADERS,
               [("", *row[2:10], "мало" if row[10] <= 5 else "много") for row in rows])
    for number, row in enumerate(rows):
        table.item(number, 0).setIcon(QIcon(picture_path(row[1])))
        table.item(number, 0).setData(Qt.UserRole, row[0])
        table.item(number, 5).setToolTip(row[6])
        table.item(number, 6).setToolTip(row[7])
        if row[10] <= 3:
            for column in range(len(HEADERS)):
                table.item(number, column).setBackground(QColor("#FF8080"))
    for column, width in ((0, 90), (5, 200), (6, 200)):
        table.setColumnWidth(column, width)
