import base64
import json
import sys
import time
from pathlib import Path

import requests
from PySide6.QtCore import Qt, QTimer, QPoint, Signal, QObject
from PySide6.QtGui import QColor, QCursor, QPainter, QPen, QBrush, QFont
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
                               QHBoxLayout, QTextEdit, QFrame, QMessageBox, QLineEdit)
from mss import mss
from pynput import mouse

API_URL = "http://127.0.0.1:8765"

class Avatar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(112, 112)
        self.dx = self.dy = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.track_cursor)
        self.timer.start(45)

    def track_cursor(self):
        local = self.mapFromGlobal(QCursor.pos())
        cx, cy = self.width()/2, self.height()/2
        self.dx = max(-5, min(5, (local.x()-cx)/12))
        self.dy = max(-4, min(4, (local.y()-cy)/15))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#8198f5"))
        painter.drawEllipse(7, 7, 98, 98)
        painter.setBrush(QColor("#b9c9ff"))
        painter.drawEllipse(15, 13, 82, 82)
        painter.setBrush(QColor("#28365f"))
        painter.drawEllipse(QPoint(int(39+self.dx), int(48+self.dy)), 9, 12)
        painter.drawEllipse(QPoint(int(72+self.dx), int(48+self.dy)), 9, 12)
        painter.setPen(QPen(QColor("#4b5c91"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawArc(39, 51, 35, 25, 205*16, 130*16)

class Companion(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Exefille AI Companion")
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(330)
        self.recording = False
        self.steps = []
        self.mouse_listener = None
        self.build_ui()
        self.place_right()

    def build_ui(self):
        shell = QFrame()
        shell.setObjectName("shell")
        shell.setStyleSheet("#shell{background:#101827;border:1px solid #34445f;border-radius:20px;} QLabel{color:#eaf0ff;} QPushButton{background:#243553;color:#eaf0ff;border:1px solid #405578;border-radius:9px;padding:9px;text-align:left;} QPushButton:hover{background:#30476c;} QLineEdit,QTextEdit{background:#0b1220;color:#eaf0ff;border:1px solid #33435e;border-radius:9px;padding:8px;}")
        layout = QVBoxLayout(shell)
        layout.setContentsMargins(15, 15, 15, 15)
        head = QHBoxLayout()
        self.avatar = Avatar()
        head.addWidget(self.avatar)
        info = QVBoxLayout()
        title = QLabel("Exefille")
        title.setStyleSheet("font-size:19px;font-weight:700;color:#c5d2ff")
        self.status = QLabel("Рядом и готов помочь")
        self.status.setStyleSheet("font-size:10px;color:#8fa1bd")
        info.addWidget(title); info.addWidget(self.status); info.addStretch()
        head.addLayout(info); layout.addLayout(head)
        self.result = QTextEdit()
        self.result.setReadOnly(True)
        self.result.setPlaceholderText("Здесь появятся подсказки и анализ экрана…")
        self.result.setMaximumHeight(150)
        layout.addWidget(self.result)
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText("Спросить Exefille…")
        layout.addWidget(self.prompt)
        row = QHBoxLayout()
        ask = QPushButton("Спросить"); ask.clicked.connect(self.ask)
        observe = QPushButton("Анализ экрана"); observe.clicked.connect(self.analyze_screen)
        row.addWidget(ask); row.addWidget(observe); layout.addLayout(row)
        row2 = QHBoxLayout()
        self.record_button = QPushButton("● Записать действия мыши")
        self.record_button.clicked.connect(self.toggle_record)
        save_button = QPushButton("Сохранить урок")
        save_button.clicked.connect(self.save_lesson)
        row2.addWidget(self.record_button); row2.addWidget(save_button); layout.addLayout(row2)
        self.hint = QLabel("Экран не записывается. Нажмите «Анализ экрана» для одного снимка.")
        self.hint.setWordWrap(True); self.hint.setStyleSheet("font-size:9px;color:#8493ad")
        layout.addWidget(self.hint)
        outer = QVBoxLayout(self); outer.setContentsMargins(0,0,0,0); outer.addWidget(shell)

    def place_right(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right()-self.width()-18, screen.top()+screen.height()//3)

    def ask(self):
        text = self.prompt.text().strip()
        if not text:
            return
        try:
            response = requests.post(API_URL + "/api/chat", json={"message":text}, timeout=180)
            response.raise_for_status()
            self.result.setPlainText(response.json()["answer"])
            self.prompt.clear()
        except requests.RequestException as error:
            self.result.setPlainText("Не удалось подключиться к Exefille AI: " + str(error))

    def analyze_screen(self):
        self.status.setText("Делаю один снимок экрана…")
        QApplication.processEvents()
        try:
            with mss() as capture:
                shot = capture.grab(capture.monitors[1])
                from PIL import Image
                import io
                image = Image.frombytes("RGB", shot.size, shot.rgb)
                image.thumbnail((1600, 1000))
                buffer = io.BytesIO()
                image.save(buffer, format="JPEG", quality=78)
            prompt = self.prompt.text().strip() or "Опиши интерфейс на экране, найди важные элементы и объясни следующий шаг. Не выполняй действия."
            payload = {"prompt":prompt, "image_data":base64.b64encode(buffer.getvalue()).decode("ascii"), "mime_type":"image/jpeg"}
            response = requests.post(API_URL + "/api/desktop/analyze", json=payload, timeout=180)
            response.raise_for_status()
            self.result.setPlainText(response.json()["analysis"])
            self.status.setText("Снимок обработан")
        except Exception as error:
            self.status.setText("Ошибка анализа")
            self.result.setPlainText(str(error))

    def toggle_record(self):
        if not self.recording:
            self.steps = []
            self.recording = True
            self.mouse_listener = mouse.Listener(on_click=self.record_click)
            self.mouse_listener.start()
            self.record_button.setText("■ Остановить запись")
            self.status.setText("Записываются только клики мыши")
            self.hint.setText("Запись активна. Клавиатура, текст, пароли и снимки экрана не записываются.")
        else:
            self.recording = False
            if self.mouse_listener:
                self.mouse_listener.stop()
                self.mouse_listener = None
            self.record_button.setText("● Записать действия мыши")
            self.status.setText(f"Записано кликов: {len(self.steps)}")
            self.hint.setText("Нажмите «Сохранить урок», чтобы сохранить последовательность локально.")

    def record_click(self, x, y, button, pressed):
        if pressed and self.recording and len(self.steps) < 200:
            self.steps.append({"action":"click", "x":int(x), "y":int(y), "button":str(button).split(".")[-1], "time":round(time.time(),2)})

    def save_lesson(self):
        if self.recording:
            QMessageBox.information(self, "Запись активна", "Сначала остановите запись действий.")
            return
        if not self.steps:
            QMessageBox.information(self, "Нет действий", "Сначала запишите несколько кликов мышью.")
            return
        title = self.prompt.text().strip() or "Демонстрация действий"
        try:
            response = requests.post(API_URL + "/api/desktop/lessons",
                                     json={"title":title, "steps":self.steps}, timeout=20)
            response.raise_for_status()
            self.status.setText(f"Урок сохранён · {len(self.steps)} шагов")
            self.result.setPlainText("Последовательность сохранена. Следующий этап — попросить Exefille объяснить её и превратить в инструкцию.")
            self.steps = []
        except requests.RequestException as error:
            self.result.setPlainText("Не удалось сохранить урок: " + str(error))

    def closeEvent(self, event):
        self.recording = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    companion = Companion()
    companion.show()
    sys.exit(app.exec())
