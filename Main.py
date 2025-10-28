import sys
import random
import math
import os
import subprocess
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QLabel, QGraphicsOpacityEffect, QHBoxLayout,
    QGraphicsDropShadowEffect, QMessageBox
)
from PyQt5.QtCore import QTimer, Qt, QUrl
from PyQt5.QtGui import QFont, QColor, QLinearGradient, QBrush, QPainter, QPen, QMovie
from PyQt5.uic import loadUi


class LevitatingButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.gradient_offset = 0.0
        self.hovered = False
        self.smooth_phase = 0.0
        self.levitation_phase = random.random() * math.pi * 2
        self.base_y = None
        self.current_y = 0.0
        self.velocity = 0.0
        self.base_color = QColor("#111")
        self.setup_button()

        self.gradient_timer = QTimer(self)
        self.gradient_timer.timeout.connect(self.update_gradient)
        self.levitation_timer = QTimer(self)
        self.levitation_timer.timeout.connect(self.update_levitation)
        self.levitation_timer.start(16)

    def setup_button(self):
        self.setFixedSize(220, 90)
        self.setFont(QFont("Orbitron", 14, QFont.Bold))
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.base_color.name()};
                border: 2px solid transparent;
                color: white;
                border-radius: 12px;
                padding: 0.6em 2em;
            }}
        """)

        glow = QGraphicsDropShadowEffect(self)
        glow.setBlurRadius(45)
        glow.setColor(QColor(180, 0, 255, 130))
        glow.setOffset(0, 0)
        self.setGraphicsEffect(glow)

    def animate_hover(self, entering: bool):
        color = self.base_color.lighter(120) if entering else self.base_color
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color.name()};
                border: 2px solid transparent;
                color: white;
                border-radius: 12px;
                padding: 0.6em 2px;
            }}
        """)

    def enterEvent(self, event):
        self.hovered = True
        self.gradient_timer.start(30)
        self.animate_hover(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hovered = False
        self.gradient_timer.stop()
        self.animate_hover(False)
        super().leaveEvent(event)

    def update_gradient(self):
        if self.hovered:
            self.smooth_phase += 0.9
            self.gradient_offset = (0.5 + 0.5 * math.sin(self.smooth_phase)) % 1.0
            self.update()

    def update_levitation(self):
        if self.base_y is None:
            self.base_y = self.y()
            self.current_y = float(self.base_y)

        self.levitation_phase += 0.2
        target_offset = math.sin(self.levitation_phase) * 8
        target_y = self.base_y + target_offset

        stiffness = 0.1
        damping = 0.85
        acceleration = (target_y - self.current_y) * stiffness
        self.velocity = self.velocity * damping + acceleration
        self.current_y += self.velocity
        self.move(self.x(), int(self.current_y))

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        grad = QLinearGradient(0, 0, self.width(), self.height())
        colors = ["#a000ff", "#c800ff", "#ff66ff", "#d966ff", "#8a00ff"]
        step = 1.0 / (len(colors) - 1)

        for i, color in enumerate(colors):
            pos = (i * step + self.gradient_offset) % 1.0
            grad.setColorAt(pos, QColor(color))

        pen = QPen(QBrush(grad), 4)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(2, 2, -2, -2), 12, 12)

