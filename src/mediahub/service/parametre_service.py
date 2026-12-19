import json
from pathlib import Path
from dataclasses import replace, asdict
from mediahub.core.parametres import Parametres

class ParametreService:
    def __init__(self) -> None:
        self.fichier_configuration = (Path.home() / "mediahub" / "configuration.json")


    def enregistrer_dossier(self, chemin: Path) -> None:

        # Vérifier que le dossier existe
        if not chemin.is_dir():
            raise ValueError("Le dossier n'existe pas.")

        parametres = replace(self.charger(),
            dossier_telechargement=chemin
        )

        self.enregistrer(parametres)


    def obtenir_dossier(self) -> Path | None:


        dossier = self.charger().dossier_telechargement

        if dossier is not None and dossier.is_dir():
            return dossier

        return None

    def enregistrer(self, parametres: Parametres) -> None:

        donnees = asdict(parametres)

        dossier = parametres.dossier_telechargement

        donnees["dossier_telechargement"] = (
            str(dossier) if dossier is not None else None
        )

        self.fichier_configuration.parent.mkdir(
            parents=True, exist_ok=True
        )

        with self.fichier_configuration.open(
                "w", encoding="utf-8") as fichier:
            json.dump(donnees, fichier, indent=4)

    def charger(self) -> Parametres:

        if not self.fichier_configuration.is_file():
            return Parametres()

        with self.fichier_configuration.open(
                "r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)

        chemin = donnees.get("dossier_telechargement")

        donnees["dossier_telechargement"] = (
            Path(chemin) if chemin else None
        )

        return Parametres(**donnees)