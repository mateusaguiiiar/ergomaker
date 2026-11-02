
import sys

from PySide6.QtWidgets import QApplication

from ergomaker.interface.main_window import MainWindow
from ergomaker.interface.styles import APP_STYLE


def main():

    app = QApplication(sys.argv)

    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
