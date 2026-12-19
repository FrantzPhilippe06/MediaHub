import sys

from PySide6.QtWidgets import QApplication
from mediahub.ui.main_window import MainWindow
from pathlib import Path

def main() -> None:
    app = QApplication(sys.argv)

    chemin_style = (
            Path(__file__).resolve().parent
            / "src/mediahub/ui/style.qss"
    )
    app.setStyleSheet(
        chemin_style.read_text(encoding="utf-8")
    )
    fenetre = MainWindow()
    fenetre.showMaximized()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
