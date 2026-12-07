import sys
from PyQt6.QtWidgets import QApplication


# imports classes from the folders
from modules.utility.db_handler import DBHandler
from modules.utility.main_view import MainView
from modules.utility.main_controller import MainController



def main():
    # creates PyQt-applikationen 
    
    app = QApplication(sys.argv)

    db_handler = DBHandler()
    view = MainView()
    controller = MainController(view, db_handler)

    view.show()
    view.showMaximized()
    sys.exit(app.exec())


# all code will only be executeted and app startet if startet from main
if __name__ == "__main__":
    main()