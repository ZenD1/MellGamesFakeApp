
import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QMessageBox, QFrame, QSpacerItem, QSizePolicy)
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


class WildWestDuel(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🤠 Live 1 or Alive 2 - Игра")
        self.setup_styles()
        self.player_health = 100
        self.enemy_health = 100
        self.setup_ui()
        self.setup_animations()
        self.setup_sounds()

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
        self.title_label = AnimatedLabel("🤠 Live 1 or Alive 2")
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
        game_frame.setFixedSize(700, 500)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(30, 30, 30, 30)
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        status_frame.setFixedHeight(120)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setSpacing(20)
        status_layout.setContentsMargins(20, 15, 20, 15)
        player_frame = QFrame()
        player_frame.setStyleSheet("background: transparent;")
        player_layout = QVBoxLayout(player_frame)
        player_layout.setSpacing(5)
        player_layout.setContentsMargins(0, 0, 0, 0)
        self.player_status = QLabel("🎮 Игрок: 100 HP")
        self.player_status.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.player_status.setStyleSheet("""
            color: #4caf50; 
            background: rgba(76, 175, 80, 0.15);
            padding: 12px 20px;
            border-radius: 12px;
            border: 2px solid rgba(76, 175, 80, 0.4);
        """)
        self.player_status.setAlignment(Qt.AlignCenter)
        player_layout.addWidget(self.player_status)
        vs_label = QLabel("⚔️")
        vs_label.setFont(QFont("Segoe UI", 32))
        vs_label.setStyleSheet("background: transparent;")
        vs_label.setAlignment(Qt.AlignCenter)
        enemy_frame = QFrame()
        enemy_frame.setStyleSheet("background: transparent;")
        enemy_layout = QVBoxLayout(enemy_frame)
        enemy_layout.setSpacing(5)
        enemy_layout.setContentsMargins(0, 0, 0, 0)
        self.enemy_status = QLabel("🤠 Противник: 100 HP")
        self.enemy_status.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.enemy_status.setStyleSheet("""
            color: #f44336; 
            background: rgba(244, 67, 54, 0.15);
            padding: 12px 20px;
            border-radius: 12px;
            border: 2px solid rgba(244, 67, 54, 0.4);
        """)
        self.enemy_status.setAlignment(Qt.AlignCenter)
        enemy_layout.addWidget(self.enemy_status)
        status_layout.addWidget(player_frame)
        status_layout.addWidget(vs_label)
        status_layout.addWidget(enemy_frame)
        actions_frame = QFrame()
        actions_frame.setStyleSheet("background: transparent;")
        actions_layout = QVBoxLayout(actions_frame)
        actions_layout.setSpacing(10)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_label = QLabel("🎯 Выберите действие:")
        actions_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        actions_label.setStyleSheet("color: #ffd700; background: transparent;")
        actions_label.setAlignment(Qt.AlignCenter)
        buttons_frame = QFrame()
        buttons_frame.setStyleSheet("background: transparent;")
        buttons_layout = QHBoxLayout(buttons_frame)
        buttons_layout.setSpacing(15)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        self.shoot_btn = QPushButton("🔫 Выстрел")
        self.shoot_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.shoot_btn.setStyleSheet(self.get_action_button_style("#f44336"))
        self.shoot_btn.clicked.connect(lambda: self.player_action("shoot"))
        self.shoot_btn.setFixedSize(150, 70)
        self.aim_btn = QPushButton("🎯 Прицелиться")
        self.aim_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.aim_btn.setStyleSheet(self.get_action_button_style("#2196f3"))
        self.aim_btn.clicked.connect(lambda: self.player_action("aim"))
        self.aim_btn.setFixedSize(150, 70)
        self.reload_btn = QPushButton("🔃 Перезарядка")
        self.reload_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.reload_btn.setStyleSheet(self.get_action_button_style("#4caf50"))
        self.reload_btn.clicked.connect(lambda: self.player_action("reload"))
        self.reload_btn.setFixedSize(150, 70)
        buttons_layout.addWidget(self.shoot_btn)
        buttons_layout.addWidget(self.aim_btn)
        buttons_layout.addWidget(self.reload_btn)
        actions_layout.addWidget(actions_label)
        actions_layout.addWidget(buttons_frame)
        self.log_label = QLabel("🤠 Дуэль начинается! Сделайте ход...")
        self.log_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.log_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(144, 238, 144, 0.3);
        """)
        self.log_label.setAlignment(Qt.AlignCenter)
        self.log_label.setWordWrap(True)
        self.log_label.setFixedHeight(120)
        self.restart_btn = QPushButton("🔄 Новая дуэль")
        self.restart_btn.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.restart_btn.setStyleSheet(self.get_spin_button_style())
        self.restart_btn.clicked.connect(self.restart_game)
        self.restart_btn.setFixedHeight(65)
        game_layout.addWidget(status_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(actions_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.log_label)
        game_layout.addSpacerItem(QSpacerItem(20, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.restart_btn)
        main_layout.addLayout(header_layout)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.title_label)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(game_frame, alignment=Qt.AlignCenter)
        self.setLayout(main_layout)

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

    def get_spin_button_style(self):
        return """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff6b6b, stop:0.3 #ff8e53, stop:0.6 #ffd93d, stop:1 #6bcf7f);
                color: #1a1a2e;
                border: 3px solid #ffd700;
                border-radius: 30px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff8e8e, stop:0.3 #ffa573, stop:0.6 #ffe35d, stop:1 #8bdf9f);
                border: 3px solid #fff8dc;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:1, x2:0, y2:0,
                    stop:0 #ff6b6b, stop:0.3 #ff8e53, stop:0.6 #ffd93d, stop:1 #6bcf7f);
            }
            QPushButton:disabled {
                background: #666666;
                color: #999999;
                border: 3px solid #888888;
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

    def player_action(self, action):
        self.play_sound('donate')
        if self.player_health <= 0 or self.enemy_health <= 0:
            return
        self.shoot_btn.setEnabled(False)
        self.aim_btn.setEnabled(False)
        self.reload_btn.setEnabled(False)
        player_damage = 0
        if action == "shoot":
            player_damage = random.randint(15, 30)
            self.log_label.setText(f"🔫 Вы стреляете! Урон: {player_damage}")
            self.play_sound('win')
        elif action == "aim":
            player_damage = random.randint(25, 40)
            self.log_label.setText(f"🎯 Вы прицелились и выстрелили! Урон: {player_damage}")
            self.play_sound('win')
        elif action == "reload":
            heal = random.randint(10, 20)
            self.player_health = min(100, self.player_health + heal)
            self.log_label.setText(f"🔃 Перезарядка! +{heal} HP")
            self.play_sound('donate')
        if player_damage > 0:
            self.enemy_health = max(0, self.enemy_health - player_damage)
        self.update_status()
        if self.enemy_health <= 0:
            self.log_label.setText("🎉 Вы победили в дуэли! 🎉")
            self.log_label.setStyleSheet("""
                color: #ffd700; 
                background: rgba(255, 215, 0, 0.1);
                padding: 20px 25px;
                border-radius: 15px;
                border: 2px solid rgba(255, 215, 0, 0.3);
                font-weight: bold;
            """)
            self.play_sound('win')
            self.shoot_btn.setEnabled(True)
            self.aim_btn.setEnabled(True)
            self.reload_btn.setEnabled(True)
            return
        QTimer.singleShot(1500, self.enemy_turn)

    def enemy_turn(self):
        if self.enemy_health <= 0:
            self.shoot_btn.setEnabled(True)
            self.aim_btn.setEnabled(True)
            self.reload_btn.setEnabled(True)
            return
        enemy_actions = ["shoot", "shoot", "aim", "reload"]
        enemy_action = random.choice(enemy_actions)
        enemy_damage = 0
        if enemy_action == "shoot":
            enemy_damage = random.randint(10, 25)
            self.log_label.setText(f"{self.log_label.text()}\n🤠 Противник стреляет! Урон: {enemy_damage}")
            self.play_sound('lose')
        elif enemy_action == "aim":
            enemy_damage = random.randint(20, 35)
            self.log_label.setText(f"{self.log_label.text()}\n🎯 Противник прицелился! Урон: {enemy_damage}")
            self.play_sound('lose')
        elif enemy_action == "reload":
            heal = random.randint(5, 15)
            self.enemy_health = min(100, self.enemy_health + heal)
            self.log_label.setText(f"{self.log_label.text()}\n🔃 Противник перезаряжается! +{heal} HP")
            self.play_sound('donate')
        if enemy_damage > 0:
            self.player_health = max(0, self.player_health - enemy_damage)
        self.update_status()
        if self.player_health <= 0:
            self.log_label.setText(f"{self.log_label.text()}\n💀 Вы проиграли дуэль...")
            self.log_label.setStyleSheet("""
                color: #ff6b6b; 
                background: rgba(255, 107, 107, 0.1);
                padding: 20px 25px;
                border-radius: 15px;
                border: 2px solid rgba(255, 107, 107, 0.3);
                font-weight: bold;
            """)
            self.play_sound('lose')
        self.shoot_btn.setEnabled(True)
        self.aim_btn.setEnabled(True)
        self.reload_btn.setEnabled(True)

    def update_status(self):
        self.player_status.setText(f"🎮 Игрок: {self.player_health} HP")
        self.enemy_status.setText(f"🤠 Противник: {self.enemy_health} HP")

    def restart_game(self):
        self.play_sound('donate')
        self.player_health = 100
        self.enemy_health = 100
        self.update_status()
        self.log_label.setText("🤠 Новая дуэль начинается! Сделайте ход...")
        self.log_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 20px 25px;
            border-radius: 15px;
            border: 2px solid rgba(144, 238, 144, 0.3);
            font-weight: bold;
        """)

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
    game = WildWestDuel()
    game.showFullScreen()
    sys.exit(app.exec_())