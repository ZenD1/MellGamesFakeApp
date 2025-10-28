
import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QMessageBox, QGridLayout, QFrame, QSpacerItem, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QUrl
from PyQt5.QtGui import QFont, QPalette, QColor, QLinearGradient, QPainter
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent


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


class MusicMania(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎵 Sweet bombockal - Игра")
        self.setup_styles()
        self.score = 0
        self.combo = 0
        self.setup_ui()
        self.setup_animations()
        self.setup_sounds()
        self.create_sequence()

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

    def setup_styles(self):
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #0c0c1e, stop:0.3 #1a1a3e, stop:0.7 #2d2d5e, stop:1 #4a4a8a);
            color: white;
        """)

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
        self.title_label = AnimatedLabel("🎵 Sweet bombockal")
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
        game_frame.setFixedSize(600, 690)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(30, 30, 30, 80)
        score_frame = QFrame()
        score_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        score_frame.setFixedHeight(100)
        score_layout = QVBoxLayout(score_frame)
        score_layout.setSpacing(8)
        score_layout.setContentsMargins(20, 15, 20, 15)
        self.score_label = QLabel("🎯 Очки: 0 | 🎵 Комбо: 0 | 🎮 Уровень: 1")
        self.score_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.score_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.15);
            padding: 12px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.4);
        """)
        self.score_label.setAlignment(Qt.AlignCenter)
        score_layout.addWidget(self.score_label)
        buttons_frame = QFrame()
        buttons_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid rgba(255, 215, 0, 0.2);
            border-radius: 15px;
            padding: 20px;
        """)
        buttons_layout = QGridLayout(buttons_frame)
        buttons_layout.setSpacing(15)
        buttons_layout.setContentsMargins(10, 10, 10, 10)
        self.buttons = []
        colors = ["#f44336", "#4caf50", "#2196f3", "#ff9800"]
        notes = ["♪", "♫", "🎵", "🎶"]
        for i in range(4):
            btn = QPushButton(notes[i])
            btn.setFixedSize(120, 120)
            btn.setFont(QFont("Segoe UI", 32, QFont.Bold))
            btn.setStyleSheet(self.get_music_button_style(colors[i]))
            btn.clicked.connect(lambda checked, idx=i: self.button_clicked(idx))
            self.buttons.append(btn)
            buttons_layout.addWidget(btn, i // 2, i % 2)
        self.message_label = QLabel("🎮 Запомните последовательность и повторите!")
        self.message_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.message_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(144, 238, 144, 0.3);
        """)
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        self.message_label.setFixedHeight(100)
        control_frame = QFrame()
        control_frame.setStyleSheet("background: transparent;")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setSpacing(20)
        control_layout.setContentsMargins(0, 0, 0, 0)
        self.start_btn = QPushButton("🎮 Начать игру")
        self.start_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.start_btn.setStyleSheet(self.get_action_button_style("#00e676"))
        self.start_btn.clicked.connect(self.start_game)
        self.start_btn.setFixedSize(180, 60)
        self.restart_btn = QPushButton("🔄 Заново")
        self.restart_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.restart_btn.setStyleSheet(self.get_action_button_style("#ff9800"))
        self.restart_btn.clicked.connect(self.restart_game)
        self.restart_btn.setFixedSize(180, 60)
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.restart_btn)
        game_layout.addWidget(score_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(buttons_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.message_label)
        game_layout.addSpacerItem(QSpacerItem(20, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(control_frame)
        main_layout.addLayout(header_layout)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.title_label)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(game_frame, alignment=Qt.AlignCenter)
        self.setLayout(main_layout)
        self.disable_buttons()

    def setup_animations(self):
        self.title_animation = QPropertyAnimation(self.title_label, b"scale")
        self.title_animation.setDuration(2000)
        self.title_animation.setLoopCount(-1)
        self.title_animation.setKeyValueAt(0, 1.0)
        self.title_animation.setKeyValueAt(0.5, 1.05)
        self.title_animation.setKeyValueAt(1, 1.0)
        self.title_animation.setEasingCurve(QEasingCurve.InOutSine)
        self.title_animation.start()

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

    def get_music_button_style(self, color):
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}, stop:0.5 {color}dd, stop:1 {color});
                color: white;
                border: 3px solid {color}bb;
                border-radius: 25px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}dd, stop:0.5 {color}ee, stop:1 {color}dd);
                border: 3px solid {color}ff;
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:1, x2:0, y2:0,
                    stop:0 {color}, stop:0.5 {color}dd, stop:1 {color});
            }}
            QPushButton:disabled {{
                background: #666666;
                color: #999999;
                border: 3px solid #888888;
            }}
        """

    def create_sequence(self):
        self.sequence = [random.randint(0, 3) for _ in range(3)]
        self.player_sequence = []
        self.level = 1

    def start_game(self):
        self.play_sound('donate')
        self.create_sequence()
        self.score = 0
        self.combo = 0
        self.update_display()
        self.message_label.setText("🎮 Смотрите внимательно на последовательность...")
        self.message_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.3);
            font-weight: bold;
        """)
        self.play_sequence()

    def play_sequence(self):
        self.disable_buttons()
        self.message_label.setText("🎵 Запомните последовательность...")
        for i, note in enumerate(self.sequence):
            QTimer.singleShot(1000 * (i + 1), lambda n=note: self.highlight_button(n))
        QTimer.singleShot(1000 * (len(self.sequence) + 1), self.enable_buttons)
        QTimer.singleShot(1000 * (len(self.sequence) + 1),
                          lambda: self.message_label.setText("🎯 Ваша очередь! Повторите последовательность."))
        QTimer.singleShot(1000 * (len(self.sequence) + 1),
                          lambda: self.message_label.setStyleSheet("""
                              color: #90EE90; 
                              background: rgba(144, 238, 144, 0.1);
                              padding: 20px 25px;
                              border-radius: 15px;
                              border: 2px solid rgba(144, 238, 144, 0.3);
                              font-weight: bold;
                          """))

    def highlight_button(self, button_index):
        original_style = self.buttons[button_index].styleSheet()
        self.buttons[button_index].setStyleSheet(
            original_style.replace("border: 3px solid", "border: 5px solid #ffd700;"))
        self.play_sound('donate')
        QTimer.singleShot(500, lambda: self.buttons[button_index].setStyleSheet(original_style))

    def button_clicked(self, button_index):
        if not self.buttons[button_index].isEnabled():
            return
        self.player_sequence.append(button_index)
        self.highlight_button(button_index)
        if self.player_sequence[-1] != self.sequence[len(self.player_sequence) - 1]:
            self.message_label.setText("❌ Неправильно! Игра окончена.")
            self.message_label.setStyleSheet("""
                color: #ff6b6b; 
                background: rgba(255, 107, 107, 0.1);
                padding: 20px 25px;
                border-radius: 15px;
                border: 2px solid rgba(255, 107, 107, 0.3);
                font-weight: bold;
            """)
            self.play_sound('lose')
            self.disable_buttons()
            return
        self.play_sound('win')
        if len(self.player_sequence) == len(self.sequence):
            self.level_complete()

    def level_complete(self):
        self.combo += 1
        self.score += self.level * 10 * self.combo
        self.level += 1
        self.sequence.append(random.randint(0, 3))
        self.player_sequence = []
        self.update_display()
        self.message_label.setText(f"🎉 Уровень {self.level - 1} пройден! Следующий уровень...")
        self.message_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.3);
            font-weight: bold;
        """)
        self.play_sound('win')
        QTimer.singleShot(2000, self.play_sequence)

    def update_display(self):
        self.score_label.setText(f"🎯 Очки: {self.score} | 🎵 Комбо: x{self.combo} | 🎮 Уровень: {self.level}")

    def enable_buttons(self):
        for btn in self.buttons:
            btn.setEnabled(True)

    def disable_buttons(self):
        for btn in self.buttons:
            btn.setEnabled(False)

    def restart_game(self):
        self.play_sound('donate')
        self.create_sequence()
        self.score = 0
        self.combo = 0
        self.update_display()
        self.message_label.setText("🎮 Готовы начать? Нажмите 'Начать игру'")
        self.message_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(144, 238, 144, 0.3);
            font-weight: bold;
        """)
        self.disable_buttons()

    def go_back(self):
        reply = QMessageBox.question(self, "Возврат в меню",
                                     "🚪 Вы уверены, что хотите вернуться в главное меню?\n\n"
                                     "Ваш текущий прогресс будет потерян.",
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    game = MusicMania()
    game.showFullScreen()
    sys.exit(app.exec_())