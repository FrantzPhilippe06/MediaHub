from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel, QLineEdit,
    QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QRadioButton,
    QMessageBox
)
from mediahub.service.telechargement_service import (
    ErreurTelechargement,
    TelechargementService,
)
from mediahub.service.parametre_service import ParametreService
from mediahub.core.telechargements import Telechargement


class TelechargementsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()

        self.parametre_service: ParametreService = ParametreService()
        self.telechargements: list[Telechargement] = []
        self.auteur = "Inconnu"
        self.creer_interface()

    def creer_interface(self) -> None:

        # Disposition principale
        disposition = QVBoxLayout(self)

        # Titre de la page
        titre = QLabel("Téléchargements")
        disposition.addWidget(titre)

        # Champ URL YouTube
        section_url = QHBoxLayout()

        section_url.addWidget(QLabel("URL YouTube : "))

        self.champ_url_yt = QLineEdit()
        self.champ_url_yt.setPlaceholderText("Coller une URL YouTube")
        self.bouton_rechercher_url = QPushButton("Rechercher")

        section_url.addWidget(self.champ_url_yt)
        section_url.addWidget(self.bouton_rechercher_url)
        disposition.addLayout(section_url)

        # Choix du type
        zone_type = QHBoxLayout()
        zone_type.addWidget(QLabel("Type de média : "), 2)

        self.t_video = QRadioButton("Vidéo")
        self.t_audio = QRadioButton("Audio")

        self.t_video.setChecked(True)

        zone_type.addWidget(self.t_video, 1)
        zone_type.addWidget(self.t_audio, 1)

        disposition.addLayout(zone_type)

        # Nom du fichier
        zone_nom = QHBoxLayout()
        zone_nom.addWidget(QLabel("Nom du fichier : "), 2)

        self.champ_nom = QLineEdit()
        self.champ_nom.setPlaceholderText("Nom du fichier")

        zone_nom.addWidget(self.champ_nom, 7)

        # Bouton Ajouter
        self.bouton_ajouter = QPushButton("Ajouter")

        zone_nom.addWidget(self.bouton_ajouter, 2)

        disposition.addLayout(zone_nom)

        # Titre de la liste
        disposition.addWidget(
            QLabel("Liste des téléchargements")
        )

        # Tableau
        self.tableau = QTableWidget(0, 5)

        self.tableau.setHorizontalHeaderLabels(
            ["Nom", "Type", "Auteur", "Taille", "Statut"]
        )

        self.tableau.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.tableau.verticalHeader().setVisible(False)

        disposition.addWidget(self.tableau)

        # Connexion
        self.bouton_ajouter.clicked.connect(self.ajouter_telechargement)
        self.bouton_rechercher_url.clicked.connect(self.remplir_champs)

    def ajouter_telechargement(self) -> None:

        # Ajoute une entrée fictive à la liste.
        url = self.champ_url_yt.text().strip()
        nom = self.champ_nom.text().strip()
        type_media = "Video" if self.t_video.isChecked() else "Audio"

        if not url or not nom:
            return

        try:

            dossier = self.parametre_service.obtenir_dossier()

            if dossier is None:
                QMessageBox.warning(
                    self,
                    "Erreure de configuration",
                    "Veuillez configurer les parametres"
                )
                return

            # creer l'objet
            telechargement = Telechargement(url, nom, type_media)
            telechargement.auteur = self.auteur
            # consever le telechargement
            self.telechargements.append(telechargement)

            # Ajouter une ligne
            ligne = self.tableau.rowCount()
            self.tableau.insertRow(ligne)

            self.actualiser_ligne(ligne, telechargement)

            print(f"=============={telechargement}=================")
            print(f"=============={dossier}=============")

            # Vider les champs après l'ajout
            self.champ_url_yt.clear()
            self.champ_nom.clear()

            service = TelechargementService(dossier)

            try:
                service.telecharger(telechargement)
            finally:
                self.actualiser_ligne(ligne, telechargement)

        except ValueError as e:
            QMessageBox.warning(
                self,
                "Erreur",
                str(e)
            )

    def remplir_champs(self) -> None:
        url: str = self.champ_url_yt.text().strip()

        if not url:
            QMessageBox.warning(
                self,
                "Erreur",
                "Veuillez saisir une URL Youtube."
            )
        try:
            dossier = self.parametre_service.obtenir_dossier()

            if dossier is None:
                QMessageBox.warning(
                    self,
                    "Erreure de configuration",
                    "Veuillez configurer les parametres"
                )
                return

            service = TelechargementService(dossier)
            informations = service.obtenir_information(url)

            titre: str = informations.get("Titre") or "Media"
            self.auteur = informations.get("Auteur") or "Inconnu"
            self.champ_nom.setText(titre)

        except (ErreurTelechargement, ValueError) as e:
            QMessageBox.warning(
                self,
                "Erreur",
                str(e)
            )

    def actualiser_ligne( self, ligne: int, telechargement: Telechargement) -> None:

        taille_mo: float = telechargement.taille / 1000000

        valeurs = [
            telechargement.nom_fichier,
            telechargement.type_media,
            telechargement.auteur,
            f"{taille_mo:.2f} Mo",
            telechargement.statut.value
        ]

        for colonne, valeur in enumerate(valeurs):
            self.tableau.setItem(
                ligne,
                colonne,
                QTableWidgetItem(valeur)
            )
