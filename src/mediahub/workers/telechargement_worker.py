from PySide6.QtCore import QObject, Signal, QThread
from pathlib import Path

from mediahub.core.telechargements import Telechargement
from mediahub.core.statut_telechargement import StatutTelechargement
from mediahub.service.telechargement_service import TelechargementService


class TelechargementThread(QThread):

    demare = Signal()
    succes = Signal(object)
    erreur = Signal(str)
    termine = Signal()

    def __init__( self, service: TelechargementService, telechargement: Telechargement) -> None:
        super().__init__()

        self.service: TelechargementService = service
        self.telechargement: Telechargement = telechargement

    def run(self) -> None:

        self.demare.emit()

        try:
            chemin: Path = self.service.telecharger( self.telechargement )
            self.succes.emit(chemin)

        except Exception as e:
            self.telechargement.changer_statut( StatutTelechargement.ECHEC)
            self.erreur.emit(str(e))

        finally:
            self.termine.emit()
