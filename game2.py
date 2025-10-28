import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QGridLayout, QMessageBox, QFrame, QSpacerItem, QSizePolicy)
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

class QuestGame(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🏹 Bonso's Quest - Игра")
        self.setup_styles()
        self.score = 0
        self.treasures_found = 0
        self.total_treasures = 3
        self.empty_cells_found = 0
        self.max_empty_cells = 3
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
        self.title_label = AnimatedLabel("🏹 Bonso's Quest")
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
        game_frame.setFixedSize(600, 550)
        game_layout = QVBoxLayout(game_frame)
        game_layout.setAlignment(Qt.AlignCenter)
        game_layout.setContentsMargins(20, 20, 20, 20)
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.1);
            border: 2px solid rgba(255, 215, 0, 0.3);
            border-radius: 15px;
        """)
        info_frame.setFixedHeight(150)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(8)
        info_layout.setContentsMargins(20, 15, 20, 15)
        score_frame = QFrame()
        score_frame.setStyleSheet("background: transparent;")
        score_layout = QHBoxLayout(score_frame)
        score_layout.setContentsMargins(0, 0, 0, 0)
        score_layout.setAlignment(Qt.AlignCenter)
        self.score_label = QLabel("💰 Счет: 0")
        self.score_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.score_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.15);
            padding: 12px 25px;
            border-radius: 15px;
            border: 2px solid rgba(255, 215, 0, 0.4);
        """)
        self.score_label.setAlignment(Qt.AlignCenter)
        self.score_label.setFixedHeight(60)
        score_layout.addWidget(self.score_label)
        self.status_label = QLabel("🎮 Найди 3 сокровища! Ошибок: 0/3")
        self.status_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.status_label.setStyleSheet("""
            color: #90EE90; 
            background: transparent;
            padding: 5px;
        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(score_frame)
        info_layout.addWidget(self.status_label)
        self.grid_frame = QFrame()
        self.grid_frame.setStyleSheet("""
            background: rgba(255, 255, 255, 0.05);
            border: 2px solid rgba(255, 215, 0, 0.2);
            border-radius: 15px;
            padding: 15px;
        """)
        self.grid_layout = QGridLayout(self.grid_frame)
        self.grid_layout.setSpacing(10)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        game_layout.addWidget(info_frame)
        game_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        game_layout.addWidget(self.grid_frame)
        self.restart_btn = QPushButton("🔄 Новая игра")
        self.restart_btn.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.restart_btn.setStyleSheet(self.get_spin_button_style())
        self.restart_btn.clicked.connect(self.create_board)
        self.restart_btn.setFixedHeight(65)
        main_layout.addLayout(header_layout)
        main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.title_label)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(game_frame, alignment=Qt.AlignCenter)
        main_layout.addSpacerItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed))
        main_layout.addWidget(self.restart_btn)
        self.setLayout(main_layout)
        self.create_board()

    def setup_animations(self):
        self.title_animation = QPropertyAnimation(self.title_label, b"scale")
        self.title_animation.setDuration(2000)
        self.title_animation.setLoopCount(-1)
        self.title_animation.setKeyValueAt(0, 1.0)
        self.title_animation.setKeyValueAt(0.5, 1.05)
        self.title_animation.setKeyValueAt(1, 1.0)
        self.title_animation.setEasingCurve(QEasingCurve.InOutSine)
        self.title_animation.start()
        self.btn_glow_animation = QPropertyAnimation(self.restart_btn, b"scale")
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

    def get_tile_style(self, is_default=True):
        if is_default:
            return """
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #4a4a8a, stop:0.5 #5a5aaa, stop:1 #4a4a8a);
                    border: 3px solid #ffd700;
                    border-radius: 15px;
                    color: white;
                    font-size: 24px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5a5aaa, stop:0.5 #6a6aba, stop:1 #5a5aaa);
                    border: 3px solid #ffff00;
                }
            """
        else:
            return """
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #8a8aca, stop:0.5 #9a9ada, stop:1 #8a8aca);
                    border: 3px solid #ffff00;
                    border-radius: 15px;
                    color: white;
                    font-size: 24px;
                }
            """

    def create_board(self):
        self.score = 0
        self.treasures_found = 0
        self.empty_cells_found = 0
        self.score_label.setText("💰 Счет: 0")
        self.status_label.setText("🎮 Найди 3 сокровища! Ошибок: 0/3")
        self.status_label.setStyleSheet("""
            color: #90EE90; 
            background: transparent;
            padding: 5px;
        """)
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)
        treasures = random.sample(range(9), 3)
        for i in range(9):
            btn = QPushButton()
            btn.setFixedSize(100, 100)
            btn.setFont(QFont("Segoe UI", 24, QFont.Bold))
            if i in treasures:
                btn.clicked.connect(lambda checked, b=btn, idx=i: self.found_treasure(b, idx))
            else:
                btn.clicked.connect(lambda checked, b=btn, idx=i: self.found_empty(b, idx))
            btn.setStyleSheet(self.get_tile_style())
            self.grid_layout.addWidget(btn, i // 3, i % 3)

    def found_treasure(self, btn, idx):
        self.play_sound('win')
        btn.setText("💎")
        btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffd700, stop:0.5 #ffed4e, stop:1 #ffd700);
                border: 3px solid #ff6d00;
                border-radius: 15px;
                color: black;
                font-size: 24px;
            }
        """)
        btn.setEnabled(False)
        self.score += 100
        self.treasures_found += 1
        self.score_label.setText(f"💰 Счет: {self.score}")
        self.status_label.setText(
            f"🎯 Найдено сокровищ: {self.treasures_found}/{self.total_treasures} | Ошибок: {self.empty_cells_found}/{self.max_empty_cells}")
        if self.treasures_found == self.total_treasures:
            self.show_victory()

    def found_empty(self, btn, idx):
        self.play_sound('lose')
        btn.setText("💀")
        btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #757575, stop:0.5 #8a8a8a, stop:1 #757575);
                border: 3px solid #424242;
                border-radius: 15px;
                color: white;
                font-size: 24px;
            }
        """)
        btn.setEnabled(False)
        self.score = max(0, self.score - 25)
        self.empty_cells_found += 1
        self.score_label.setText(f"💰 Счет: {self.score}")
        self.status_label.setText(
            f"🎯 Найдено сокровищ: {self.treasures_found}/{self.total_treasures} | Ошибок: {self.empty_cells_found}/{self.max_empty_cells}")
        if self.empty_cells_found >= self.max_empty_cells:
            self.show_game_over()

    def show_victory(self):
        self.status_label.setText("🎉 Все сокровища найдены! Победа!")
        self.status_label.setStyleSheet("""
            color: #ffd700; 
            background: rgba(255, 215, 0, 0.1);
            padding: 8px 15px;
            border-radius: 10px;
            border: 1px solid rgba(255, 215, 0, 0.3);
            font-weight: bold;
        """)
        self.play_sound('donate')
        QTimer.singleShot(3000, self.create_board)

    def show_game_over(self):
        self.status_label.setText("💀 Игра окончена! Слишком много ошибок!")
        self.status_label.setStyleSheet("""
            color: #ff6b6b; 
            background: rgba(255, 107, 107, 0.1);
            padding: 8px 15px;
            border-radius: 10px;
            border: 1px solid rgba(255, 107, 107, 0.3);
            font-weight: bold;
        """)
        for i in range(self.grid_layout.count()):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.setEnabled(False)
        QTimer.singleShot(3000, self.create_board)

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
    game = QuestGame()
    game.showFullScreen()
    sys.exit(app.exec_())