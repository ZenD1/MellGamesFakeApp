import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QMessageBox, QFrame, QSpacerItem, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QUrl
from PyQt5.QtGui import QFont, QPalette, QColor, QLinearGradient, QPainter
from PyQt5.QtCore import pyqtProperty, QRect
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
                painter.drawRoundedRect(self.rect().adjusted(width, width, -width, -width), 15, 15)

class SlotMachine(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("✨ Cosmic Spinner Deluxe - Игра")
        self.setup_styles()
        self.balance = 100000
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
                'lose': 'sounds/5deneg.mp3'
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
        except Exception as e:
            print(f"Ошибка загрузки звуков: {e}")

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
        self.title_label = AnimatedLabel("🌌 Cosmic Spinner Deluxe")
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
        game_frame.setFixedSize(500, 300)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(20, 20, 20, 20)
        self.reels_frame = QFrame()
        self.reels_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #2d2d5e, stop:0.5 #3d3d7e, stop:1 #2d2d5e);
            border: 4px solid #4a4a8a;
            border-radius: 20px;
        """)
        self.reels_frame.setFixedSize(460, 180)
        reels_layout = QHBoxLayout(self.reels_frame)
        reels_layout.setSpacing(15)
        reels_layout.setContentsMargins(20, 15, 20, 15)
        reels_layout.setAlignment(Qt.AlignCenter)
        self.reel_labels = []
        for i in range(3):
            reel = QLabel("⭐")
            reel.setFont(QFont("Segoe UI", 42, QFont.Bold))
            reel.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a4a8a, stop:0.5 #5a5aaa, stop:1 #4a4a8a);
                border: 3px solid #ffd700;
                border-radius: 15px;
                color: white;
            """)
            reel.setAlignment(Qt.AlignCenter)
            reel.setFixedSize(120, 140)
            reels_layout.addWidget(reel)
            self.reel_labels.append(reel)
        game_layout.addWidget(self.reels_frame)
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        info_frame.setFixedHeight(210)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(15)
        info_layout.setContentsMargins(25, 20, 25, 20)
        balance_frame = QFrame()
        balance_frame.setStyleSheet("background: transparent;")
        balance_layout = QHBoxLayout(balance_frame)
        balance_layout.setContentsMargins(0, 0, 0, 0)
        balance_layout.setAlignment(Qt.AlignCenter)
        self.balance_label = QLabel("💰 Баланс: 100,000 монет")
        self.balance_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.balance_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.15);
            padding: 12px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.4);
        """)
        self.balance_label.setAlignment(Qt.AlignCenter)
        self.balance_label.setFixedHeight(60)
        balance_layout.addWidget(self.balance_label)
        self.result_label = QLabel("🎮 Готов к игре!")
        self.result_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.result_label.setStyleSheet("""
            color: #90EE90; 
            background: rgba(144, 238, 144, 0.1);
            padding: 8px 15px;
            border-radius: 10px;
            border: 1px solid rgba(144, 238, 144, 0.3);
        """)
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setFixedHeight(45)
        info_layout.addWidget(balance_frame)
        info_layout.addWidget(self.result_label)
        self.spin_btn = QPushButton("🎯 Крутить барабаны - 5,000 монет")
        self.spin_btn.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.spin_btn.setStyleSheet(self.get_spin_button_style())
        self.spin_btn.clicked.connect(self.spin)
        self.spin_btn.setFixedHeight(70)
        main_layout.addLayout(header_layout)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.title_label)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(game_frame, alignment=Qt.AlignCenter)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(info_frame)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.spin_btn)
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
        self.btn_glow_animation = QPropertyAnimation(self.spin_btn, b"scale")
        self.btn_glow_animation.setDuration(1500)
        self.btn_glow_animation.setLoopCount(-1)
        self.btn_glow_animation.setKeyValueAt(0, 1.0)
        self.btn_glow_animation.setKeyValueAt(0.5, 1.02)
        self.btn_glow_animation.setKeyValueAt(1, 1.0)
        self.btn_glow_animation.start()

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
                border-radius: 35px;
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

    def spin(self):
        self.play_sound('donate')
        if self.balance < 5000:
            QMessageBox.warning(self, "Недостаточно средств", "💫 К сожалению, у вас недостаточно монет для игры!\n\nПопробуйте позже или проверьте свои бонусы.")
            return
        self.balance -= 5000
        self.update_balance_display()
        self.spin_btn.setEnabled(False)
        self.result_label.setText("🌀 Барабаны крутятся...")
        self.result_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.1);
            padding: 8px 15px;
            border-radius: 10px;
            border: 1px solid rgba(255, 215, 0, 0.3);
        """)
        symbols = ["🍒", "⭐", "🍋", "💎", "🔮", "🌙", "☄️", "🌕"]
        self.spin_animation(symbols)

    def spin_animation(self, symbols):
        self.animation_count = 0
        self.final_symbols = [random.choice(symbols) for _ in range(3)]
        self.reel_animations = []
        for i, reel_label in enumerate(self.reel_labels):
            anim = QPropertyAnimation(reel_label, b"scale")
            anim.setDuration(800 + i * 200)
            anim.setKeyValueAt(0, 1.0)
            anim.setKeyValueAt(0.3, 1.2)
            anim.setKeyValueAt(0.7, 1.2)
            anim.setKeyValueAt(1, 1.0)
            anim.setEasingCurve(QEasingCurve.OutBack)
            self.reel_animations.append(anim)

        def update_reels():
            for i, reel_label in enumerate(self.reel_labels):
                if self.animation_count < 25 + i * 8:
                    reel_label.setText(random.choice(symbols))
                    if self.animation_count % 3 == 0:
                        reel_label.setStyleSheet("""
                            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #6a6aaa, stop:0.5 #7a7aba, stop:1 #6a6aaa);
                            border: 3px solid #ffd700;
                            border-radius: 15px;
                            color: white;
                        """)
                else:
                    reel_label.setText(self.final_symbols[i])
                    if i == 2 and self.animation_count >= 40:
                        reel_label.setStyleSheet("""
                            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #8a8aca, stop:0.5 #9a9ada, stop:1 #8a8aca);
                            border: 3px solid #ffff00;
                            border-radius: 15px;
                            color: white;
                        """)
            self.animation_count += 1
            if self.animation_count in [10, 20, 30]:
                idx = (self.animation_count // 10) - 1
                if idx < len(self.reel_animations):
                    self.reel_animations[idx].start()
            if self.animation_count >= 45:
                self.timer.stop()
                self.check_win()
                self.spin_btn.setEnabled(True)
                for reel_label in self.reel_labels:
                    reel_label.setStyleSheet("""
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #4a4a8a, stop:0.5 #5a5aaa, stop:1 #4a4a8a);
                        border: 3px solid #ffd700;
                        border-radius: 15px;
                        color: white;
                    """)
        self.timer = QTimer()
        self.timer.timeout.connect(update_reels)
        self.timer.start(80)

    def check_win(self):
        a, b, c = self.final_symbols
        if a == b == c:
            win = 100000
            self.balance += win
            self.play_sound('win')
            self.show_win_animation("🎉 КОСМИЧЕСКИЙ ДЖЕКПОТ!", f"+{win} монет!", "#ffd700")
        elif a == b or b == c or a == c:
            win = 25000
            self.balance += win
            self.play_sound('win')
            self.show_win_animation("✨ Отличный результат!", f"+{win} монет!", "#ff6b6b")
        else:
            self.play_sound('lose')
            self.result_label.setText("💫 Удачи в следующей попытке!")
            self.result_label.setStyleSheet("""
                color: #a0a0ff; 
                background: rgba(160, 160, 255, 0.1);
                padding: 8px 15px;
                border-radius: 10px;
                border: 1px solid rgba(160, 160, 255, 0.3);
            """)
        self.update_balance_display()

    def show_win_animation(self, title, message, color):
        self.result_label.setText(f"{title}<br><b>{message}</b>")
        self.result_label.setStyleSheet(f"""
            color: {color}; 
            background: rgba{color.replace('#', '').ljust(6, '0')}, 0.1);
            padding: 8px 15px;
            border-radius: 10px;
            border: 1px solid rgba{color.replace('#', '').ljust(6, '0')}, 0.3);
            font-size: 16px; 
            font-weight: bold;
        """)
        win_animation = QPropertyAnimation(self.result_label, b"scale")
        win_animation.setDuration(1000)
        win_animation.setKeyValueAt(0, 1.0)
        win_animation.setKeyValueAt(0.3, 1.3)
        win_animation.setKeyValueAt(0.6, 1.3)
        win_animation.setKeyValueAt(1, 1.0)
        win_animation.setEasingCurve(QEasingCurve.OutElastic)
        win_animation.start()

    def update_balance_display(self):
        self.balance_label.setText(f"💰 Баланс: {self.balance:,} монет")

    def go_back(self):
        reply = QMessageBox.question(self, "Возврат в меню", "🚪 Вы уверены, что хотите вернуться в главное меню?\n\nВаш текущий прогресс будет сохранен.", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    game = SlotMachine()
    game.showFullScreen()
    sys.exit(app.exec_())