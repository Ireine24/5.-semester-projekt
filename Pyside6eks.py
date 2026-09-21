import sys
from PySide6.QtCore import QObject, Signal, Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QListWidget,
    QMessageBox
)


# ==========================================
# 1. MODEL (Data & Forretningslogik)
# ==========================================
class TodoModel(QObject):
    # Signal der udsendes, når opgavelisten ændrer sig
    tasks_changed = Signal(list)

    def __init__(self):
        super().__init__()
        self._tasks = []

    def get_tasks(self):
        return list(self._tasks)

    def add_task(self, task: str):
        task = task.strip()
        if not task:
            raise ValueError("Opgaven må ikke være tom.")
        if task in self._tasks:
            raise ValueError("Opgaven findes allerede på listen.")

        self._tasks.append(task)
        self.tasks_changed.emit(self._tasks)

    def remove_task(self, index: int):
        if 0 <= index < len(self._tasks):
            self._tasks.pop(index)
            self.tasks_changed.emit(self._tasks)


# ==========================================
# 2. VIEW (Brugergrænseflade)
# ==========================================
class TodoView(QMainWindow):
    # Signaler der udsendes, når brugeren interagerer med UI'en
    add_requested = Signal(str)
    delete_requested = Signal(int)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MVC To-Do App (PySide6)")
        self.resize(360, 420)

        # UI Elementer
        self.task_list = QListWidget()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Skriv ny opgave her...")
        
        self.add_btn = QPushButton("Tilføj")
        self.delete_btn = QPushButton("Slet valgte")

        # Layouts
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.task_input)
        input_layout.addWidget(self.add_btn)

        main_layout = QVBoxLayout()
        main_layout.addLayout(input_layout)
        main_layout.addWidget(self.task_list)
        main_layout.addWidget(self.delete_btn)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Forbind interne UI-hændelser til Viewets egne signaler
        self.add_btn.clicked.connect(self._on_add_clicked)
        self.task_input.returnPressed.connect(self._on_add_clicked)  # Tryk Enter
        self.delete_btn.clicked.connect(self._on_delete_clicked)

    def _on_add_clicked(self):
        text = self.task_input.text()
        self.add_requested.emit(text)

    def _on_delete_clicked(self):
        current_row = self.task_list.currentRow()
        if current_row >= 0:
            self.delete_requested.emit(current_row)
        else:
            self.show_error("Vælg en opgave i listen for at slette den.")

    # Opdaterings- og hjælpefunktioner som Controlleren kan kalde
    def update_task_list(self, tasks: list):
        self.task_list.clear()
        self.task_list.addItems(tasks)
        self.task_input.clear()
        self.task_input.setFocus()

    def show_error(self, message: str):
        QMessageBox.warning(self, "Fejl", message)


# ==========================================
# 3. CONTROLLER (Bindeled & Logikstyring)
# ==========================================
class TodoController:
    def __init__(self, model: TodoModel, view: TodoView):
        self.model = model
        self.view = view

        # Forbind View -> Controller handlinger
        self.view.add_requested.connect(self.handle_add_task)
        self.view.delete_requested.connect(self.handle_delete_task)

        # Forbind Model ændringer -> View opdateringer
        self.model.tasks_changed.connect(self.view.update_task_list)

        # Initialiser View med startdata fra Modellen
        self.view.update_task_list(self.model.get_tasks())

    def handle_add_task(self, task_text: str):
        try:
            self.model.add_task(task_text)
        except ValueError as err:
            self.view.show_error(str(err))

    def handle_delete_task(self, row_index: int):
        self.model.remove_task(row_index)


# ==========================================
# Hovedprogram
# ==========================================
def main():
    app = QApplication(sys.argv)

    # Opret komponenterne og forbind dem
    model = TodoModel()
    view = TodoView()
    controller = TodoController(model, view)

    view.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()