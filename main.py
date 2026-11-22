import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWidgets import QApplication, QPushButton

# imports classes from the folders
from model.db_handler import DBHandler
from view.MainView import MainView
from controller.MainController import MainController



def main():
    # creates PyQt-applikationen 
    
    app = QApplication(sys.argv)

    db_handler = DBHandler()
    view = MainView()
    controller = MainController(view, db_handler)

    view.show()
    view.showMaximized()
    sys.exit(app.exec())

    window = QPushButton("Push Me")
    window.show()

# all code will only be executeted and app startet if startet from main
if __name__ == "__main__":
    main()