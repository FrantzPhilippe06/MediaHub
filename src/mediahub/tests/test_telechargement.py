from mediahub.core.telechargements import Telechargement
from mediahub.core.statut_telechargement import StatutTelechargement


def test_creation_telechargement():
    url = "https://www.youtube.com/watxch"

    telechargement = Telechargement(url, "Musique", "Audio")

    assert telechargement.url == url
    assert telechargement.nom == "Musique"
    assert telechargement.type_media == "Audio"
    assert telechargement.taille == 0


def test_extension_audio():
    telechargement = Telechargement(
        "https://www.youtube.com/watch?v=123", "Musique", "Audio"
    )

    assert telechargement.nom_fichier == "Musique.mp3"


def test_extension_video():
    telechargement = Telechargement(
        "https://www.youtube.com/watch?v=123", "Film", "Video"
    )

    assert telechargement.nom_fichier == "Film.mp4"


def test_statut_initial():
    telechargement = Telechargement(
        "https://www.youtube.com/watch?v=123", "Film", "Video"
    )

    assert telechargement.statut == StatutTelechargement.EN_ATTENTE


def test_changement_statut():
    telechargement = Telechargement(
        "https://www.youtube.com/watch?v=123", "Film", "Video"
    )

    telechargement.changer_statut(StatutTelechargement.EN_COURS)

    assert telechargement.statut == StatutTelechargement.EN_COURS