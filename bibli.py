# bibli.py

from PyQt6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QTextEdit,
    QDialog,
    QMessageBox,
    QCheckBox,
    QLineEdit,
    QDateEdit,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QMainWindow,
    QStackedWidget,
    QListWidget,
    QButtonGroup,
    QCheckBox,
    QDialog,
    QComboBox,
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QScrollArea,

)

from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from PyQt6.QtGui import QColor
from PyQt6.QtCore import pyqtSignal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from datetime import datetime
import sqlite3
import math
import random
import re
