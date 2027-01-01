import mysql.connector
from PySide6.QtWidgets import QTableWidgetItem, QAbstractItemView


def run_query(sql, params=()):
    connection = mysql.connector.connect(host="localhost", user="root",
                                         password="root", database="shoes")
    cursor = connection.cursor()
    cursor.execute(sql, params)
    result = cursor.fetchall() if cursor.with_rows else cursor.lastrowid
    connection.commit()
    connection.close()
    return result


def fill_table(table, headers, rows):
    table.setRowCount(0)
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setRowCount(len(rows))
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    for row_number, row in enumerate(rows):
        for column, value in enumerate(row):
            table.setItem(row_number, column, QTableWidgetItem(str(value)))
    table.resizeColumnsToContents()
