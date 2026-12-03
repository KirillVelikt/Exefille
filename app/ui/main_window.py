import socket
import webbrowser
from pathlib import Path
from urllib.parse import quote

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QPixmap, QDesktopServices
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QLineEdit, QTextEdit, QFrame,
    QStackedWidget, QScrollArea, QDialog, QRadioButton, QButtonGroup,
    QDialogButtonBox, QMessageBox, QSlider, QFileDialog
)

from app.paths import resource_path, user_dir
from app.services.store import LocalStore
from app.services.library import Library
from app.services.assistant import ReferenceAssistant
from app.services.transfer import TransferService

PROFILES = {
    "trauma": "Травматолог-ортопед", "hand": "Хирург кисти",
    "ortho": "Ортопед", "peds": "Детский травматолог",
    "neuro": "Нейрохирург", "foot": "Хирург стопы",
    "radiology": "Врач-рентгенолог", "general_surgery": "Общая хирургия"
}
NAV = [
    "Главная", "Анатомия", "Переломы", "Вывихи", "Повреждения связок",
    "Позвоночник", "Кисть и стопа", "Детская травматология",
    "Операции и остеосинтез", "Реабилитация", "Классификации",
    "Неотложная помощь", "Памятки PRO", "PDF-библиотека",
    "Рентген-атлас", "Калькуляторы", "ИИ-помощник", "Избранное",
    "Мои заметки", "Подключить Android"
]
STYLE = """
QWidget { background:#0b1522; color:#e8f1fa; font-family:'Segoe UI'; font-size:13px; }
QFrame#Panel { background:#13263a; border:1px solid #2a4b68; border-radius:14px; }
QFrame#Card { background:#152d45; border:1px solid #315a7c; border-radius:13px; }
QLabel#Hero { font-size:27px; font-weight:700; color:#ffffff; }
QLabel#Section { font-size:20px; font-weight:700; color:#eaf6ff; }
QLabel#Muted { color:#9db5c9; }
QPushButton { background:#1b3d5d; border:1px solid #376b95; border-radius:9px; padding:9px 12px; color:#eff8ff; text-align:left; }
QPushButton:hover { background:#215a88; border-color:#65c7ff; }
QPushButton#Primary { background:#1269b5; border-color:#48baff; font-weight:700; }
QLineEdit { background:#10263b; border:1px solid #37658a; border-radius:10px; padding:11px; color:white; }
QTextEdit { background:#0f2031; border:1px solid #2c4e6d; border-radius:10px; padding:10px; color:#e5eff8; }
QListWidget { background:#0e1e2d; border:0; outline:0; }
QListWidget::item { padding:9px; border-radius:8px; }
QListWidget::item:selected { background:#155b96; }
QScrollArea { border:0; background:transparent; }
"""

def panel(name="Panel"):
    widget = QFrame()
    widget.setObjectName(name)
    return widget

