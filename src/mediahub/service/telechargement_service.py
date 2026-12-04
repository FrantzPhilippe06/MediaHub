from yt_dlp import YoutubeDL
from pathlib import Path
from urllib.parse import urlparse

from mediahub.core.telechargements import Telechargement


class ErreurTelechargement(Exception):
    """Exception levée lorsque l'url est invalide."""

    pass


class TelecharhementService:
    def __init__(self, dossier: Path):
        self.dossier = dossier


    @staticmethod
    def valider_url(url: str) -> None:
        try:
            protocole_autorises = ["https://", "http://"]

            domaine_autorises = ["youtube.com",
                                 "www.youtube.com",]

            adresse = urlparse(url.strip())

            if ((adresse.scheme not in protocole_autorises)
                    or (adresse.hostname not in domaine_autorises)
            ):
                raise ErreurTelechargement(
                    "L'URL YouTube est invalide."
                )
        except ValueError as e:
            raise ErreurTelechargement(
                "L'URL YouTube mal formé."
            )
