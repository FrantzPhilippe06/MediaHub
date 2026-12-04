from yt_dlp import YoutubeDL
from pathlib import Path
from urllib.parse import urlparse
from typing import Any
from yt_dlp.utils import DownloadError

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
            protocole_autorises = ("https",
                                   "http")

            domaine_autorises = ("youtube.com",
                                 "www.youtube.com",
                                 "youtu.be")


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

    def obtenir_information(self, url: str) -> dict[str, Any]:

        self.valider_url(url)

        options: dict = {
            "quiet": True,
            "noplaylist": True,
            "extract_flat": "in_playlist",
        }

        try:
            with YoutubeDL(options) as ydl:

                informations = ydl.extract_info(
                    url.strip(),
                    download=False
                )

                if not informations:
                    raise ErreurTelechargement(
                        "L'URL YouTube est invalide."
                    )

                type = "Audio" if informations.get("vcodec") == "none" else "Video"

                return {
                    "Titre" : informations.get("title"),
                    "Auteur" : informations.get("uploader"),
                    "Type" : type,
                    "Extension" : informations.get("ext"),
                }

        except ValueError as e:
            raise ErreurTelechargement(
                str(e)
            ) from e