class MainForm(QWidget):
    def __init__(self):
        super().__init__()
        loadUi('MainForm.ui', self)

        self.setWindowTitle("Fullscreen Application")

        self.player = QMediaPlayer()
        self.player.setMedia(QMediaContent(QUrl.fromLocalFile("pam.mp3")))
        self.player.setVolume(10)
        self.sound_on = True
        self.player.play()
        self.player.mediaStatusChanged.connect(self.loop_sound)

        self.sound_button = QPushButton("🔇", self)
        self.sound_button.setFixedSize(60, 30)
        self.sound_button.setCursor(Qt.PointingHandCursor)
        self.sound_button.setStyleSheet("""
            QPushButton {
                background-color: #111;
                border: 2px solid transparent;
                color: white;
                border-radius: 8px;
                padding: 0.2em 0.8em;
            }
            QPushButton:hover {
                background-color: #1c1c1c;
            }
        """)

        glow = QGraphicsDropShadowEffect(self.sound_button)
        glow.setBlurRadius(20)
        glow.setColor(QColor(180, 0, 255, 150))
        glow.setOffset(0, 0)
        self.sound_button.setGraphicsEffect(glow)
        self.sound_button.clicked.connect(self.toggle_sound)

        self.gif_label = QLabel(self)
        self.gif_label.setScaledContents(True)
        self.gif_label.setAlignment(Qt.AlignCenter)
        self.gif_label.hide()

        gif_shadow = QGraphicsDropShadowEffect(self.gif_label)
        gif_shadow.setBlurRadius(15)
        gif_shadow.setColor(QColor(0, 0, 0, 100))
        gif_shadow.setOffset(2, 2)
        self.gif_label.setGraphicsEffect(gif_shadow)

        self.no_click_count = 0
        self.sound_click_count = 0

        self.current_movie = None
        self.gif_timer = QTimer()
        self.gif_timer.setSingleShot(True)
        self.gif_timer.timeout.connect(self.hide_gif)

        self.setup_ui()
        self.position_sound_button()

    def setup_ui(self):
        self.button_layout = QHBoxLayout(self.buttonContainer)
        self.button_layout.setAlignment(Qt.AlignCenter)
        self.button_layout.setSpacing(40)

        self.yes_button = LevitatingButton("ДА-ДА")
        self.no_button = LevitatingButton("НЕТ-НЕТ")

        self.button_layout.addWidget(self.yes_button)
        self.button_layout.addWidget(self.no_button)

        self.yes_button.clicked.connect(self.on_yes_clicked)
        self.no_button.clicked.connect(self.on_no_clicked)

    def position_sound_button(self):
        self.sound_button.move(self.width() - 70, 10)

    def position_gif_label(self):
        if hasattr(self, 'buttonContainer'):
            container_geometry = self.buttonContainer.geometry()
            gif_size = 150
            gif_x = container_geometry.x() + (container_geometry.width() - gif_size) // 2
            gif_y = container_geometry.y() + container_geometry.height() + 20
            self.gif_label.setGeometry(gif_x, gif_y, gif_size, gif_size)

    def loop_sound(self, status):
        if status == QMediaPlayer.EndOfMedia:
            self.player.setPosition(0)
            self.player.play()

    def toggle_sound(self):
        if self.sound_on:
            new_volume = min(self.player.volume() + 50, 100)
            self.player.setVolume(new_volume)
            self.sound_button.setText("🔇🔇")
        else:
            self.player.setVolume(100)
            self.sound_button.setText("облом(")

        self.sound_on = not self.sound_on

        effect = self.sound_button.graphicsEffect()
        if isinstance(effect, QGraphicsDropShadowEffect):
            color = QColor(255, 0, 255, 180) if self.sound_on else QColor(80, 80, 80, 100)
            effect.setColor(color)

        self.sound_click_count += 1
        if self.sound_click_count == 3:
            self.show_gif('zvuk.gif')
        elif self.sound_click_count > 3:
            self.hide_gif()
            if self.sound_click_count >= 5:
                self.sound_click_count = 0

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.position_sound_button()
        self.position_gif_label()

    def show_gif(self, gif_name='zvuk.gif'):
        try:
            self.hide_gif()

            movie = QMovie(gif_name)
            if movie.isValid():
                self.current_movie = movie
                self.gif_label.setMovie(movie)

                movie.setCacheMode(QMovie.CacheAll)
                movie.setSpeed(100)

                self.position_gif_label()
                self.gif_label.show()
                movie.start()

                self.gif_timer.start(6000)
        except Exception as e:
            print(f"Ошибка при загрузке GIF: {e}")

    def hide_gif(self):
        if self.gif_label.isVisible():
            self.gif_label.hide()

        if self.current_movie:
            self.current_movie.stop()
            self.current_movie = None

        if self.gif_timer.isActive():
            self.gif_timer.stop()

    def on_yes_clicked(self):
        try:
            self.stop_music()
            self.close_main_window()
            self.open_twomain_as_process()
        except Exception as e:
            print(f"Ошибка при открытии TwoMain.py: {e}")
            QMessageBox.warning(self, "Ошибка", f"Не удалось открыть TwoMain.py:\n{str(e)}")

    def stop_music(self):
        if self.player:
            self.player.stop()
            self.player.setMedia(QMediaContent())

    def close_main_window(self):
        self.close()

    def open_twomain_as_process(self):
        try:
            if not os.path.exists("TwoMain.py"):
                raise FileNotFoundError("Файл TwoMain.py не найден")

            if sys.platform == "win32":
                subprocess.Popen([sys.executable, "TwoMain.py"], creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                subprocess.Popen([sys.executable, "TwoMain.py"])
        except Exception as e:
            raise e

    def on_no_clicked(self):
        self.no_click_count += 1

        gif_names = ['sad1.gif', 'sad2.gif', 'lol1.gif']
        gif_index = min(self.no_click_count - 1, len(gif_names) - 1)

        if gif_index >= 0 and gif_index < len(gif_names):
            self.show_gif(gif_names[gif_index])

        parent_w = self.buttonContainer.width()
        parent_h = self.buttonContainer.height()
        btn_w = self.no_button.width()
        btn_h = self.no_button.height()

        if self.no_click_count in (1, 2):
            new_x = random.randint(0, parent_w - btn_w)
            new_y = random.randint(0, parent_h - btn_h)
            self.no_button.move(new_x, new_y)
        elif self.no_click_count == 3:
            self.no_button.hide()
        else:
            self.no_button.hide()

    def closeEvent(self, event):
        self.stop_music()
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainForm()
    window.showFullScreen()
    sys.exit(app.exec_())