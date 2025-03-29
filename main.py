import psycopg2
from PySide6 import QtWidgets

class MainWindow(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Пример QWidget")
        self.setGeometry(100, 100, 300, 200)

        self.second_window = None

        button_1 = QtWidgets.QPushButton("Добавить пользователя", self)
        button_1.clicked.connect(lambda: self.open_second_window(1))

        button_2 = QtWidgets.QPushButton("Отобразить таблицу", self)
        button_2.clicked.connect(lambda: self.open_second_window(2))

        button_3 = QtWidgets.QPushButton("Удалить пользователя", self)
        button_3.clicked.connect(lambda: self.open_second_window(3))

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(button_1)
        layout.addWidget(button_2)
        layout.addWidget(button_3)
        self.setLayout(layout)

    def open_second_window(self, n):
        self.second_window = SecondWindow()
        if n == 1:
            self.second_window.user_insert()
        elif n == 2:
            self.second_window.show_table()
        elif n == 3:
            self.second_window.delete_user()
        self.second_window.show()


class SecondWindow(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Users Table")

    def table_creation(self):
        cur.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        age INTEGER
                        )
                    """)
        conn.commit()

    def user_insert(self):

        name = QtWidgets.QLineEdit(placeholderText = "Введите имя")
        age = QtWidgets.QLineEdit(placeholderText = "Введите возраст")
        layout = QtWidgets.QVBoxLayout()
        confirm_button = QtWidgets.QPushButton("Нажмите для подтверждения")
        confirm_button.clicked.connect(lambda: self.insert_confirm(name, age))

        layout.addWidget(name)
        layout.addWidget(age)
        layout.addWidget(confirm_button)
        self.setLayout(layout)

    def insert_confirm(self, name, age):
        if not (name.text() == "") and not (age.text() == ""):
            cur.execute("INSERT INTO users (name, age) VALUES (%s, %s)", (name.text(), int(age.text())))
            conn.commit()
            print(QtWidgets.QMessageBox.information(None, "Результат", "Пользователь добавлен"))
        else:
            print(QtWidgets.QMessageBox.information(None, "Результат", "Заполните все поля"))
        name.clear()
        age.clear()

    def show_table(self):

        self.setGeometry(200, 200, 400, 400)
        users_table = QtWidgets.QTableWidget()

        cur.execute("SELECT * FROM users")
        table_data = cur.fetchall()

        users_table.setEditTriggers(QtWidgets.QTableWidget.NoEditTriggers)
        users_table.resizeColumnsToContents()
        users_table.setRowCount(len(table_data))
        users_table.setColumnCount(len(table_data[0]))
        users_table.setHorizontalHeaderLabels(["ID", "Name", "Age"])
        users_table.verticalHeader().setVisible(False)
        for x in range(0, len(table_data)):
            users_table.setItem(x, 0, QtWidgets.QTableWidgetItem(f"{table_data[x][0]}"))
            users_table.setItem(x, 1, QtWidgets.QTableWidgetItem(table_data[x][1]))
            users_table.setItem(x, 2, QtWidgets.QTableWidgetItem(f"{table_data[x][2]}"))

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(users_table)
        self.setLayout(layout)

    def delete_user(self):

        self.setGeometry(200, 200 , 400, 600)
        cur.execute("SELECT * FROM users")
        table_data = cur.fetchall()

        users_table = QtWidgets.QTableWidget(len(table_data), len(table_data[0]))
        users_table.setEditTriggers(QtWidgets.QTableWidget.NoEditTriggers)
        users_table.setHorizontalHeaderLabels(["ID", "Name", "Age"])
        users_table.verticalHeader().setVisible(False)
        for x in range(0, len(table_data)):
            users_table.setItem(x, 0, QtWidgets.QTableWidgetItem(f"{table_data[x][0]}"))
            users_table.setItem(x, 1, QtWidgets.QTableWidgetItem(table_data[x][1]))
            users_table.setItem(x, 2, QtWidgets.QTableWidgetItem(f"{table_data[x][2]}"))

        users_table.setSelectionBehavior(QtWidgets.QTableWidget.SelectRows)
        users_table.setSelectionMode(QtWidgets.QTableWidget.MultiSelection)

        button = QtWidgets.QPushButton("Select")
        button.clicked.connect(lambda: self.save_selected(users_table))

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(users_table)
        layout.addWidget(button)
        self.setLayout(layout)

    def save_selected(self, user_table):
        selected = [item.text() for item in user_table.selectedItems()]
        users = []
        for i in range(0, len(selected), 3):
            if i + 2 < len(selected):
                users.append((selected[i], selected[i + 1], selected[i + 2]))

        try:
            for item in users:
                cur.execute("""DELETE FROM users WHERE (id = %s and name = %s and age = %s)""", (int(item[0]), item[1], int(item[2])))
                conn.commit()
        except Exception as e:
            print(f"Error: {e}")

        print(QtWidgets.QMessageBox.information(None, "Результат", "Пользователь(и) удален(ы)"))



conn_params = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "password",
    "host": "localhost",
    "port": "5432"
}

with psycopg2.connect(**conn_params) as conn:
    with conn.cursor() as cur:

        app = QtWidgets.QApplication([])

        window = MainWindow()
        window.show()

        app.exec()







