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
from PySide6.QtGui import QShortcut, QKeySequence


class LecteurPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.player = QMediaPlayer(self)
        self.audio_output = QAudioOutput(self)
        self.player.setAudioOutput(self.audio_output)
        self.temps_total = None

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
        self.zone_video.setAspectRatioMode(
            Qt.AspectRatioMode.KeepAspectRatioByExpanding
        )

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

        self.temps_actuel = QLabel("00:00")
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 0)
        self.slider.setEnabled(False)
        self.temps_total = QLabel("00:00")

        progression.addWidget(self.temps_actuel)
        progression.addWidget(self.slider)
        progression.addWidget(self.temps_total)

        disposition.addLayout(progression)

        # bouton de controle
        controles = QHBoxLayout()

        self.bouton_reculer = QPushButton("⏮")
        self.bouton_lecture = QPushButton("▶️")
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

        # connexion
        self.bouton_lecture.clicked.connect(self.lecture)
        self.bouton_arreter.clicked.connect(self.player.stop)
        self.player.hasVideoChanged.connect(self.actualiser_affichage)

        self.player.durationChanged.connect(self.actualiser_duree)
        self.player.positionChanged.connect(self.actualiser_position)
        self.slider.sliderMoved.connect(self.modifier_position)
        self.player.seekableChanged.connect(self.slider.setEnabled)

        self.bouton_avancer.clicked.connect(self.avancer)
        self.bouton_reculer.clicked.connect(self.reculer)
        self.barre_volume.valueChanged.connect(self.modifier_volume)
        self.bouton_volume.clicked.connect(self.basculer_son)

        self.bouton_plein_ecran.clicked.connect(self.basculer_plein_ecran)

        raccourci_echap = QShortcut(
            QKeySequence("Escape"),
            self.zone_video
        )

        raccourci_echap.activated.connect(
            self.quitter_plein_ecran
        )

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
            self.zone_affichage.setCurrentWidget(self.zone_video)

        else:
            self.section_affichage.setText("🎶 Média audio")

            self.zone_affichage.setCurrentWidget(self.section_affichage)

    def lecture(self) -> None:
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.bouton_lecture.setText("▶️")
        else:
            self.player.play()
            self.bouton_lecture.setText("⏸")

    @staticmethod
    def formater_temps(millisecondes: int) -> str:

        secondes = millisecondes // 1000
        minutes = secondes // 60
        heures = minutes // 60
        minutes_restant = (secondes % 3600) // 60
        secondes = secondes % 60

        if heures > 0:
            return f"{heures:02d}:{minutes_restant:02d}:{secondes:02d}"

        return f"{minutes_restant:02d}:{secondes:02d}"

    def actualiser_duree(self, duree: int) -> None:

        self.slider.setRange(0, duree)
        self.temps_total.setText(self.formater_temps(duree))

    def actualiser_position(self, position: int) -> None:

        if not self.slider.isSliderDown():
            self.slider.setValue(position)

            self.temps_actuel.setText(self.formater_temps(position))

    def modifier_position(self, position: int) -> None:

        if self.player.isSeekable():
            self.player.setPosition(position)

            self.temps_actuel.setText( self.formater_temps(position))

    def avancer(self) -> None :
        if self.player.isSeekable():
            position = self.player.position() + 10000

            self.player.setPosition(position)

    def reculer(self) -> None :
        if self.player.isSeekable():
            position = self.player.position() - 10000

            self.player.setPosition(position)

    def modifier_volume(self, volume: int) -> None:
        self.audio_output.setVolume(volume / 100)

    def basculer_son(self) -> None:
        if self.audio_output.isMuted():
            self.audio_output.setMuted(False)
            self.bouton_volume.setText("🔊")
        else:
            self.audio_output.setMuted(True)
            self.bouton_volume.setText("🔇")

    @Slot()
    def basculer_plein_ecran(self) -> None:

        if self.zone_video.isFullScreen():
            self.quitter_plein_ecran()

        elif self.player.hasVideo():
           self.zone_video.setFullScreen(True)

    @Slot()
    def quitter_plein_ecran(self) -> None:

        if not self.zone_video.isWindow():
            return

        self.zone_video.setFullScreen(False)

        # Restaurer le parent et le type de widget
        self.zone_video.setParent(
            self.zone_affichage,
            Qt.WindowType.Widget
        )

        # Réintégrer le widget
        if self.zone_affichage.indexOf(self.zone_video) == -1:
            self.zone_affichage.addWidget(self.zone_video)

        # Restaurer l'affichage
        self.zone_affichage.setCurrentWidget(self.zone_video)
        self.zone_video.show()