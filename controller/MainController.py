from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QScrollArea
)


class MainController(QWidget):

     def __init__(self, view, model):
        self.view = view
        self.model = model
