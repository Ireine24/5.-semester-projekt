import sys
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PySide6 Eksempel")
        self.resize(300, 200)

        self.label_prompt = QLabel("Skriv dit navn:")
        self.input_field = QLineEdit()
        self.button = QPushButton("Hils")
        self.label_result = QLabel("")

        self.button.clicked.connect(self.say_hello)

        layout = QVBoxLayout()
        layout.addWidget(self.label_prompt)
        layout.addWidget(self.input_field)
        layout.addWidget(self.button)
        layout.addWidget(self.label_result)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def say_hello(self):
        name = self.input_field.text()
        if name.strip():
            self.label_result.setText(f"Hej, {name}!")
        else:
            self.label_result.setText("Du glemte at skrive et navn!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())