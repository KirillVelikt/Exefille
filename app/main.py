import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from app.ui.main_window import MainWindow
from app.paths import resource_path

def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("TRAUMA PRO")
    app.setOrganizationName("KirillVelikt")
    app.setWindowIcon(QIcon(str(resource_path("assets/icon/trauma_pro.svg"))))
    window = MainWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
