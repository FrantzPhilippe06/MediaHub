from yt_dlp import YoutubeDL
from pathlib import Path
from urllib.parse import urlparse
from typing import Any, cast
from yt_dlp.utils import DownloadError
import os

from mediahub.core.telechargements import Telechargement
from mediahub.core.statut_telechargement import StatutTelechargement


class ErreurTelechargement(Exception):
    """Exception levée lorsque l'url est invalide."""

    pass


class TelechargementService:
    def __init__(self, dossier: Path, qualite_video: str = "Meillieure disponible"):
        self.dossier = dossier
        self.qualite_video = qualite_video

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
            with YoutubeDL(cast(Any, options)) as ydl:

                informations = ydl.extract_info(
                    url.strip(),
                    download=False
                )

                if not informations or "entries" in informations:
                    raise ErreurTelechargement(
                        "L'URL YouTube est invalide ou le lien est une playlists."
                    )

                type = "Audio" if informations.get("vcodec") == "none" else "Video"

                print(f""" ===================================================
                    "Titre" : {informations.get("title")},
                    "Auteur" : {informations.get("uploader")},
                    "Type" : {type},
                    "Extension" : {informations.get("ext")},
                    =========================================================
                """)

                return {
                    "Titre": informations.get("title"),
                    "Auteur": informations.get("uploader"),
                    "Type": type,
                    "Extension": informations.get("ext"),
                }

        except(DownloadError, ValueError) as e:
            raise ErreurTelechargement(
                str(e)
            ) from e

    def _preparer_options(self, telechargement: Telechargement) -> dict[str, Any]:
        nom: str = telechargement.nom

        if not nom.strip() or os.path.isreserved(nom):
            raise ErreurTelechargement(
                "Nom de fichier invalid."
            )

        chemin: str = str(self.dossier / nom).replace("%", "%%")

        options: dict[str, Any] = {
            "outtmpl": f"{chemin}.%(ext)s",
            "noplaylist": True,
            "overwrites": False,
        }

        if telechargement.type_media == "Audio":
            options = self._option_audio(options)

        elif telechargement.type_media == "Video":
            options = self._option_video(options)

        else:
            raise ErreurTelechargement(
                "Type de média invalide."
            )

        return options

    def _option_audio(self, options: dict[str, Any]) -> dict[str, Any]:

        options["format"] = "bestaudio/best"

        options["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
        return options

    def _option_video(self, options: dict[str, Any]) -> dict[str, Any]:

        if self.qualite_video == "720p":
            filtre = "[height<=720]"

        elif self.qualite_video == "360p":
            filtre = "[height<=360]"

        else:
            filtre = ""

        options["format"] = (
            f"bv[ext=mp4]{filtre}+ba[ext=m4a]"
            f"/b[ext=mp4]{filtre}"
        )

        options["merge_output_format"] = "mp4"

        return options

    def telecharger(self, telechargement: Telechargement) -> Path:

        telechargement.changer_statut(
            StatutTelechargement.EN_COURS
        )

        print(f"======================statut du telechargement {telechargement.statut}")

        try:
            self.valider_url(telechargement.url)

            options: dict[str, Any] = self._preparer_options(telechargement)
            print(f"===========================le options de telechargements : {options}")

            self.dossier.mkdir(parents=True, exist_ok=True)

            chemin: Path = self.dossier / telechargement.nom_fichier
            print(f"===========================chemein de stockage : {chemin}")

            if chemin.exists():
                raise ErreurTelechargement(
                    "Un fichier porte déjà ce nom."
                )

            with YoutubeDL(cast(Any, options)) as ydl:

                informations = ydl.extract_info(
                    telechargement.url,
                    download=False
                )

                if not informations or "entries" in informations:
                    raise ErreurTelechargement(
                        "Les playlists ne sont pas acceptées."
                    )

                resultat = ydl.download([telechargement.url])
                print(f"========================resultat du telechargement: {resultat}")

            if resultat != 0 or not chemin.is_file():
                raise ErreurTelechargement(
                    "Le téléchargement a échoué."
                )

            telechargement.chemin = chemin
            telechargement.taille = chemin.stat().st_size

            telechargement.changer_statut(
                StatutTelechargement.TERMINE
            )

            return chemin

        except (DownloadError, OSError, ValueError,
                ErreurTelechargement) as erreur:

            telechargement.changer_statut(
                StatutTelechargement.ECHEC
            )

            raise ErreurTelechargement(str(erreur)) from erreur
