from pathlib import Path
from unittest.mock import patch

import pytest

from mediahub.core.telechargements import Telechargement
from mediahub.core.statut_telechargement import StatutTelechargement
from mediahub.service.telechargement_service import (
    TelechargementService,
    ErreurTelechargement
)


URL = "https://www.youtube.com/watch?v=123"


def test_url_valide() -> None:
    assert TelechargementService.valider_url(URL) is None


def test_url_invalide() -> None:
    with pytest.raises(ErreurTelechargement):
        TelechargementService.valider_url("https://google.com")


def test_options_audio(tmp_path: Path) -> None:
    service = TelechargementService(tmp_path)
    telechargement = Telechargement(URL, "Musique", "Audio")

    options = service._preparer_options(telechargement)

    assert options["format"] == "bestaudio/best"
    assert options["postprocessors"][0]["preferredcodec"] == "mp3"


def test_options_video(tmp_path: Path) -> None:
    service = TelechargementService(tmp_path)
    telechargement = Telechargement(URL, "Film", "Video")

    options = service._preparer_options(telechargement)

    assert options["merge_output_format"] == "mp4"
    assert options["noplaylist"] is True


def test_echec_telechargement(tmp_path: Path) -> None:
    service = TelechargementService(tmp_path)
    telechargement = Telechargement(URL, "Film", "Video")

    with patch(
        "mediahub.service.telechargement_service.YoutubeDL"
    ) as simulation:

        ydl = simulation.return_value.__enter__.return_value
        ydl.extract_info.return_value = {"title": "Film"}
        ydl.download.return_value = 1

        with pytest.raises(ErreurTelechargement):
            service.telecharger(telechargement)

    assert telechargement.statut == StatutTelechargement.ECHEC