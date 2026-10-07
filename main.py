import sys
from PyQt6.QtWidgets import QApplication

# 1. Importer klasserne fra mapperne (mappenavn.filnavn import klassenavn)
from model. import xxx
from view. import xxxx
from controller. import xxxxx


def main():
    # 2. Opret selve PyQt-applikationen (nødvendig for at håndtere UI-events og input)
    app = QApplication(sys.argv)

    # 3. Opret Modellen og send stien til CSV-filen med, så den kan indlæse dataene
    model = xxxxxxxxx("data/ST5_fiesta_radiomics.csv")

    # 4. Opret Viewet (brugerfladen med knapper, tabeller og grafer)
    view = xxxxxxx()

    # 5. Opret Controlleren og bind den sammen med både Model og View,
    # så den kan styre interaktion og dataflow mellem dem
    controller = xxxxxxxxxx(model=model, view=view)

    # 6. Gør applikationens vindue synligt på skærmen
    view.show()

    # 7. Start hændelsesløkken (event loop), så vinduet forbliver åbent og reagerer på klik,
    # og luk programmet ordentligt ned, når vinduet lukkes
    sys.exit(app.exec())

    print("Hello World!") #Test for at se om koden kører


# Sørger for, at koden kun eksekveres, hvis filen startes direkte (og ikke hvis den importeres)
if __name__ == "__main__":
    main()