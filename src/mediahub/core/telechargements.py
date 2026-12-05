from pathlib import Path

from mediahub.core.statut_telechargement import StatutTelechargement

class Telechargement:
    def __init__(self, url:str, nom:str, type_media:str):
        self.url = url.strip()
        self.nom = nom.strip()
        self.type_media = type_media
        self.auteur = "Inconnu"
        self.extenssion = "mp4" if type_media == "Video" else "mp3"
        self.taille: int = 0
        self.statut = StatutTelechargement.EN_ATTENTE
        self.chemin: Path|None = None

    @property
    def nom_fichier(self) -> str :
        return f"{self.nom}.{self.extenssion}"

    def changer_statut(self, statut: StatutTelechargement):
        self.statut = statut