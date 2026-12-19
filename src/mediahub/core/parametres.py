from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Parametres:
    """Représente les préférences de MediaHub."""

    dossier_telechargement: Path | None = None
    qualite_video: str = "Meilleure disponible"
    format_media: str = "MP4"
    lecture_automatique: bool = False
    notifications: bool = False