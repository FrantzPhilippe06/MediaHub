from PySide6.QtCore import Qt, QUrl, Slot
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QSizePolicy,
    QHBoxLayout,
    QSlider, QPushButton, QStackedWidget
)
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from pathlib import Path
from PySide6.QtMultimediaWidgets import QVideoWidget

class LecteurPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.player.setAudioOutput(self.audio_output)

        self.creer_interface()
        self.player.setVideoOutput(self.zone_video)

    def creer_interface(self) -> None:
        # disposition de la page
        disposition = QVBoxLayout(self)

        # titre
        titre = QLabel("Lecteur Multimedia")
        disposition.addWidget(titre)

        # Conteneur d'affichage
        self.zone_affichage = QStackedWidget()

        self.zone_affichage.setMinimumHeight(250)

        self.zone_affichage.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        # Affichage par défaut
        self.section_affichage = QLabel("Aucun média sélectionné")

        self.section_affichage.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.section_affichage.setStyleSheet(
            "background-color: #181818;"
            "color: white;"
            "font-size: 22px;"
        )

        # Affichage vidéo
        self.zone_video = QVideoWidget()

        self.zone_video.setStyleSheet(
            "background-color: black;"
        )

        # Ajouter les deux widgets
        self.zone_affichage.addWidget(self.section_affichage)
        self.zone_affichage.addWidget(self.zone_video)

        self.zone_affichage.setCurrentWidget(
            self.section_affichage
        )

        disposition.addWidget(self.zone_affichage, 1)

        self.tire_media = QLabel("---------")
        disposition.addWidget(self.tire_media)

        # zone de progression

        progression = QHBoxLayout()

        temps_actuel = QLabel("00:00")
        slider = QSlider(Qt.Orientation.Horizontal)
        temps_Total = QLabel("00:00")

        progression.addWidget(temps_actuel)
        progression.addWidget(slider)
        progression.addWidget(temps_Total)

        disposition.addLayout(progression)

        # bouton de controle
        controles = QHBoxLayout()

        self.bouton_reculer = QPushButton("⏮")
        self.bouton_lecture = QPushButton("⏯")
        self.bouton_arreter = QPushButton("⏹")
        self.bouton_avancer = QPushButton("⏭")

        controles.addWidget(self.bouton_reculer)
        controles.addWidget(self.bouton_lecture)
        controles.addWidget(self.bouton_arreter)
        controles.addWidget(self.bouton_avancer)

        controles.addStretch()

        # Volume
        self.bouton_volume = QPushButton("🔊")

        self.barre_volume = QSlider(
            Qt.Orientation.Horizontal
        )
        self.barre_volume.setRange(0, 100)
        self.barre_volume.setValue(50)
        self.barre_volume.setFixedWidth(120)

        controles.addWidget(self.bouton_volume)
        controles.addWidget(self.barre_volume)

        # Plein écran
        self.bouton_plein_ecran = QPushButton("⛶")
        controles.addWidget(self.bouton_plein_ecran)

        disposition.addLayout(controles)

     #connexion
        self.bouton_lecture.clicked.connect(self.lecture)
        self.bouton_arreter.clicked.connect(self.player.stop)
        self.player.hasVideoChanged.connect(self.actualiser_affichage)

    def selectionner_media(self, chemin: Path) -> None:

        self.player.stop()
        self.tire_media.setText(chemin.name)
        self.section_affichage.setText("")

        self.zone_affichage.setCurrentWidget(self.section_affichage)
        self.player.setSource(QUrl.fromLocalFile(str(chemin.resolve())))

        self.actualiser_affichage(self.player.hasVideo())

    @Slot(bool)
    def actualiser_affichage(self, contient_video: bool) -> None:

        if contient_video:
             self.zone_affichage.setCurrentWidget( self.zone_video )

        else:
            self.section_affichage.setText("🎶 Média audio")

            self.zone_affichage.setCurrentWidget(self.section_affichage )

    def lecture(self) -> None :
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()