import sys
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QSplashScreen

from bcd.ui.chat_window import ChatWindow


def _show_splash(app: QApplication) -> None:
    splash = QSplashScreen()
    splash.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)

    font = QFont("Segoe UI", 12)
    splash.setFont(font)

    splash.showMessage(
        "Byo Chat Dev (BCD)\n\n"
        "AI Developer Assistant\n\n"
        "Developed by Tonde\n"
        "https://tonde-portfolio.vercel.app\n\n"
        "Copyright © Tonderai Kawere\n"
        "All rights reserved.",
        Qt.AlignmentFlag.AlignCenter,
        Qt.GlobalColor.white,
    )
    splash.show()
    app.processEvents()

    QTimer.singleShot(1600, splash.close)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Byo Chat Dev (BCD)")

    _show_splash(app)

    win = ChatWindow()
    win.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
