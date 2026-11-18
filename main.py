import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWidgets import QApplication, QPushButton

# 1. Importer klasserne fra mapperne (mappenavn.filnavn import klassenavn)
from model.db_handler import DBHandler
from view.MainView import MainView
from controller.maincontroller import MainController



def main():
    # 2. Opret selve PyQt-applikationen (nødvendig for at håndtere UI-events og input)
    
    app = QApplication(sys.argv)

    db_handler = DBHandler()
    view = MainView()
    controller = MainController(view, db_handler)

    view.show()
    view.showMaximized()
    sys.exit(app.exec())

    window = QPushButton("Push Me")
    window.show()

# Sørger for, at koden kun eksekveres, hvis filen startes direkte (og ikke hvis den importeres)
if __name__ == "__main__":
    main()