
import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QMessageBox, QFrame, QSpacerItem, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QUrl
from PyQt5.QtGui import QFont, QPalette, QColor, QLinearGradient, QPainter
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent

# Класс для создания анимированной метки с масштабированием
class AnimatedLabel(QLabel):
    def __init__(self, text=""):
        super().__init__(text)
        self._scale = 1.0

    def get_scale(self):
        return self._scale

    def set_scale(self, value):
        self._scale = value
        self.update()

    scale = pyqtProperty(float, get_scale, set_scale)

    def sizeHint(self):
        size = super().sizeHint()
        return size * self._scale

# Класс для создания рамки с эффектом свечения
class GlowingFrame(QFrame):
    def __init__(self):
        super().__init__()
        self._glow_intensity = 0

    def get_glow_intensity(self):
        return self._glow_intensity

    def set_glow_intensity(self, value):
        self._glow_intensity = value
        self.update()

    glow_intensity = pyqtProperty(float, get_glow_intensity, set_glow_intensity)

    # Отрисовка рамки с эффектом свечения
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QColor(255, 215, 0, 150))
        painter.setBrush(QColor(30, 30, 46, 200))
        painter.drawRoundedRect(self.rect(), 15, 15)
        if self._glow_intensity > 0:
            glow_color = QColor(255, 215, 0, int(100 * self._glow_intensity))
            painter.setPen(glow_color)
            for i in range(3):
                width = 3 + i * 2
                painter.setPen(QColor(255, 215, 0, int(80 * self._glow_intensity / (i + 1))))
                painter.drawRoundedRect(self.rect().adjusted(width, width, -width, -width),
                                        15, 15)

