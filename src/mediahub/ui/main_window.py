from PySide6.QtWidgets import (
    QMainWindow,
    QPushButton,
    QLabel,
    QVBoxLayout,
    QWidget,
    QHBoxLayout,
    QMessageBox, QStackedWidget
)

from mediahub.ui.accueil import AccueilPage
from mediahub.ui.lecteur import LecteurPage
from mediahub.ui.parametres import ParametresPage
from mediahub.ui.telechargements import TelechargementsPage
from pathlib import Path

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("MediaHub")
       # self.resize(1100, 700)
        self.setMinimumSize(800,500)


        # conteneur principale
        conteneur = QWidget()
        self.setCentralWidget(conteneur)

        # disposition principale
        disposition = QHBoxLayout(conteneur)

        # disposition laterale section du menu
        menu = QVBoxLayout()

        # bouton de navigation du menu
        bouton_accueil = QPushButton("Accueil")
        bouton_lecteur = QPushButton("Lecteur")
        bouton_telechargements = QPushButton("Téléchargements")
        bouton_params = QPushButton("Parametre")

        menu.addWidget(bouton_accueil)
        menu.addWidget(bouton_lecteur)
        menu.addWidget(bouton_telechargements)
        menu.addWidget(bouton_params)

        # disposition pour les pages
        self.pages =QStackedWidget()
        # Création des objets
        self.accueil = AccueilPage()
        self.lecteur = LecteurPage()
        self.telechargements = TelechargementsPage()
        self.parametres = ParametresPage()

        self.pages.addWidget(self.accueil)
        self.pages.addWidget(self.lecteur)
        self.pages.addWidget(self.telechargements)
        self.pages.addWidget(self.parametres)

        # connexion
        bouton_accueil.clicked.connect(lambda: self.pages.setCurrentIndex(0))
        bouton_lecteur.clicked.connect(lambda: self.pages.setCurrentIndex(1))
        bouton_telechargements.clicked.connect(lambda: self.pages.setCurrentIndex(2))
        bouton_params.clicked.connect(lambda: self.pages.setCurrentIndex(3))
        self.accueil.media_selectionne.connect(
            self.ouvrir_dans_lecteur
        )
        self.telechargements.media_telecharge.connect(
            self.accueil.charger_medias
        )
        self.parametres.parametres_modifies.connect(
            self.accueil.charger_medias
        )

        self.parametres.parametres_modifies.connect(
            self.telechargements.appliquer_format_defaut
        )

        # assemblage
        disposition.addLayout(menu,1)
        disposition.addWidget(self.pages, 4)

    def ouvrir_dans_lecteur(self, chemin: Path) -> None:

        self.lecteur.selectionner_media(chemin)
        self.pages.setCurrentWidget(self.lecteur)