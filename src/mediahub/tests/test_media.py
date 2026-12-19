from pathlib import Path
import pytest

from mediahub.core.media import Media


def test_creation_media(tmp_path: Path) -> None:
    chemin = tmp_path / "musique.mp3"

    media = Media("musique.mp3", chemin, "Audio", "0")

    assert media.nom == "musique.mp3"
    assert media.url == chemin
    assert media.type_media == "Audio"


def test_media_audio(tmp_path: Path) -> None:
    chemin = tmp_path / "musique.mp3"
    chemin.touch()

    media = Media.depuis_fichier(chemin)

    assert media.type_media.lower() == "audio"


def test_media_video(tmp_path: Path) -> None:
    chemin = tmp_path / "film.mp4"
    chemin.touch()

    media = Media.depuis_fichier(chemin)

    assert media.type_media.lower() in ("video", "vidéo")


def test_extension_invalide(tmp_path: Path) -> None:
    chemin = tmp_path / "document.txt"
    chemin.touch()

    with pytest.raises(ValueError):
        Media.depuis_fichier(chemin)


def test_fichier_inexistant(tmp_path: Path) -> None:
    chemin = tmp_path / "inexistant.mp4"

    with pytest.raises((ValueError, FileNotFoundError)):
        Media.depuis_fichier(chemin)