# Основной класс игры SpaceAdventure
class SpaceAdventure(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🚀 Moonstarburst XLXtreme - Игра")
        self.setup_styles()
        self.level = 1
        self.energy = 100
        self.setup_ui()
        self.setup_animations()
        self.setup_sounds()

    # Настройка звуковых эффектов для игры
    def setup_sounds(self):
        try:
            self.donate_player = QMediaPlayer()
            self.win_player = QMediaPlayer()
            self.lose_player = QMediaPlayer()
            self.donate_player.setVolume(70)
            self.win_player.setVolume(70)
            self.lose_player.setVolume(70)
            sound_files = {
                'donate': 'sounds/donate.mp3',
                'win': 'sounds/win.mp3',
                'lose': 'sounds/lose.mp3'
            }
            for name, file_path in sound_files.items():
                if os.path.exists(file_path):
                    url = QUrl.fromLocalFile(os.path.abspath(file_path))
                    media_content = QMediaContent(url)
                    if name == 'donate':
                        self.donate_player.setMedia(media_content)
                    elif name == 'win':
                        self.win_player.setMedia(media_content)
                    elif name == 'lose':
                        self.lose_player.setMedia(media_content)
                    print(f"✅ Звук {name} загружен: {file_path}")
                else:
                    print(f"❌ Файл не найден: {file_path}")
        except Exception as e:
            print(f"❌ Ошибка загрузки звуков: {e}")

    # Воспроизведение звука по типу
    def play_sound(self, sound_type):
        try:
            if sound_type == 'donate' and self.donate_player.media().isNull() == False:
                self.donate_player.play()
            elif sound_type == 'win' and self.win_player.media().isNull() == False:
                self.win_player.play()
            elif sound_type == 'lose' and self.lose_player.media().isNull() == False:
                self.lose_player.play()
        except Exception as e:
            print(f"Ошибка воспроизведения звука {sound_type}: {e}")

    # Установка стилей для основного окна
    def setup_styles(self):
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #0c0c1e, stop:0.3 #1a1a3e, stop:0.7 #2d2d5e, stop:1 #4a4a8a);
            color: white;
        """)

    # Настройка пользовательского интерфейса
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(40, 40, 40, 40)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        self.back_btn = QPushButton("◀︎ Назад в меню")
        self.back_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.back_btn.setStyleSheet(self.get_nav_button_style())
        self.back_btn.clicked.connect(self.go_back)
        self.back_btn.setFixedSize(150, 45)
        header_layout.addWidget(self.back_btn)
        header_layout.addStretch()
        self.title_label = AnimatedLabel("🚀 Moonstarburst XLXtreme")
        self.title_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.title_label.setStyleSheet("""
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #ff6b6b, stop:0.5 #ffd93d, stop:1 #6bcf7f);
            background: transparent;
            padding: 15px;
            margin: 10px;
        """)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedHeight(80)
        game_frame = GlowingFrame()
        game_frame.setFixedSize(600, 400)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(30, 30, 30, 30)
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        status_frame.setFixedHeight(100)
        status_layout = QVBoxLayout(status_frame)
        status_layout.setSpacing(8)
        status_layout.setContentsMargins(20, 15, 20, 15)
        self.status_label = QLabel(f"🌌 Уровень: {self.level} | ⚡ Энергия: {self.energy}%")
        self.status_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.status_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.1);
            padding: 10px 20px;
            border-radius: 12px;
            border: 1px solid rgba(255, 215, 0, 0.3);
        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        status_layout.addWidget(self.status_label)
        self.event_label = QLabel("🌠 Добро пожаловать в космическое приключение!")
        self.event_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.event_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 15px 20px;
            border-radius: 12px;
            border: 1px solid rgba(144, 238, 144, 0.3);
        """)
        self.event_label.setAlignment(Qt.AlignCenter)
        self.event_label.setWordWrap(True)
        self.event_label.setFixedHeight(100)
        buttons_frame = QFrame()
        buttons_frame.setStyleSheet("background: transparent;")
        buttons_layout = QHBoxLayout(buttons_frame)
        buttons_layout.setSpacing(20)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        self.explore_btn = QPushButton("🔭 Исследовать")
        self.explore_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.explore_btn.setStyleSheet(self.get_action_button_style("#4caf50"))
        self.explore_btn.clicked.connect(self.explore)
        self.explore_btn.setFixedSize(160, 70)
        self.mine_btn = QPushButton("⛏️ Добывать")
        self.mine_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.mine_btn.setStyleSheet(self.get_action_button_style("#ff9800"))
        self.mine_btn.clicked.connect(self.mine)
        self.mine_btn.setFixedSize(160, 70)
        self.rest_btn = QPushButton("💤 Отдыхать")
        self.rest_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.rest_btn.setStyleSheet(self.get_action_button_style("#2196f3"))
        self.rest_btn.clicked.connect(self.rest)
        self.rest_btn.setFixedSize(160, 70)
        buttons_layout.addWidget(self.explore_btn)
        buttons_layout.addWidget(self.mine_btn)
        buttons_layout.addWidget(self.rest_btn)
        game_layout.addWidget(status_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.event_label)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(buttons_frame)
        main_layout.addLayout(header_layout)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.title_label)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(game_frame, alignment=Qt.AlignCenter)
        self.setLayout(main_layout)

    # Настройка анимаций для интерфейса
    def setup_animations(self):
        self.title_animation = QPropertyAnimation(self.title_label, b"scale")
        self.title_animation.setDuration(2000)
        self.title_animation.setLoopCount(-1)
        self.title_animation.setKeyValueAt(0, 1.0)
        self.title_animation.setKeyValueAt(0.5, 1.05)
        self.title_animation.setKeyValueAt(1, 1.0)
        self.title_animation.setEasingCurve(QEasingCurve.InOutSine)
        self.title_animation.start()

    # Стиль для навигационных кнопок
    def get_nav_button_style(self):
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6b6b8a, stop:1 #4a4a6a);
                color: white;
                border: 2px solid #7a7aaa;
                border-radius: 22px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7a7aaa, stop:1 #5a5a8a);
                border: 2px solid #8a8aba;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a4a6a, stop:1 #3a3a5a);
            }
        """

    # Стиль для кнопок действий
    def get_action_button_style(self, color):
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}, stop:0.5 {color}dd, stop:1 {color});
                color: white;
                border: 2px solid {color}bb;
                border-radius: 20px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}dd, stop:0.5 {color}ee, stop:1 {color}dd);
                border: 2px solid {color}ff;
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:1, x2:0, y2:0,
                    stop:0 {color}, stop:0.5 {color}dd, stop:1 {color});
            }}
            QPushButton:disabled {{
                background: #666666;
                color: #999999;
                border: 2px solid #888888;
            }}
        """

    # Действие исследования - основная игровая механика
    def explore(self):
        self.play_sound('donate')
        if self.energy < 20:
            self.show_warning("Недостаточно энергии!")
            return
        self.energy -= 20
        events = [
            "🌍 Вы обнаружили новую планету! Уровень повышен.",
            "💎 Найдены редкие космические кристаллы!",
            "🏴‍☠️ Космические пираты! Потеря энергии.",
            "🕳️ Открыта черная дыра... Уровень сброшен.",
            "✨ Обнаружена нейтронная звезда! Уровень повышен.",
            "🛸 Встретили дружелюбных инопланетян! Энергия восстановлена."
        ]
        event = random.choice(events)
        if "планету" in event or "звезду" in event:
            self.level += 1
            self.play_sound('win')
        elif "пираты" in event:
            self.energy = max(0, self.energy - 30)
            self.play_sound('lose')
        elif "черная дыра" in event:
            self.level = max(1, self.level - 1)
            self.play_sound('lose')
        elif "инопланетян" in event:
            self.energy = min(100, self.energy + 25)
            self.play_sound('win')
        self.update_display(event)

    # Действие добычи ресурсов
    def mine(self):
        self.play_sound('donate')
        if self.energy < 15:
            self.show_warning("Недостаточно энергии!")
            return
        self.energy -= 15
        resources = random.randint(1, 5)
        level_up = resources // 3
        self.level += level_up
        if level_up > 0:
            self.play_sound('win')
        else:
            self.play_sound('lose')
        self.update_display(f"⛏️ Добыто {resources} единиц космических ресурсов!" +
                            (f" Уровень повышен на {level_up}!" if level_up > 0 else ""))

    # Действие отдыха для восстановления энергии
    def rest(self):
        self.play_sound('donate')
        self.energy = min(100, self.energy + 30)
        self.update_display("💤 Экипаж отдохнул. Энергия восстановлена.")

    # Обновление отображения игрового состояния
    def update_display(self, event):
        self.status_label.setText(f"🌌 Уровень: {self.level} | ⚡ Энергия: {self.energy}%")
        self.event_label.setText(event)
        if self.level >= 10:
            victory_text = "🎉 Поздравляем! Вы достигли максимального уровня космического исследователя!"
            self.event_label.setText(victory_text)
            self.event_label.setStyleSheet("""
                color: #ffd700; 
                background: rgba(255, 215, 0, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(255, 215, 0, 0.3);
                font-weight: bold;
            """)
            self.play_sound('win')

    # Показать предупреждение
    def show_warning(self, message):
        self.event_label.setText(f"⚠️ {message}")
        self.event_label.setStyleSheet("""
            color: #ff6b6b; 
            background: rgba(255, 107, 107, 0.1);
            padding: 15px 20px;
            border-radius: 12px;
            border: 1px solid rgba(255, 107, 107, 0.3);
            font-weight: bold;
        """)
        self.play_sound('lose')

    # Возврат в главное меню
    def go_back(self):
        reply = QMessageBox.question(self, "Возврат в меню",
                                     "🚪 Вы уверены, что хотите вернуться в главное меню?\n\n"
                                     "Ваш текущий прогресс будет сохранен.",
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()

# Запуск приложения
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    game = SpaceAdventure()
    game.showFullScreen()
    sys.exit(app.exec_())