
import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QProgressBar, QMessageBox, QFrame, QSpacerItem, QSizePolicy)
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


class MegaFortune(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("💰 MegaLoodah - Игра")
        self.setup_styles()
        self.jackpot = 10000
        self.player_money = 100
        self.setup_ui()
        self.setup_animations()
        self.setup_sounds()
        self.start_jackpot_timer()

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
        self.title_label = AnimatedLabel("💰 MegaLoodah")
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
        game_frame.setFixedSize(600, 500)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(30, 30, 30, 30)
        jackpot_frame = QFrame()
        jackpot_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        jackpot_frame.setFixedHeight(100)
        jackpot_layout = QVBoxLayout(jackpot_frame)
        jackpot_layout.setSpacing(8)
        jackpot_layout.setContentsMargins(20, 15, 20, 15)
        self.jackpot_label = QLabel(f"🎰 ДЖЕКПОТ: {self.jackpot:,} монет")
        self.jackpot_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.jackpot_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.15);
            padding: 12px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.4);
        """)
        self.jackpot_label.setAlignment(Qt.AlignCenter)
        jackpot_layout.addWidget(self.jackpot_label)
        balance_frame = QFrame()
        balance_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        balance_frame.setFixedHeight(80)
        balance_layout = QVBoxLayout(balance_frame)
        balance_layout.setSpacing(5)
        balance_layout.setContentsMargins(20, 10, 20, 10)
        self.money_label = QLabel(f"💰 Ваши деньги: {self.player_money} монет")
        self.money_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.money_label.setStyleSheet("""
            color: #90EE90; 
            background: transparent;
            padding: 8px 15px;
            border-radius: 10px;
        """)
        self.money_label.setAlignment(Qt.AlignCenter)
        balance_layout.addWidget(self.money_label)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(25)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(255, 255, 255, 0.1);
                border: 2px solid rgba(255, 215, 0, 0.3);
                border-radius: 12px;
                text-align: center;
                color: white;
                font-weight: bold;
                font-size: 12px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff6b6b, stop:0.5 #ffd93d, stop:1 #6bcf7f);
                border-radius: 10px;
            }
        """)
        bets_frame = QFrame()
        bets_frame.setStyleSheet("background: transparent;")
        bets_layout = QHBoxLayout(bets_frame)
        bets_layout.setSpacing(15)
        bets_layout.setContentsMargins(0, 0, 0, 0)
        self.small_btn = QPushButton("🎯 Маленькая\nставка (10)")
        self.small_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.small_btn.setStyleSheet(self.get_bet_button_style("#4caf50"))
        self.small_btn.clicked.connect(lambda: self.spin(10))
        self.small_btn.setFixedSize(140, 80)
        self.medium_btn = QPushButton("🎯 Средняя\nставка (50)")
        self.medium_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.medium_btn.setStyleSheet(self.get_bet_button_style("#2196f3"))
        self.medium_btn.clicked.connect(lambda: self.spin(50))
        self.medium_btn.setFixedSize(140, 80)
        self.big_btn = QPushButton("🎯 Большая\nставка (100)")
        self.big_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.big_btn.setStyleSheet(self.get_bet_button_style("#f44336"))
        self.big_btn.clicked.connect(lambda: self.spin(100))
        self.big_btn.setFixedSize(140, 80)
        bets_layout.addWidget(self.small_btn)
        bets_layout.addWidget(self.medium_btn)
        bets_layout.addWidget(self.big_btn)
        self.result_label = QLabel("🎮 Сделайте ставку!")
        self.result_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.result_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 15px 20px;
            border-radius: 12px;
            border: 1px solid rgba(144, 238, 144, 0.3);
        """)
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setFixedHeight(80)
        game_layout.addWidget(jackpot_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(balance_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.progress_bar)
        game_layout.addSpacerItem(QSpacerItem(20, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(bets_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.result_label)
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

    def get_bet_button_style(self, color):
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}, stop:0.5 {color}dd, stop:1 {color});
                color: white;
                border: 2px solid {color}bb;
                border-radius: 15px;
                font-weight: bold;
                font-size: 12px;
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

    def start_jackpot_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.increase_jackpot)
        self.timer.start(1000)

    def increase_jackpot(self):
        self.jackpot += random.randint(1, 10)
        self.jackpot_label.setText(f"🎰 ДЖЕКПОТ: {self.jackpot:,} монет")

    def spin(self, bet):
        self.play_sound('donate')
        if self.player_money < bet:
            self.result_label.setText("💸 Недостаточно денег для ставки!")
            self.result_label.setStyleSheet("""
                color: #ff6b6b; 
                background: rgba(255, 107, 107, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(255, 107, 107, 0.3);
                font-weight: bold;
            """)
            self.play_sound('lose')
            return
        self.player_money -= bet
        self.progress_bar.setValue(0)
        self.small_btn.setEnabled(False)
        self.medium_btn.setEnabled(False)
        self.big_btn.setEnabled(False)
        self.animation_timer = QTimer()
        self.animation_step = 0
        def update_animation():
            self.animation_step += 2
            self.progress_bar.setValue(self.animation_step)
            if self.animation_step >= 100:
                self.animation_timer.stop()
                self.calculate_result(bet)
                self.small_btn.setEnabled(True)
                self.medium_btn.setEnabled(True)
                self.big_btn.setEnabled(True)
        self.animation_timer.timeout.connect(update_animation)
        self.animation_timer.start(30)

    def calculate_result(self, bet):
        win_chance = random.random()
        if win_chance < 0.05:
            win_amount = self.jackpot
            self.jackpot = 10000
            self.result_label.setText(f"🎉 ДЖЕКПОТ! Вы выиграли {win_amount:,} монет! 🎉")
            self.result_label.setStyleSheet("""
                color: #ffd700; 
                background: rgba(255, 215, 0, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(255, 215, 0, 0.3);
                font-weight: bold;
            """)
            self.player_money += win_amount
            self.play_sound('win')
        elif win_chance < 0.3:
            win_amount = bet * random.randint(2, 5)
            self.player_money += win_amount
            self.result_label.setText(f"💰 Выигрыш! +{win_amount} монет")
            self.result_label.setStyleSheet("""
                color: #90EE90; 
                background: rgba(144, 238, 144, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(144, 238, 144, 0.3);
                font-weight: bold;
            """)
            self.play_sound('win')
        elif win_chance < 0.6:
            self.player_money += bet
            self.result_label.setText("➖ Ставка возвращена")
            self.result_label.setStyleSheet("""
                color: #a0a0ff; 
                background: rgba(160, 160, 255, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(160, 160, 255, 0.3);
                font-weight: bold;
            """)
            self.play_sound('donate')
        else:
            self.result_label.setText("❌ Ставка проиграна")
            self.result_label.setStyleSheet("""
                color: #ff6b6b; 
                background: rgba(255, 107, 107, 0.1);
                padding: 15px 20px;
                border-radius: 12px;
                border: 1px solid rgba(255, 107, 107, 0.3);
                font-weight: bold;
            """)
            self.play_sound('lose')
        self.money_label.setText(f"💰 Ваши деньги: {self.player_money} монет")

    def go_back(self):
        reply = QMessageBox.question(self, "Возврат в меню",
                                     "🚪 Вы уверены, что хотите вернуться в главное меню?\n\n"
                                     "Ваш текущий прогресс будет сохранен.",
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    game = MegaFortune()
    game.showFullScreen()
    sys.exit(app.exec_())