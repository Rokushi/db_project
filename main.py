import psycopg2
from PySide6 import QtWidgets
from UsersTable import Ui_Form

class MainWindow(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.table = Ui_Form()
        self.table.setupUi(self)

        self.table.button_1.clicked.connect(self.user_insert)
        self.table.button_2.clicked.connect(self.save_selected)

        self.show_table()
        # self.setWindowTitle("Пример QWidget")
        # self.setGeometry(100, 100, 300, 200)

        # self.second_window = None

        # button_1 = QtWidgets.QPushButton("Добавить пользователя", self)
        # button_1.clicked.connect(lambda: self.open_second_window(1))
        #
        # button_2 = QtWidgets.QPushButton("Отобразить таблицу", self)
        # button_2.clicked.connect(lambda: self.open_second_window(2))
        #
        # button_3 = QtWidgets.QPushButton("Удалить пользователя", self)
        # button_3.clicked.connect(lambda: self.open_second_window(3))

        # layout = QtWidgets.QVBoxLayout()
        # layout.addWidget(button_1)
        # layout.addWidget(button_2)
        # layout.addWidget(button_3)
        # self.setLayout(layout)

    def update_table(self):
        self.table.table.clearContents()
        self.show_table()

    # def table_creation(self):
    #     cur.execute("""
    #                 CREATE TABLE IF NOT EXISTS users (
    #                     id SERIAL PRIMARY KEY,
    #                     name VARCHAR(100) NOT NULL,
    #                     age INTEGER
    #                     )
    #                 """)
    #     conn.commit()

    def user_insert(self):
        self.add_window = QtWidgets.QWidget()
        name = QtWidgets.QLineEdit(placeholderText = "Введите имя")
        age = QtWidgets.QLineEdit(placeholderText = "Введите возраст")
        layout = QtWidgets.QVBoxLayout()
        confirm_button = QtWidgets.QPushButton("Нажмите для подтверждения")
        confirm_button.clicked.connect(lambda: self.insert_confirm(name, age))

        layout.addWidget(name)
        layout.addWidget(age)
        layout.addWidget(confirm_button)
        self.add_window.setLayout(layout)
        self.add_window.show()

    def insert_confirm(self, name, age):
        if not (name.text() == "") and not (age.text() == ""):
            cur.execute("INSERT INTO users (name, age) VALUES (%s, %s)", (name.text(), int(age.text())))
            conn.commit()
            print(QtWidgets.QMessageBox.information(None, "Результат", "Пользователь добавлен"))
        else:
            print(QtWidgets.QMessageBox.information(None, "Результат", "Заполните все поля"))
        name.clear()
        age.clear()
        self.update_table()

    def show_table(self):

        cur.execute("SELECT * FROM users")
        table_data = cur.fetchall()

        self.table.table.setEditTriggers(QtWidgets.QTableWidget.NoEditTriggers)
        self.table.table.resizeColumnsToContents()
        self.table.table.setRowCount(len(table_data))
        self.table.table.setColumnCount(len(table_data[0]))
        self.table.table.setHorizontalHeaderLabels(["ID", "Name", "Age"])
        self.table.table.verticalHeader().setVisible(False)
        for x in range(0, 3):
            self.table.table.setColumnWidth(x, 100)
        for x in range(0, len(table_data)):
            self.table.table.setItem(x, 0, QtWidgets.QTableWidgetItem(f"{table_data[x][0]}"))
            self.table.table.setItem(x, 1, QtWidgets.QTableWidgetItem(table_data[x][1]))
            self.table.table.setItem(x, 2, QtWidgets.QTableWidgetItem(f"{table_data[x][2]}"))

    def save_selected(self):
        selected = [item.text() for item in self.table.table.selectedItems()]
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
        self.update_table()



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

        # trigger = """
        # CREATE OR REPLACE FUNCTION user_update()
        # RETURNS TRIGGER AS $$
        # BEGIN
        #     UPDATE users
        #     SET id = new_id
        #     FROM (
        #         SELECT id, ROW_NUMBER() OVER (ORDER BY id) AS new_id
        #         FROM users
        #     ) AS reindexed
        #     WHERE users.id = reindexed.id;
        #
        #     RETURN NULL;
        # END;
        # $$ LANGUAGE plpgsql;
        #
        # CREATE TRIGGER users_update_trigger
        # AFTER INSERT OR DELETE ON users
        # FOR EACH ROW
        # EXECUTE FUNCTION user_update();
        # """
        # cur.execute(trigger)
        # conn.commit()

        window = MainWindow()
        window.show()

        app.exec()







