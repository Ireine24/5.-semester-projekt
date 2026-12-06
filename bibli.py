# bibli.py

from PyQt6.QtWidgets import (
    QWidget, # this is the basic class/widget for all widgets in pyqt6
    QFrame, #QFrame is a container widget, that can contain several widgets and add borders, frames, and styled backgrounds.
    QLabel, #this diplayes text and images
    QPushButton, #QPushButton is a clickable button widget that emits a clicked signal when pressed, triggering any connected function.
    QTextEdit,
    QMessageBox,
    QDateEdit,
    QCheckBox,
    QDialog,
    QComboBox,
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QInputDialog,
    QTableWidgetItem,
    QLineEdit, # with this a single-line text editing box can be made
    QHBoxLayout, #arrange widgets one beside the other horisontally and linearly 
    QVBoxLayout, #arrange widgets one above the other vertically and linearly 
    QGridLayout, #Arranges widgets in a two-dimensional grid of rows and columns, so that they can be placed at specific coordinates in the grid.
    QMainWindow,
    QStackedWidget, #this can be used to put elements in fornt of one another (a box on another box on another box osv.)
    QButtonGroup,
    QScrollArea,
    QScrollBar,
    QListWidget, # with this a list of scrollable items can be made
    QListWidgetItem, # This is an object repræsenting af single element (row) in the QListWidget
    QSizePolicy,
    QStyle,
    QStyleOptionButton
)

from PyQt6.QtCore import Qt, QDate, pyqtSignal, QObject, QPoint, QTimer
from PyQt6.QtGui import QFont, QColor, QPainter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from datetime import date, datetime
from pathlib import Path
import sqlite3
import math
import random
import re
import textwrap
import pickle
import pandas as pd
import traceback
from statistics import mean
import colorsys