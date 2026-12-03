from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QProcess
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QProgressBar, QPushButton,
    QVBoxLayout, QWidget,
)

APP_NAME = "FRONTLINE"
APP_VERSION = "0.1.0"
ACCESS_CODE = "BF-320"
GAME_EXE = "FRONTLINE.exe"
LAUNCHER_EXE = "FRONTLINE_Launcher.exe"


def bundle_root() -> Path:
    """Return PyInstaller's extraction directory or the source directory."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def bundle_path(*parts: str) -> Path:
    return bundle_root().joinpath(*parts)


def find_bundled_file(filename: str, preferred_parts: tuple[str, ...] = ()) -> Path:
    """Find a bundled file even if PyInstaller nests its data directory differently."""
    root = bundle_root()
    preferred = root.joinpath(*preferred_parts, filename)
    if preferred.is_file():
        return preferred

    matches = sorted(
        (path for path in root.rglob("*")
         if path.is_file() and path.name.casefold() == filename.casefold()),
        key=lambda path: (len(path.relative_to(root).parts), str(path).casefold()),
    )
    if matches:
        return matches[0]

    try:
        contents = ", ".join(sorted(path.name for path in root.iterdir())[:30])
    except OSError:
        contents = "<не удалось прочитать каталог>"
    raise FileNotFoundError(
        f"В установочном пакете не найден {filename}. "
        f"Каталог распаковки: {root}. Содержимое верхнего уровня: {contents}"
    )


def default_install_dir() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    base = Path(local) if local else Path.home() / "AppData" / "Local"
    return base / "Programs" / APP_NAME


def is_installed_launcher() -> bool:
    exe = Path(sys.executable).resolve()
    return exe.name.lower() == LAUNCHER_EXE.lower() and (exe.parent / GAME_EXE).is_file()


def create_shortcut(shortcut_path: Path, target: Path, working_dir: Path) -> bool:
    if os.name != "nt":
        return False
    shortcut_path.parent.mkdir(parents=True, exist_ok=True)
    esc = lambda p: str(p).replace("'", "''")
    command = (
        "$w = New-Object -ComObject WScript.Shell; "
        f"$s = $w.CreateShortcut('{esc(shortcut_path)}'); "
        f"$s.TargetPath = '{esc(target)}'; "
        f"$s.WorkingDirectory = '{esc(working_dir)}'; "
        "$s.Description = 'FRONTLINE — BF-320'; $s.Save()"
    )
    try:
        done = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
            capture_output=True, text=True, timeout=15, check=False
        )
        return done.returncode == 0 and shortcut_path.exists()
    except (OSError, subprocess.SubprocessError):
        return False


class InstallWorker(QThread):
    progress = Signal(int, str)
    completed = Signal(str)
    failed = Signal(str)

    def __init__(self, destination: Path) -> None:
        super().__init__()
        self.destination = destination

    def run(self) -> None:
        try:
            # PyInstaller versions may place a directory's contents one level
            # deeper than the declared --add-data destination. Resolve by name.
            game_exe = find_bundled_file(GAME_EXE, ("payload", "game"))
            game_source = game_exe.parent
            launcher_source = find_bundled_file(
                LAUNCHER_EXE, ("payload", "launcher")
            )
            files = [p for p in game_source.rglob("*") if p.is_file()]
            if not files:
                raise RuntimeError("Папка с файлами игры пуста.")
            self.destination.mkdir(parents=True, exist_ok=True)
            total = len(files) + 1
            for index, source in enumerate(files, start=1):
                relative = source.relative_to(game_source)
                target = self.destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                self.progress.emit(round(index * 92 / total), f"Копирование: {relative.name}")
            launcher_target = self.destination / LAUNCHER_EXE
            shutil.copy2(launcher_source, launcher_target)
            data_dir = self.destination / "UserData"
            data_dir.mkdir(exist_ok=True)
            (data_dir / "install.json").write_text(
                json.dumps({"product": APP_NAME, "version": APP_VERSION},
                           ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
            self.progress.emit(100, "Установка завершена")
            self.completed.emit(str(launcher_target))
        except Exception as exc:
            self.failed.emit(f"{exc}\n\n{traceback.format_exc(limit=2)}")


class ActionButton(QPushButton):
    def __init__(self, text: str, primary: bool = False) -> None:
        super().__init__(text)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(48)
        self.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        if primary:
            self.setStyleSheet(
                "QPushButton{background:#B9F36A;color:#111A25;border:0;border-radius:12px;padding:0 20px;}"
                "QPushButton:hover{background:#D0FF88;} QPushButton:disabled{background:#394653;color:#788693;}"
            )
        else:
            self.setStyleSheet(
                "QPushButton{background:#1B2A3A;color:#EAF1F7;border:1px solid #34485B;border-radius:12px;padding:0 18px;}"
                "QPushButton:hover{background:#26394C;border-color:#58758D;}"
            )


class FrontlineWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.worker: InstallWorker | None = None
        self.installed_launcher: Path | None = None
        self.install_mode = not is_installed_launcher()
        self.setWindowTitle("FRONTLINE | BF-320")
        self.setMinimumSize(980, 650)
        self.resize(1080, 700)
        icon = bundle_path("payload", "icon.ico")
        if icon.is_file():
            self.setWindowIcon(QIcon(str(icon)))
        self._build_shell()
        self._show_install_page() if self.install_mode else self._show_game_page()

    def _build_shell(self) -> None:
        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(310)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(30, 34, 30, 28)
        side.setSpacing(16)
        logo = QLabel("F")
        logo.setAlignment(Qt.AlignCenter)
        logo.setFixedSize(58, 58)
        logo.setStyleSheet("background:#B9F36A;color:#101A25;border-radius:18px;font-size:30px;font-weight:900;")
        side.addWidget(logo, 0, Qt.AlignLeft)
        wordmark = QLabel("FRONTLINE")
        wordmark.setStyleSheet("font-size:25px;font-weight:900;letter-spacing:2px;color:#F4F7FA;")
        side.addWidget(wordmark)
        subtitle = QLabel("TACTICAL MULTIPLAYER\nBF-320 ACCESS EDITION")
        subtitle.setStyleSheet("font-size:10px;font-weight:700;letter-spacing:1.6px;color:#91A2B3;")
        side.addWidget(subtitle)
        side.addSpacing(20)
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color:#26394B;background:#26394B;max-height:1px;")
        side.addWidget(line)
        title = QLabel("ОПЕРАЦИЯ BF-320")
        title.setStyleSheet("font-size:11px;font-weight:800;letter-spacing:1.2px;color:#B9F36A;")
        side.addWidget(title)
        info = QLabel("Одна арена.\nДве команды.\nНикаких аккаунтов и игровых серверов.")
        info.setStyleSheet("font-size:15px;color:#E0E7EE;")
        side.addWidget(info)
        side.addStretch(1)
        network = QFrame()
        network.setObjectName("networkCard")
        network_layout = QVBoxLayout(network)
        network_layout.setContentsMargins(16, 15, 16, 15)
        network_layout.setSpacing(7)
        net_head = QLabel("P2P CONNECTION")
        net_head.setStyleSheet("font-size:10px;font-weight:800;letter-spacing:1.1px;color:#B9F36A;")
        net_body = QLabel("Прямое соединение между ПК.\nКод комнаты не заменяет IP ведущего.")
        net_body.setWordWrap(True)
        net_body.setStyleSheet("font-size:11px;color:#AFBBC7;")
        network_layout.addWidget(net_head)
        network_layout.addWidget(net_body)
        side.addWidget(network)
        footer = QLabel(f"WINDOWS 10/11  •  x64  •  v{APP_VERSION}")
        footer.setStyleSheet("font-size:9px;color:#718293;letter-spacing:1px;")
        side.addWidget(footer)
        self.content = QWidget()
        self.content.setObjectName("content")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(42, 34, 42, 32)
        self.content_layout.setSpacing(18)
        outer.addWidget(sidebar)
        outer.addWidget(self.content, 1)
        central.setStyleSheet(
            "QWidget#root{background:#0A111B;}"
            "QFrame#sidebar{background:#101C2A;border-right:1px solid #1D2B39;}"
            "QWidget#content{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #111D2B,stop:1 #0B131E);}"
            "QLabel{font-family:'Segoe UI';}"
            "QFrame#networkCard{background:#152536;border:1px solid #273C50;border-radius:13px;}"
            "QLineEdit{background:#0C1722;border:1px solid #31465B;border-radius:10px;padding:13px;color:#F4F7FA;font-size:14px;}"
            "QLineEdit:focus{border:1px solid #B9F36A;}"
            "QCheckBox{color:#AAB8C6;font-size:11px;spacing:9px;}"
            "QProgressBar{background:#182838;border:0;border-radius:6px;height:10px;text-align:center;color:transparent;}"
            "QProgressBar::chunk{background:#B9F36A;border-radius:6px;}"
        )

    def _clear_content(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _heading(self, eyebrow: str, title: str, description: str) -> None:
        top = QLabel(eyebrow.upper())
        top.setStyleSheet("color:#B9F36A;font-size:10px;font-weight:800;letter-spacing:2px;")
        heading = QLabel(title)
        heading.setWordWrap(True)
        heading.setStyleSheet("color:#F4F7FA;font-size:28px;font-weight:800;")
        desc = QLabel(description)
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#9DADBC;font-size:12px;")
        for widget in (top, heading, desc):
            self.content_layout.addWidget(widget)

    def _show_install_page(self) -> None:
        self._clear_content()
        self._heading("Установка игры", "Собери свой отряд.",
                      "Установщик FRONTLINE для Windows. Введи код доступа и выбери папку установки.")
        card = QFrame()
        card.setStyleSheet("background:#142333;border:1px solid #2A3D50;border-radius:18px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 21, 22, 22)
        layout.setSpacing(11)
        code_label = QLabel("КОД ДОСТУПА")
        code_label.setStyleSheet("font-size:10px;font-weight:800;letter-spacing:1.4px;color:#B9F36A;")
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("ВВЕДИТЕ КОД  •  BF-320")
        self.code_input.setMaxLength(12)
        self.code_input.textChanged.connect(self._validate_install_form)
        layout.addWidget(code_label)
        layout.addWidget(self.code_input)
        path_label = QLabel("ПАПКА УСТАНОВКИ")
        path_label.setStyleSheet("font-size:10px;font-weight:800;letter-spacing:1.4px;color:#B9F36A;margin-top:8px;")
        path_row = QHBoxLayout()
        self.path_input = QLineEdit(str(default_install_dir()))
        self.path_input.textChanged.connect(self._validate_install_form)
        browse = ActionButton("Обзор")
        browse.setMinimumWidth(94)
        browse.clicked.connect(self._browse_folder)
        path_row.addWidget(self.path_input, 1)
        path_row.addWidget(browse)
        layout.addWidget(path_label)
        layout.addLayout(path_row)
        self.agree = QCheckBox("Я принимаю условия лицензий переданных моделей и понимаю принцип P2P-подключения.")
        self.agree.stateChanged.connect(self._validate_install_form)
        layout.addWidget(self.agree)
        self.content_layout.addWidget(card)
        self.progress_label = QLabel("ГОТОВ К УСТАНОВКЕ")
        self.progress_label.setStyleSheet("font-size:10px;font-weight:800;letter-spacing:1.2px;color:#91A2B3;")
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.content_layout.addWidget(self.progress_label)
        self.content_layout.addWidget(self.progress)
        row = QHBoxLayout()
        self.install_button = ActionButton("УСТАНОВИТЬ FRONTLINE  →", primary=True)
        self.install_button.setMinimumWidth(250)
        self.install_button.setEnabled(False)
        self.install_button.clicked.connect(self._start_install)
        row.addWidget(self.install_button)
        row.addStretch(1)
        self.content_layout.addLayout(row)
        note = QLabel("BF-320 — код доступа к установке и комнате. Он не является глобальным поиском игроков или адресом хоста.")
        note.setWordWrap(True)
        note.setStyleSheet("font-size:10px;color:#718496;")
        self.content_layout.addWidget(note)
        self.content_layout.addStretch(1)

    def _validate_install_form(self, *_args) -> None:
        valid = (
            self.code_input.text().strip().upper() == ACCESS_CODE
            and bool(self.path_input.text().strip())
            and self.agree.isChecked()
            and not (self.worker and self.worker.isRunning())
        )
        self.install_button.setEnabled(valid)

    def _browse_folder(self) -> None:
        current = self.path_input.text().strip() or str(default_install_dir())
        selected = QFileDialog.getExistingDirectory(self, "Выберите папку", current)
        if selected:
            self.path_input.setText(selected)

    def _start_install(self) -> None:
        if self.code_input.text().strip().upper() != ACCESS_CODE:
            QMessageBox.warning(self, "Код доступа", "Для этой сборки требуется BF-320.")
            return
        destination = Path(self.path_input.text().strip()).expanduser()
        if destination.exists() and not destination.is_dir():
            QMessageBox.warning(self, "Папка установки", "Указанный путь занят файлом.")
            return
        self.install_button.setEnabled(False)
        self.code_input.setEnabled(False)
        self.path_input.setEnabled(False)
        self.progress.setValue(0)
        self.progress_label.setText("УСТАНОВКА ВЫПОЛНЯЕТСЯ")
        self.worker = InstallWorker(destination)
        self.worker.progress.connect(self._on_progress)
        self.worker.completed.connect(self._on_install_complete)
        self.worker.failed.connect(self._on_install_failed)
        self.worker.start()

    def _on_progress(self, value: int, message: str) -> None:
        self.progress.setValue(value)
        self.progress_label.setText(message.upper())

    def _on_install_complete(self, launcher_path: str) -> None:
        self.installed_launcher = Path(launcher_path)
        desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
        start_menu = Path(os.environ.get("APPDATA", str(Path.home()))) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / APP_NAME
        create_shortcut(desktop / f"{APP_NAME}.lnk", self.installed_launcher, self.installed_launcher.parent)
        create_shortcut(start_menu / f"{APP_NAME}.lnk", self.installed_launcher, self.installed_launcher.parent)
        self._show_complete_page()

    def _on_install_failed(self, message: str) -> None:
        self.progress_label.setText("УСТАНОВКА ПРЕРВАНА")
        QMessageBox.critical(self, "Не удалось установить игру", message)
        self.code_input.setEnabled(True)
        self.path_input.setEnabled(True)
        self._validate_install_form()

    def _show_complete_page(self) -> None:
        self._clear_content()
        self._heading("Установка завершена", "Добро пожаловать на поле боя.",
                      "FRONTLINE установлена. Профиль и настройки будут храниться локально.")
        card = QFrame()
        card.setStyleSheet("background:#142333;border:1px solid #2A3D50;border-radius:18px;")
        inner = QVBoxLayout(card)
        inner.setContentsMargins(24, 24, 24, 24)
        ok = QLabel("✓  ГОТОВО")
        ok.setStyleSheet("font-size:13px;font-weight:900;letter-spacing:1.5px;color:#B9F36A;")
        where = QLabel(str(self.installed_launcher.parent if self.installed_launcher else default_install_dir()))
        where.setWordWrap(True)
        where.setStyleSheet("font-size:12px;color:#DCE5ED;")
        inner.addWidget(ok)
        inner.addWidget(where)
        self.content_layout.addWidget(card)
        play = ActionButton("ЗАПУСТИТЬ FRONTLINE  →", primary=True)
        play.clicked.connect(self._launch_installed)
        folder = ActionButton("ОТКРЫТЬ ПАПКУ")
        folder.clicked.connect(self._open_install_folder)
        row = QHBoxLayout()
        row.addWidget(play)
        row.addWidget(folder)
        row.addStretch(1)
        self.content_layout.addLayout(row)
        self.content_layout.addStretch(1)

    def _show_game_page(self) -> None:
        self._clear_content()
        self._heading("Система готова", "FRONTLINE установлена.",
                      "Выбери запуск игры или открой папку с локальными файлами и настройками.")
        card = QFrame()
        card.setStyleSheet("background:#142333;border:1px solid #2A3D50;border-radius:18px;")
        box = QVBoxLayout(card)
        box.setContentsMargins(24, 24, 24, 24)
        badge = QLabel("●  УСТАНОВЛЕНО ЛОКАЛЬНО")
        badge.setStyleSheet("font-size:11px;font-weight:800;letter-spacing:1px;color:#B9F36A;")
        name = QLabel("FRONTLINE  /  BF-320")
        name.setStyleSheet("font-size:23px;font-weight:900;color:#F4F7FA;")
        desc = QLabel(f"Версия {APP_VERSION}  •  Windows x64  •  Сохранения на этом ПК")
        desc.setStyleSheet("font-size:11px;color:#91A2B3;")
        box.addWidget(badge)
        box.addWidget(name)
        box.addWidget(desc)
        self.content_layout.addWidget(card)
        row = QHBoxLayout()
        play = ActionButton("ИГРАТЬ  →", primary=True)
        play.clicked.connect(self._launch_installed)
        folder = ActionButton("ПАПКА ИГРЫ")
        folder.clicked.connect(self._open_install_folder)
        settings = ActionButton("ЛОКАЛЬНЫЕ ДАННЫЕ")
        settings.clicked.connect(self._open_user_data)
        for button in (play, folder, settings):
            row.addWidget(button)
        self.content_layout.addLayout(row)
        net = QFrame()
        net.setStyleSheet("background:#101D2A;border:1px solid #263A4D;border-radius:15px;")
        net_layout = QVBoxLayout(net)
        net_layout.setContentsMargins(19, 17, 19, 17)
        title = QLabel("КАК ПОДКЛЮЧИТЬСЯ К ДРУГУ")
        title.setStyleSheet("font-size:10px;font-weight:900;letter-spacing:1.3px;color:#B9F36A;")
        body = QLabel(
            "1. Ведущий создаёт комнату в игре и сообщает доступный IP-адрес.\\n"
            "2. Второй игрок вводит BF-320 и IP ведущего.\\n"
            "3. Для прямого соединения может потребоваться проброс UDP 24567 на роутере "
            "или общая виртуальная LAN/VPN-сеть."
        )
        body.setWordWrap(True)
        body.setStyleSheet("font-size:11px;color:#C0CBD5;")
        net_layout.addWidget(title)
        net_layout.addWidget(body)
        self.content_layout.addWidget(net)
        self.content_layout.addStretch(1)

    def _launch_installed(self) -> None:
        base = self.installed_launcher.parent if self.installed_launcher else Path(sys.executable).resolve().parent
        exe = base / GAME_EXE
        if not exe.is_file():
            QMessageBox.warning(self, "Файл игры не найден", f"Не найден файл:\n{exe}")
            return
        if not QProcess.startDetached(str(exe), [], str(exe.parent)):
            QMessageBox.critical(self, "Запуск не удался", "Windows не смогла запустить FRONTLINE.exe.")

    def _open_install_folder(self) -> None:
        base = self.installed_launcher.parent if self.installed_launcher else Path(sys.executable).resolve().parent
        try:
            os.startfile(str(base))  # type: ignore[attr-defined]
        except Exception as exc:
            QMessageBox.warning(self, "Папка игры", str(exc))

    def _open_user_data(self) -> None:
        base = self.installed_launcher.parent if self.installed_launcher else Path(sys.executable).resolve().parent
        target = base / "UserData"
        target.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(target))  # type: ignore[attr-defined]
        except Exception as exc:
            QMessageBox.warning(self, "Локальные данные", str(exc))


def verify_bundled_payload() -> int:
    """Smoke-test the self-extracting installer before it is published."""
    try:
        find_bundled_file(GAME_EXE, ("payload", "game"))
        find_bundled_file(LAUNCHER_EXE, ("payload", "launcher"))
        return 0
    except FileNotFoundError:
        return 20


def main() -> int:
    if "--verify-payload" in sys.argv:
        return verify_bundled_payload()

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    window = FrontlineWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