class SpecialtyDialog(QDialog):
    def __init__(self, current="trauma", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройка TRAUMA PRO")
        self.setMinimumWidth(420)
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        heading = QLabel("Выберите специальность")
        heading.setObjectName("Section")
        layout.addWidget(heading)
        layout.addWidget(QLabel("Профиль определяет доступные разделы. Его можно поменять позже."))
        self.buttons = {}
        self.group = QButtonGroup(self)
        for key, title in PROFILES.items():
            button = QRadioButton(title)
            self.group.addButton(button)
            self.buttons[key] = button
            layout.addWidget(button)
        self.buttons.get(current, self.buttons["trauma"]).setChecked(True)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        layout.addWidget(box)

    def value(self):
        return next((key for key, button in self.buttons.items() if button.isChecked()), "trauma")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TRAUMA PRO — Справочник травматолога-ортопеда")
        self.resize(1440, 900)
        self.setMinimumSize(1080, 700)
        self.setStyleSheet(STYLE)
        self.store = LocalStore()
        self.library = Library()
        self.ai = ReferenceAssistant()
        self.transfer = None

        if not self.store.data.get("setup_done"):
            wizard = SpecialtyDialog(self.store.data.get("specialty", "trauma"), self)
            if wizard.exec() == QDialog.Accepted:
                self.store.data["specialty"] = wizard.value()
            self.store.data["setup_done"] = True
            self.store.save()

        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(12)

        sidebar = panel()
        sidebar.setFixedWidth(235)
        side = QVBoxLayout(sidebar)
        brand = QLabel("🦴  TRAUMA PRO\n      Справочник врача")
        brand.setStyleSheet("font-size:19px;font-weight:700;padding:12px;color:#75caff")
        side.addWidget(brand)
        self.profile_button = QPushButton("Профиль: " + PROFILES.get(self.store.data["specialty"], PROFILES["trauma"]))
        self.profile_button.clicked.connect(self.change_profile)
        side.addWidget(self.profile_button)
        self.nav = QListWidget()
        self.nav.addItems(NAV)
        self.nav.setCurrentRow(0)
        side.addWidget(self.nav, 1)
        state = QLabel("● ОФЛАЙН\nДанные хранятся на этом ПК")
        state.setStyleSheet("color:#73ddb0;padding:8px")
        side.addWidget(state)
        outer.addWidget(sidebar)

        content = QVBoxLayout()
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по справочнику, классификациям и памяткам…")
        self.search.returnPressed.connect(self.search_local)
        top.addWidget(self.search, 1)
        search_button = QPushButton("Найти")
        search_button.clicked.connect(self.search_local)
        top.addWidget(search_button)
        content.addLayout(top)
        self.stack = QStackedWidget()
        content.addWidget(self.stack, 1)
        outer.addLayout(content, 1)
        self.setCentralWidget(root)

        self.home = QWidget()
        self.home_layout = QVBoxLayout(self.home)
        self.detail = QWidget()
        self.detail_layout = QVBoxLayout(self.detail)
        self.stack.addWidget(self.home)
        self.stack.addWidget(self.detail)
        self.nav.currentTextChanged.connect(self.navigate)
        self.show_home()

    def clear_detail(self):
        while self.detail_layout.count():
            item = self.detail_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def card(self, title, description, callback=None):
        frame = panel("Card")
        layout = QVBoxLayout(frame)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size:16px;font-weight:700;color:#82d3ff")
        description_label = QLabel(description)
        description_label.setWordWrap(True)
        description_label.setObjectName("Muted")
        layout.addWidget(title_label)
        layout.addWidget(description_label)
        if callback:
            button = QPushButton("Открыть →")
            button.clicked.connect(callback)
            layout.addWidget(button)
        return frame

    def show_home(self):
        while self.home_layout.count():
            item = self.home_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        hero = panel()
        hero_layout = QVBoxLayout(hero)
        heading = QLabel("TRAUMA PRO")
        heading.setObjectName("Hero")
        hero_layout.addWidget(heading)
        subtitle = QLabel("Профессиональный справочник травматолога-ортопеда")
        subtitle.setObjectName("Section")
        hero_layout.addWidget(subtitle)
        description = QLabel("Локальная библиотека · Рентген-атлас · Памятки PRO · ИИ-поиск")
        description.setObjectName("Muted")
        hero_layout.addWidget(description)
        self.home_layout.addWidget(hero)

        cards = [
            ("🦴 Переломы", "Описание и классификации", "Переломы"),
            ("🩻 Рентген-атлас", "Учебные примеры", "Рентген-атлас"),
            ("📚 Памятки PRO", "PDF и чек-листы", "Памятки PRO"),
            ("🧭 Классификации", "AO/OTA и системы", "Классификации"),
            ("🧮 Калькуляторы", "Шкала боли ВАШ", "Калькуляторы"),
            ("🤖 ИИ-помощник", "Поиск по локальной базе", "ИИ-помощник"),
            ("📱 TRAUMA MOBILE", "Локальная передача изображений", "Подключить Android"),
            ("📄 PDF-библиотека", "Локальные документы", "PDF-библиотека")
        ]
        grid = QGridLayout()
        for index, (title, desc, target) in enumerate(cards):
            grid.addWidget(self.card(title, desc, lambda t=target: self.open_section(t)), index // 4, index % 4)
        self.home_layout.addLayout(grid)
        warning = QLabel("Демо-атлас содержит синтетические иллюстрации, а не клинические рентгенограммы. "
                         "ИИ выполняет поиск по текстам и не диагностирует изображения.")
        warning.setWordWrap(True)
        warning.setStyleSheet("color:#ffd18a;padding:12px;background:#302819;border-radius:10px")
        self.home_layout.addWidget(warning)
        self.home_layout.addStretch(1)
        self.stack.setCurrentWidget(self.home)

    def navigate(self, section):
        if section == "Главная":
            self.show_home()
        else:
            self.open_section(section)

    def open_section(self, section):
        self.clear_detail()
        heading = QLabel(section)
        heading.setObjectName("Section")
        self.detail_layout.addWidget(heading)
        if section == "Рентген-атлас":
            self.show_xray()
            return
        if section == "ИИ-помощник":
            self.show_ai()
            return
        if section == "Подключить Android":
            self.show_transfer()
            return
        if section == "PDF-библиотека":
            self.show_pdf()
            return
        if section == "Мои заметки":
            self.show_notes()
            return
        if section == "Калькуляторы":
            self.show_calculator()
            return
        if section == "Избранное":
            favorites = set(self.store.data.get("favorites", []))
            items = [m for m in self.library.materials if m["id"] in favorites]
        elif section == "Памятки PRO":
            items = [m for m in self.library.materials if m.get("category") in ("Памятки", "Неотложная помощь", "Реабилитация")]
        else:
            items = [m for m in self.library.materials if m.get("category") == section]
            if not items:
                items = [m for m in self.library.materials
                         if self.store.data["specialty"] in m.get("specialties", [])]
        self.render_materials(items)
        self.stack.setCurrentWidget(self.detail)

    def render_materials(self, items):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        layout = QVBoxLayout(body)
        for item in items:
            frame = panel("Card")
            v = QVBoxLayout(frame)
            title = QLabel(item["title"])
            title.setStyleSheet("font-size:16px;font-weight:700;color:#82d3ff")
            v.addWidget(title)
            text = QLabel(item["body"])
            text.setWordWrap(True)
            v.addWidget(text)
            source = QLabel("Источник: " + item.get("source", "не указан") + " · Требуется проверка редактором")
            source.setObjectName("Muted")
            v.addWidget(source)
            link = QPushButton("Открыть первоисточник ↗")
            link.clicked.connect(lambda _, url=item.get("url", ""): webbrowser.open(url))
            v.addWidget(link)
            favorite = QPushButton("Убрать из избранного" if item["id"] in self.store.data.get("favorites", []) else "В избранное ☆")
            favorite.clicked.connect(lambda _, item_id=item["id"]: self.toggle_favorite(item_id))
            v.addWidget(favorite)
            layout.addWidget(frame)
        if not items:
            layout.addWidget(QLabel("В локальной библиотеке пока нет материалов для этого раздела."))
        layout.addStretch(1)
        scroll.setWidget(body)
        self.detail_layout.addWidget(scroll)
        self.stack.setCurrentWidget(self.detail)

    def toggle_favorite(self, item_id):
        favorites = self.store.data.setdefault("favorites", [])
        if item_id in favorites:
            favorites.remove(item_id)
        else:
            favorites.append(item_id)
        self.store.save()
        self.open_section("Избранное")

    def search_local(self):
        query = self.search.text().strip()
        if not query:
            return
        self.clear_detail()
        heading = QLabel("Результаты поиска")
        heading.setObjectName("Section")
        self.detail_layout.addWidget(heading)
        matches = self.library.search(query, self.store.data["specialty"])
        self.render_materials(matches)
        self.stack.setCurrentWidget(self.detail)

    def show_xray(self):
        warning = QLabel("Учебные синтетические иллюстрации. Не реальные рентгенограммы; не использовать для диагностики.")
        warning.setWordWrap(True)
        warning.setStyleSheet("color:#ffd18a;padding:12px;background:#302819;border-radius:10px")
        self.detail_layout.addWidget(warning)
        directory = resource_path("assets/xray")
        files = sorted(directory.glob("*.jpg")) if directory.exists() else []
        if not files:
            self.detail_layout.addWidget(QLabel("В этой ветке репозитория снимки не загружены. В полном архиве проекта есть шесть синтетических примеров."))
        for path in files:
            label = QLabel(path.stem.replace("_", " ").title())
            pix = QPixmap(str(path))
            label.setPixmap(pix.scaled(440, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.detail_layout.addWidget(label)
        self.stack.setCurrentWidget(self.detail)

    def show_ai(self):
        self.detail_layout.addWidget(QLabel("ИИ-помощник этой версии — поиск по локальным текстам, не модель диагностики. Не вводите личные данные пациентов."))
        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setText("Задайте вопрос по разделам установленной библиотеки.")
        self.detail_layout.addWidget(self.chat, 1)
        row = QHBoxLayout()
        self.question = QLineEdit()
        self.question.setPlaceholderText("Например: что документировать при травме кисти?")
        row.addWidget(self.question, 1)
        find = QPushButton("Найти")
        find.clicked.connect(self.ask_ai)
        row.addWidget(find)
        online = QPushButton("Онлайн-поиск ↗")
        online.clicked.connect(self.search_online)
        row.addWidget(online)
        self.detail_layout.addLayout(row)
        self.stack.setCurrentWidget(self.detail)

    def ask_ai(self):
        query = self.question.text().strip()
        if not query:
            return
        self.chat.append("\nВы: " + query)
        self.chat.append("\nTRAUMA PRO:\n" + self.ai.answer(query, self.store.data["specialty"]))
        self.question.clear()

    def search_online(self):
        query = self.question.text().strip()
        if query:
            webbrowser.open("https://www.google.com/search?q=" + quote(query + " clinical guideline trauma"))

    def show_pdf(self):
        directory = resource_path("content/pdf")
        files = sorted(directory.glob("*.pdf")) if directory.exists() else []
        for path in files:
            button = QPushButton("Открыть: " + path.name)
            button.clicked.connect(lambda _, p=path: QDesktopServices.openUrl(QUrl.fromLocalFile(str(p))))
            self.detail_layout.addWidget(button)
        if not files:
            self.detail_layout.addWidget(QLabel("PDF-библиотека находится в полном архиве проекта."))
        self.stack.setCurrentWidget(self.detail)

    def show_notes(self):
        self.detail_layout.addWidget(QLabel("Заметки хранятся локально. Не помещайте сюда идентифицирующие данные пациентов."))
        title = QLineEdit()
        title.setPlaceholderText("Заголовок")
        body = QTextEdit()
        body.setPlaceholderText("Текст заметки")
        save = QPushButton("Сохранить")
        def save_note():
            if title.text().strip() and body.toPlainText().strip():
                self.store.data.setdefault("notes", []).append({"title": title.text().strip(), "body": body.toPlainText().strip()})
                self.store.save()
                self.open_section("Мои заметки")
        save.clicked.connect(save_note)
        self.detail_layout.addWidget(title)
        self.detail_layout.addWidget(body, 1)
        self.detail_layout.addWidget(save)
        for note in self.store.data.get("notes", []):
            self.detail_layout.addWidget(self.card(note.get("title", "Заметка"), note.get("body", "")))
        self.stack.setCurrentWidget(self.detail)

    def show_calculator(self):
        self.detail_layout.addWidget(QLabel("Визуальная аналоговая шкала боли (ВАШ), 0–10. Не устанавливает причину боли."))
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 10)
        value = QLabel("Оценка: 0/10")
        slider.valueChanged.connect(lambda n: value.setText(f"Оценка: {n}/10"))
        self.detail_layout.addWidget(slider)
        self.detail_layout.addWidget(value)
        self.stack.setCurrentWidget(self.detail)

    def show_transfer(self):
        warning = QLabel("Одноразовый локальный приёмник включается только по вашему запросу. Не используйте его для передачи идентифицирующих медицинских данных: соединение в демо-версии не шифруется.")
        warning.setWordWrap(True)
        self.detail_layout.addWidget(warning)
        self.transfer_status = QLabel("Приёмник остановлен.")
        self.detail_layout.addWidget(self.transfer_status)
        start = QPushButton("Запустить приёмник")
        start.clicked.connect(self.start_transfer)
        self.detail_layout.addWidget(start)
        stop = QPushButton("Остановить")
        stop.clicked.connect(self.stop_transfer)
        self.detail_layout.addWidget(stop)
        self.stack.setCurrentWidget(self.detail)

    def start_transfer(self):
        if self.transfer:
            return
        try:
            self.transfer = TransferService()
            token = self.transfer.start()
            self.transfer_status.setText(f"Адрес компьютера: {socket.gethostbyname(socket.gethostname())}:{self.transfer.port}\nОдноразовый код: {token}")
        except OSError as error:
            self.transfer = None
            QMessageBox.critical(self, "Не удалось запустить приёмник", str(error))

    def stop_transfer(self):
        if self.transfer:
            self.transfer.stop()
            self.transfer = None
        self.transfer_status.setText("Приёмник остановлен.")

    def change_profile(self):
        dialog = SpecialtyDialog(self.store.data.get("specialty", "trauma"), self)
        if dialog.exec() == QDialog.Accepted:
            self.store.data["specialty"] = dialog.value()
            self.store.save()
            self.profile_button.setText("Профиль: " + PROFILES[dialog.value()])
            self.show_home()

    def closeEvent(self, event):
        if self.transfer:
            self.transfer.stop()
        event.accept()
