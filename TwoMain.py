import sys
import random
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QScrollArea, QLabel, QPushButton, QFrame,
                             QGridLayout, QSizePolicy, QGraphicsOpacityEffect,
                             QLineEdit, QProgressBar)
from PyQt5.QtCore import (Qt, QSize, QTimer, pyqtSignal, QPropertyAnimation,
                          QEasingCurve, QSequentialAnimationGroup, QParallelAnimationGroup)
from PyQt5.QtGui import QFont, QPixmap, QIcon, QPainter, QLinearGradient, QColor, QPainterPath, QPen
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtCore import QUrl



class GameDetailWindow(QWidget):
    stop_all_sounds_requested = pyqtSignal()

    def __init__(self, game_data, casino_page=None):
        super().__init__()
        self.game_data = game_data
        self.media_player = QMediaPlayer()
        self.casino_page = casino_page
        self.setWindowTitle(f"{game_data['title']}")
        self.setFixedSize(1000, 700)
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #2a1a4a, stop:0.5 #36215e, stop:1 #4a2a8a);
        """)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)

        title_layout = QHBoxLayout()
        back_btn = QPushButton("← Назад")
        back_btn.setFixedSize(100, 40)
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet("""
            QPushButton {
                background: rgba(180, 130, 255, 0.3);
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: 2px solid rgba(180, 130, 255, 0.6);
                border-radius: 20px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background: rgba(180, 130, 255, 0.5);
                border: 2px solid rgba(180, 130, 255, 0.8);
            }
        """)
        back_btn.clicked.connect(self.close_with_sound_stop)

        title_label = QLabel(self.game_data['title'])
        title_label.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 32px;
                font-weight: bold;
                font-family: 'Arial';
            }
        """)

        title_layout.addWidget(back_btn)
        title_layout.addStretch()
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        title_layout.addWidget(back_btn)

        layout.addLayout(title_layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(30)

        left_widget = QWidget()
        left_widget.setFixedWidth(400)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setSpacing(20)

        image_frame = QFrame()
        image_frame.setFixedSize(380, 300)
        image_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a3a6a, stop:1 #3a2a5a);
                border-radius: 15px;
                border: 3px solid #6a5a8a;
            }
        """)

        image_layout = QVBoxLayout(image_frame)
        game_image = QLabel()
        game_image.setFixedSize(374, 294)
        game_image.setAlignment(Qt.AlignCenter)
        game_image.setStyleSheet("""
            QLabel {
                background: transparent;
                border: none;
                border-radius: 12px;
            }
        """)

        if os.path.exists(self.game_data['image_path']):
            pixmap = QPixmap(self.game_data['image_path'])
            scaled_pixmap = pixmap.scaled(374, 294, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            game_image.setPixmap(scaled_pixmap)
        else:
            game_image.setText("🎰\nИГРА")
            game_image.setStyleSheet("""
                QLabel {
                    color: #ffd700;
                    font-size: 48px;
                    font-weight: bold;
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 12px;
                }
            """)

        image_layout.addWidget(game_image)
        left_layout.addWidget(image_frame)

        stats_frame = QFrame()
        stats_frame.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 15px;
            }
        """)

        stats_layout = QVBoxLayout(stats_frame)
        stats_layout.setSpacing(10)

        stats_title = QLabel("📊 Статистика игры")
        stats_title.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        stats_layout.addWidget(stats_title)

        rtp_layout = QHBoxLayout()
        rtp_label = QLabel("RTP:")
        rtp_label.setStyleSheet("color: #e8d8ff; font-size: 14px;")
        rtp_value = QLabel(f"{self.game_data.get('rtp', '96.5%')}")
        rtp_value.setStyleSheet("color: #90EE90; font-size: 14px; font-weight: bold;")
        rtp_layout.addWidget(rtp_label)
        rtp_layout.addStretch()
        rtp_layout.addWidget(rtp_value)
        stats_layout.addLayout(rtp_layout)

        vol_layout = QHBoxLayout()
        vol_label = QLabel("Волатильность:")
        vol_label.setStyleSheet("color: #e8d8ff; font-size: 14px;")
        vol_value = QLabel(self.game_data.get('volatility', 'Средняя'))
        vol_value.setStyleSheet("color: #FFA500; font-size: 14px; font-weight: bold;")
        vol_layout.addWidget(vol_label)
        vol_layout.addStretch()
        vol_layout.addWidget(vol_value)
        stats_layout.addLayout(vol_layout)

        win_layout = QHBoxLayout()
        win_label = QLabel("Макс. выигрыш:")
        win_label.setStyleSheet("color: #e8d8ff; font-size: 14px;")
        win_value = QLabel(self.game_data.get('max_win', 'x5000'))
        win_value.setStyleSheet("color: #FFD700; font-size: 14px; font-weight: bold;")
        win_layout.addWidget(win_label)
        win_layout.addStretch()
        win_layout.addWidget(win_value)
        stats_layout.addLayout(win_layout)

        left_layout.addWidget(stats_frame)
        left_layout.addStretch()

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(25)

        desc_frame = QFrame()
        desc_frame.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 20px;
            }
        """)

        desc_layout = QVBoxLayout(desc_frame)
        desc_title = QLabel("📖 Описание игры")
        desc_title.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        desc_layout.addWidget(desc_title)

        description = QLabel(self.game_data.get('description',
                                                'Захватывающая игра с уникальной механикой и потрясающей графикой. Погрузитесь в мир азарта и больших выигрышей!'))
        description.setStyleSheet("""
            QLabel {
                color: #e8d8ff;
                font-size: 14px;
                line-height: 1.5;
            }
        """)
        description.setWordWrap(True)
        description.setFixedHeight(150)
        desc_layout.addWidget(description)

        right_layout.addWidget(desc_frame)

        features_frame = QFrame()
        features_frame.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 20px;
            }
        """)

        features_layout = QVBoxLayout(features_frame)
        features_title = QLabel("⭐ Особенности")
        features_title.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        features_layout.addWidget(features_title)

        features = self.game_data.get('features', [
            "🎯 Высокий RTP",
            "🎁 Бонусные раунды",
            "⚡ Быстрые спины",
            "💰 Прогрессивный джекпот"
        ])

        for feature in features:
            feature_label = QLabel(f"• {feature}")
            feature_label.setStyleSheet("color: #e8d8ff; font-size: 14px; margin: 5px 0;")
            features_layout.addWidget(feature_label)

        right_layout.addWidget(features_frame)

        play_btn = QPushButton("🎮 ИГРАТЬ СЕЙЧАС")
        play_btn.setFixedHeight(60)
        play_btn.setCursor(Qt.PointingHandCursor)
        play_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffd700, stop:1 #ffed4a);
                color: #2a1a4a;
                font-size: 18px;
                font-weight: bold;
                border: none;
                border-radius: 30px;
                padding: 15px 30px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffed4a, stop:1 #fff8dc);
                transform: scale(1.05);
            }
        """)
        play_btn.clicked.connect(self.launch_game_with_sound)

        right_layout.addWidget(play_btn)
        right_layout.addStretch()

        content_layout.addWidget(left_widget)
        content_layout.addWidget(right_widget)
        layout.addLayout(content_layout)

    def close_with_sound_stop(self):
        self.stop_all_sounds()
        self.close()

    def stop_all_sounds(self):
        try:
            if self.media_player.state() == QMediaPlayer.PlayingState:
                self.media_player.stop()

            if self.casino_page and hasattr(self.casino_page, 'stop_all_game_sounds'):
                self.casino_page.stop_all_game_sounds()
        except Exception as e:
            print(f"Ошибка при остановке звука: {e}")

    def play_donate_sound(self):
        try:
            sound_path = "sounds/donate.mp3"
            if os.path.exists(sound_path):
                url = QUrl.fromLocalFile(os.path.abspath(sound_path))
                content = QMediaContent(url)
                self.media_player.setMedia(content)
                self.media_player.play()
            else:
                print(f"Звуковой файл доната не найден: {sound_path}")
        except Exception as e:
            print(f"Ошибка воспроизведения звука доната: {e}")

    def launch_game_with_sound(self):
        self.stop_all_sounds()
        self.play_donate_sound()
        self.launch_game()

    def launch_game(self):
        game_mapping = {
            "Notebook on Ba Deluxe": "game1.py",
            "Bonso's Quest": "game2.py",
            "Moonstarburst XLXtreme": "game3.py",
            "MegaLoodah": "game4.py",
            "Live 1 or Alive 2": "game5.py",
            "Sweet bombockal": "game6.py"
        }

        game_file = game_mapping.get(self.game_data['title'])

        if game_file:
            try:
                self.close()

                import subprocess
                import sys

                if sys.platform == "win32":
                    subprocess.Popen([sys.executable, game_file], creationflags=subprocess.CREATE_NO_WINDOW)
                else:
                    subprocess.Popen([sys.executable, game_file])

            except Exception as e:
                print(f"Ошибка при запуске игры {game_file}: {e}")

                from PyQt5.QtWidgets import QMessageBox
                msg = QMessageBox()
                msg.setWindowTitle("Ошибка запуска")
                msg.setText(f"Не удалось запустить игру: {e}")
                msg.exec_()
        else:
            print(f"Для игры '{self.game_data['title']}' не найден файл запуска")

    def closeEvent(self, event):
        self.stop_all_sounds()
        super().closeEvent(event)

class LoadingScreen(QWidget):
    def __init__(self, game_title, parent=None):
        super().__init__(parent)
        self.game_title = game_title
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #2a1a4a, stop:0.5 #36215e, stop:1 #4a2a8a);
            border-radius: 20px;
        """)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(25)
        layout.setAlignment(Qt.AlignCenter)

        loading_label = QLabel("🎰")
        loading_label.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 48px;
                font-weight: bold;
            }
        """)
        loading_label.setAlignment(Qt.AlignCenter)

        self.rotation_animation = QPropertyAnimation(loading_label, b"geometry")
        self.rotation_animation.setDuration(2000)
        self.rotation_animation.setLoopCount(-1)

        layout.addWidget(loading_label)

        loading_text = QLabel(f"Загрузка {self.game_title}...")
        loading_text.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        loading_text.setAlignment(Qt.AlignCenter)
        layout.addWidget(loading_text)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid rgba(180, 130, 255, 0.6);
                border-radius: 10px;
                background: rgba(40, 30, 60, 0.8);
                text-align: center;
                color: white;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ffd700, stop:1 #ff6b6b);
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.progress_bar)

        self.progress_animation = QPropertyAnimation(self.progress_bar, b"value")
        self.progress_animation.setDuration(3000)
        self.progress_animation.setStartValue(0)
        self.progress_animation.setEndValue(100)
        self.progress_animation.start()

class BonusCard(QPushButton):
    def __init__(self, title, description, bonus_amount, color_scheme, image_path=None, parent=None):
        super().__init__(parent)
        self.title = title
        self.description = description
        self.bonus_amount = bonus_amount
        self.color_scheme = color_scheme
        self.image_path = image_path
        self.setup_ui()
        self.setup_animations()

    def setup_ui(self):
        self.setFixedSize(440, 200)
        self.setCursor(Qt.PointingHandCursor)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 10, 15, 10)
        main_layout.setSpacing(15)

        if self.image_path:
            image_widget = QWidget()
            image_widget.setFixedSize(160, 180)
            image_layout = QVBoxLayout(image_widget)
            image_layout.setContentsMargins(0, 0, 0, 0)
            image_layout.setAlignment(Qt.AlignCenter)

            self.image_container = QFrame()
            self.image_container.setFixedSize(150, 150)
            self.image_container.setStyleSheet("""
                QFrame {
                    background: transparent;
                    border: none;
                    border-radius: 8px;
                }
            """)

            image_container_layout = QVBoxLayout(self.image_container)
            image_container_layout.setContentsMargins(0, 0, 0, 0)
            self.image_label = QLabel()
            self.image_label.setFixedSize(150, 150)
            self.image_label.setAlignment(Qt.AlignCenter)
            self.image_label.setStyleSheet("""
                QLabel {
                    background: transparent; 
                    border: none;
                    border-radius: 8px;
                }
            """)

            self.load_image()

            image_container_layout.addWidget(self.image_label)
            image_layout.addWidget(self.image_container)
            image_layout.addStretch()

            main_layout.addWidget(image_widget)

        text_widget = QWidget()
        text_widget.setFixedHeight(180)
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(8)

        title_label = QLabel(self.title)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {self.color_scheme['text']};
                font-size: 20px;
                font-weight: bold;
                background: transparent;
                padding: 0px;
                margin: 0px;
            }}
        """)
        title_label.setWordWrap(True)
        title_label.setFixedHeight(40)

        desc_label = QLabel(self.description)
        desc_label.setStyleSheet(f"""
            QLabel {{
                color: {self.color_scheme['text_secondary']};
                font-size: 13px;
                background: transparent;
                padding: 0px;
                margin: 0px;
                line-height: 1.3;
            }}
        """)
        desc_label.setWordWrap(True)
        desc_label.setFixedHeight(40)

        text_layout.addWidget(title_label)
        text_layout.addWidget(desc_label)
        text_layout.addStretch()

        details_btn = QPushButton(self.bonus_amount)
        details_btn.setFixedHeight(32)
        details_btn.setCursor(Qt.PointingHandCursor)
        details_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self.color_scheme['highlight']}, stop:1 {self.color_scheme['highlight']}90);
                color: #2a1a4a;
                font-size: 13px;
                font-weight: bold;
                border: none;
                border-radius: 16px;
                padding: 5px 20px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self.color_scheme['highlight']}CC, stop:1 {self.color_scheme['highlight']}80);
            }}
        """)

        text_layout.addWidget(details_btn)

        main_layout.addWidget(text_widget)

        self.setStyleSheet(f"""
            QPushButton {{
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 0px;
            }}
            QPushButton:hover {{
                background: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.25);
            }}
        """)

    def load_image(self):
        try:
            if self.image_path and os.path.exists(self.image_path):
                pixmap = QPixmap(self.image_path)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(150, 150, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                    self.image_label.setPixmap(scaled_pixmap)
                else:
                    self.set_fallback_image()
            else:
                self.set_fallback_image()
        except Exception as e:
            print(f"Ошибка загрузки изображения бонуса {self.image_path}: {e}")
            self.set_fallback_image()

    def set_fallback_image(self):
        self.image_label.setText("🎁")
        self.image_label.setStyleSheet("""
            QLabel {
                color: #ffd700;
                font-size: 36px;
                font-weight: bold;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
            }
        """)

    def setup_animations(self):
        self.hover_animation = QPropertyAnimation(self, b"geometry")
        self.hover_animation.setDuration(200)
        self.hover_animation.setEasingCurve(QEasingCurve.OutCubic)

    def enterEvent(self, event):
        original_geometry = self.geometry()
        self.hover_animation.setStartValue(original_geometry)
        self.hover_animation.setEndValue(original_geometry.adjusted(-2, -2, 2, 2))
        self.hover_animation.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        original_geometry = self.geometry()
        self.hover_animation.setStartValue(original_geometry)
        self.hover_animation.setEndValue(original_geometry.adjusted(2, 2, -2, -2))
        self.hover_animation.start()
        super().leaveEvent(event)

class SearchBar(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        self.setFixedHeight(45)
        self.setPlaceholderText("🔍 Поиск игр...")
        self.setStyleSheet("""
            QLineEdit {
                background: rgba(40, 30, 60, 0.95);
                border: 2px solid rgba(180, 130, 255, 0.4);
                border-radius: 22px;
                padding: 0 20px;
                color: white;
                font-size: 14px;
                font-weight: bold;
                selection-background-color: rgba(180, 130, 255, 0.3);
            }
            QLineEdit:focus {
                border: 2px solid rgba(180, 130, 255, 0.8);
                background: rgba(50, 40, 80, 0.95);
            }
            QLineEdit::placeholder {
                color: rgba(200, 180, 240, 0.7);
                font-weight: normal;
            }
        """)

class CategoryButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(40)
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #d8c8f0;
                font-size: 14px;
                font-weight: bold;
                border: none;
                padding: 0 15px;
                border-radius: 20px;
            }
            QPushButton:hover {
                color: white;
                background: rgba(180, 130, 255, 0.2);
            }
            QPushButton:checked {
                color: #ffd700;
                background: rgba(180, 130, 255, 0.3);
            }
        """)

class AnimatedGameCard(QPushButton):
    clicked_signal = pyqtSignal(dict)

    def __init__(self, title, image_path, is_featured=False, parent=None):
        super().__init__(parent)
        self.title = title
        self.image_path = image_path
        self.is_featured = is_featured
        self.game_data = self.create_game_data()
        self.setup_ui()
        self.setup_animations()

    def create_game_data(self):
        game_descriptions = {
            "Notebook on Ba Deluxe": "Классический fruit ninja с механизмом расширяющихся символов и бесплатными крамбл куки. Отправляйтесь в Древний Египет в поисках сокровищ!",
            "Bonso's Quest": "Приключенческий бро с падающими символами и увеличивающимися обзорами american food. Присоединяйтесь к Bonzo в поисках идеи!",
            "Moonstarburst XLXtreme": "Яркий и динамичный create lego pictures с системой стараний обоих направлений. Космические приключения ждут вас!",
            "MegaLoodah": "Легендарный бро с прогрессивной коронкой для зубов. Станьте следующим гением!",
            "Live 1 or Alive 2": "Высоковолатильный гений с системой раскидывания сктикеров по карте world map. Дикий Запад никогда не был таким прикольным!",
            "Sweet bombockal": "Мегапопулярная и красивая затея с системой подачи живой красивой music. Музыкальный взрыв идей!"
        }

        return {
            'title': self.title,
            'image_path': self.image_path,
            'description': game_descriptions.get(self.title, 'Захватывающая игра с уникальной механикой и потрясающей графикой. Погрузитесь в мир азарта и больших выигрышей!'),
            'rtp': f"{random.randint(94, 98)}.{random.randint(0, 9)}%",
            'volatility': random.choice(['Низкая', 'Средняя', 'Высокая']),
            'max_win': f"x{random.randint(1000, 10000)}",
            'features': [
                "🎯 Высокий RTP",
                "🎁 Бонусные раунды",
                "⚡ Быстрые спины",
                "💰 Прогрессивный джекпот"
            ]
        }

    def setup_ui(self):
        if self.is_featured:
            self.setFixedSize(210, 280)
        else:
            self.setFixedSize(200, 160)

        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        if self.is_featured:
            layout.setContentsMargins(5, 5, 5, 5)
            layout.setSpacing(8)
        else:
            layout.setContentsMargins(4, 4, 4, 4)
            layout.setSpacing(6)

        self.image_container = QFrame()
        if self.is_featured:
            self.image_container.setFixedSize(200, 220)
        else:
            self.image_container.setFixedSize(192, 120)

        self.image_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a3a6a, stop:1 #3a2a5a);
                border-radius: 10px;
                border: 2px solid #6a5a8a;
            }
        """)

        image_layout = QVBoxLayout(self.image_container)
        image_layout.setContentsMargins(0, 0, 0, 0)
        self.image_label = QLabel()
        if self.is_featured:
            self.image_label.setFixedSize(200, 220)
        else:
            self.image_label.setFixedSize(192, 120)

        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                background: transparent; 
                border: none;
                border-radius: 8px;
            }
        """)

        self.load_image()

        image_layout.addWidget(self.image_label)

        self.title_label = QLabel(self.title)
        self.title_label.setAlignment(Qt.AlignCenter)
        if self.is_featured:
            self.title_label.setStyleSheet("""
                QLabel {
                    color: #ffd700;
                    font-size: 14px;
                    font-weight: bold;
                    background: transparent;
                    padding: 5px;
                }
            """)
            self.title_label.setMaximumWidth(200)
        else:
            self.title_label.setStyleSheet("""
                QLabel {
                    color: #e8d8ff;
                    font-size: 12px;
                    font-weight: bold;
                    background: transparent;
                    padding: 3px;
                }
            """)
            self.title_label.setMaximumWidth(192)

        layout.addWidget(self.image_container)
        layout.addWidget(self.title_label)

        if self.is_featured:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(180, 130, 255, 0.2), stop:1 rgba(140, 90, 220, 0.1));
                    border: 2px solid rgba(180, 130, 255, 0.4);
                    border-radius: 12px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 rgba(180, 130, 255, 0.3), stop:1 rgba(140, 90, 220, 0.15));
                    border: 2px solid rgba(180, 130, 255, 0.6);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: none;
                    border-radius: 10px;
                }
                QPushButton:hover {
                    background: rgba(180, 130, 255, 0.15);
                }
            """)

    def load_image(self):
        try:
            if os.path.exists(self.image_path):
                pixmap = QPixmap(self.image_path)
                if not pixmap.isNull():
                    if self.is_featured:
                        scaled_pixmap = pixmap.scaled(200, 220, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                    else:
                        scaled_pixmap = pixmap.scaled(192, 120, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                    self.image_label.setPixmap(scaled_pixmap)
                else:
                    self.set_fallback_image()
            else:
                self.set_fallback_image()
        except Exception as e:
            print(f"Ошибка загрузки изображения {self.image_path}: {e}")
            self.set_fallback_image()

    def set_fallback_image(self):
        if self.is_featured:
            self.image_label.setText("🎰\nФИЧА")
            self.image_label.setStyleSheet("""
                QLabel {
                    color: #ffd700;
                    font-size: 16px;
                    font-weight: bold;
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 8px;
                }
            """)
        else:
            self.image_label.setText("🎰")
            self.image_label.setStyleSheet("""
                QLabel {
                    color: #ffd700;
                    font-size: 24px;
                    font-weight: bold;
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 8px;
                }
            """)

    def setup_animations(self):
        self.hover_animation = QPropertyAnimation(self.image_container, b"styleSheet")
        self.hover_animation.setDuration(300)

        self.click_animation = QSequentialAnimationGroup()
        scale_anim = QPropertyAnimation(self, b"geometry")
        scale_anim.setDuration(150)
        scale_anim.setEasingCurve(QEasingCurve.OutBack)
        self.click_animation.addAnimation(scale_anim)

    def enterEvent(self, event):
        if self.is_featured:
            self.hover_animation.setStartValue(self.image_container.styleSheet())
            self.hover_animation.setEndValue("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #6a5a8a, stop:1 #5a4a7a);
                    border-radius: 12px;
                    border: 2px solid #ffd700;
                }
            """)
        else:
            self.hover_animation.setStartValue(self.image_container.styleSheet())
            self.hover_animation.setEndValue("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5a4a7a, stop:1 #4a3a6a);
                    border-radius: 12px;
                    border: 2px solid #ffd700;
                }
            """)
        self.hover_animation.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hover_animation.setStartValue(self.image_container.styleSheet())
        self.hover_animation.setEndValue("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a3a6a, stop:1 #3a2a5a);
                border-radius: 12px;
                border: 2px solid #6a5a8a;
            }
        """)
        self.hover_animation.start()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            original_geometry = self.geometry()
            self.click_animation.stop()
            if self.is_featured:
                self.click_animation.animationAt(0).setStartValue(original_geometry)
                self.click_animation.animationAt(0).setEndValue(original_geometry.adjusted(-3, -3, 3, 3))
            else:
                self.click_animation.animationAt(0).setStartValue(original_geometry)
                self.click_animation.animationAt(0).setEndValue(original_geometry.adjusted(-2, -2, 2, 2))
            self.click_animation.start()

            self.clicked_signal.emit(self.game_data)

        super().mousePressEvent(event)

class ExpandedImageCategoryButton(QPushButton):
    def __init__(self, image_path, tooltip_text, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.tooltip_text = tooltip_text
        self.setMinimumSize(120, 60)
        self.setMaximumSize(200, 80)
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.setToolTip(tooltip_text)
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 2px solid rgba(140, 100, 200, 0.8);
                border-radius: 15px;
                padding: 0px;
                margin: 0px;
            }
            QPushButton:hover {
                border: 2px solid rgba(180, 140, 240, 0.9);
                background: rgba(180, 140, 240, 0.1);
            }
            QPushButton:checked {
                border: 2px solid rgba(180, 140, 240, 0.9);
                background: rgba(180, 140, 240, 0.15);
            }
        """)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.setRenderHint(QPainter.Antialiasing)

        clip_path = QPainterPath()
        clip_path.addRoundedRect(2, 2, self.width() - 4, self.height() - 4, 13, 13)
        painter.setClipPath(clip_path)

        try:
            if os.path.exists(self.image_path):
                pixmap = QPixmap(self.image_path)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(
                        self.width() - 4,
                        self.height() - 4,
                        Qt.IgnoreAspectRatio,
                        Qt.SmoothTransformation
                    )
                    painter.drawPixmap(2, 2, scaled_pixmap)
                else:
                    self.drawFallback(painter, "Invalid")
            else:
                self.drawFallback(painter, "No Image")
        except Exception as e:
            print(f"Ошибка загрузки изображения категории {self.image_path}: {e}")
            self.drawFallback(painter, "Error")

        border_pen = QPen()
        if self.isChecked() or self.underMouse():
            border_pen.setColor(QColor(180, 140, 240))
            border_pen.setWidth(2)
        else:
            border_pen.setColor(QColor(140, 100, 200, 200))
            border_pen.setWidth(2)

        painter.setPen(border_pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(2, 2, self.width() - 4, self.height() - 4, 13, 13)

    def drawFallback(self, painter, text):
        painter.setPen(QColor(220, 200, 255))
        painter.setFont(QFont("Arial", 8, QFont.Bold))
        painter.fillRect(2, 2, self.width() - 4, self.height() - 4, QColor(80, 60, 120, 200))
        painter.drawText(self.rect(), Qt.AlignCenter, text)

class EnhancedCasinoPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎰 Mellstroy.games - Премиум")
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #2a1a4a, stop:0.5 #36215e, stop:1 #4a2a8a);
        """)
        self.media_player = QMediaPlayer()
        self.game_media_players = {}
        self.setup_ui()
        self.setup_games()

    def stop_all_game_sounds(self):
        try:
            if self.media_player.state() == QMediaPlayer.PlayingState:
                self.media_player.stop()

            for game_title, player in self.game_media_players.items():
                if player.state() == QMediaPlayer.PlayingState:
                    player.stop()
        except Exception as e:
            print(f"Ошибка при остановке звуков игр: {e}")

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(25)

        self.setup_header(layout)
        self.setup_bonus_cards(layout)
        self.setup_search_section(layout)
        self.setup_image_category_bar(layout)
        self.setup_popular_section(layout)

    def setup_header(self, layout):
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        # Добавляем логотип в левый верхний угол
        self.logo_label = QLabel()
        self.logo_label.setFixedSize(50, 50)
        logo_path = "images/logo.jpg"
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.logo_label.setPixmap(scaled_pixmap)
        else:
            self.logo_label.setText("🎰")
            self.logo_label.setStyleSheet("""
                QLabel {
                    color: #ffd700;
                    font-size: 32px;
                    font-weight: bold;
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 10px;
                    padding: 10px;
                }
            """)
        self.logo_label.setAlignment(Qt.AlignCenter)

        header_layout.addWidget(self.logo_label)
        header_layout.addStretch()

        self.balance_btn = QPushButton("💰 1 200,000")
        self.balance_btn.setFixedSize(120, 35)
        self.balance_btn.setCursor(Qt.PointingHandCursor)
        self.balance_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffd700, stop:1 #ffed4a);
                color: #2a1a4a;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 17px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffed4a, stop:1 #fff8dc);
            }
        """)
        self.balance_btn.clicked.connect(self.play_balance_sound)

        header_layout.addWidget(self.balance_btn)
        layout.addLayout(header_layout)

    def play_balance_sound(self):
        try:
            sound_path = "sounds/balance.mp3"
            if os.path.exists(sound_path):
                url = QUrl.fromLocalFile(os.path.abspath(sound_path))
                content = QMediaContent(url)
                self.media_player.setMedia(content)
                self.media_player.play()
            else:
                print(f"Звуковой файл не найден: {sound_path}")
        except Exception as e:
            print(f"Ошибка воспроизведения звука: {e}")

    def setup_search_section(self, layout):
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_bar = SearchBar()
        self.search_bar.textChanged.connect(self.filter_bonuses)
        search_layout.addWidget(self.search_bar)

        layout.addLayout(search_layout)

    def setup_bonus_cards(self, layout):
        self.bonus_layout = QHBoxLayout()
        self.bonus_layout.setContentsMargins(0, 0, 0, 0)
        self.bonus_layout.setSpacing(25)

        bonus_schemes = [
            {
                'name': 'simple',
                'highlight': '#FFFFFF',
                'text': '#FFFFFF',
                'text_secondary': '#E8D8FF'
            },
            {
                'name': 'simple',
                'highlight': '#FFFFFF',
                'text': '#FFFFFF',
                'text_secondary': '#E8D8FF'
            },
            {
                'name': 'simple',
                'highlight': '#FFFFFF',
                'text': '#FFFFFF',
                'text_secondary': '#E8D8FF'
            }
        ]

        self.bonus_data = [
            {
                'title': '🎁 4000 Фри спинеров',
                'description': '40 фри спинеров для новых игроков',
                'amount': 'подробнее',
                'scheme': bonus_schemes[0],
                'image_path': 'images/bonus1.jpg',
                'tags': ['приветственный', 'депозит', 'новый', 'бонус']
            },
            {
                'title': '⭐ Кэш-Бонусы-Thx',
                'description': 'Возвращаем часть проигрыша до 1,2%',
                'amount': 'подробнее',
                'scheme': bonus_schemes[1],
                'image_path': 'images/bonus2.jpg',
                'tags': ['кэшбек', 'еженедельный', 'возврат', 'проигрыш']
            },
            {
                'title': '👑 Коины на риковенсы',
                'description': 'Эксклюзивные бонусы для постоянных игроков',
                'amount': 'подробнее',
                'scheme': bonus_schemes[2],
                'image_path': 'images/bonus3.jpg',
                'tags': ['vip', 'программа', 'эксклюзивный', 'постоянный']
            }
        ]

        self.bonus_cards = []
        for bonus in self.bonus_data:
            card = BonusCard(
                bonus['title'],
                bonus['description'],
                bonus['amount'],
                bonus['scheme'],
                bonus['image_path']
            )
            card.clicked.connect(lambda checked, b=bonus: self.on_bonus_clicked(b))
            self.bonus_cards.append(card)
            self.bonus_layout.addWidget(card)

        layout.addLayout(self.bonus_layout)

    def filter_bonuses(self, search_text):
        search_text = search_text.lower().strip()

        if not search_text:
            for card in self.bonus_cards:
                card.show()
            return

        for card in self.bonus_cards:
            card.hide()

        for i, bonus in enumerate(self.bonus_data):
            card = self.bonus_cards[i]

            matches = (
                    search_text in bonus['title'].lower() or
                    search_text in bonus['description'].lower() or
                    search_text in bonus['amount'].lower() or
                    any(search_text in tag for tag in bonus['tags'])
            )

            if matches:
                card.show()

    def setup_image_category_bar(self, layout):
        categories = [
            ("popularity.PNG", "Популярные"),
            ("meloriginals.PNG", "Mell Originals"),
            ("topgames.PNG", "Топ игр"),
            ("slots.PNG", "Слоты"),
            ("roulette.PNG", "Рулетка"),
            ("new.PNG", "Новые"),
            ("live.PNG", "Live казино"),
            ("bonus.PNG", "Bonus buy"),
            ("fastgame.PNG", "Быстрые игры"),
            ("blackjack.PNG", "Блэкджек")
        ]

        category_container = QFrame()
        category_container.setFixedHeight(100)
        category_container.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
                border-radius: 0px;
                margin: 0px;
            }
        """)

        container_layout = QVBoxLayout(category_container)
        container_layout.setContentsMargins(20, 15, 20, 15)
        container_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setFixedHeight(70)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
                border-radius: 0;
            }
            QScrollBar:horizontal {
                background: rgba(80, 60, 120, 0.6);
                height: 8px;
                border-radius: 4px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: rgba(180, 130, 255, 0.6);
                border-radius: 4px;
                min-width: 20px;
            }
            QScrollBar::handle:horizontal:hover {
                background: rgba(180, 130, 255, 0.8);
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)

        categories_widget = QWidget()
        categories_widget.setStyleSheet("background: transparent;")
        categories_layout = QHBoxLayout(categories_widget)
        categories_layout.setSpacing(15)
        categories_layout.setContentsMargins(0, 0, 0, 0)

        categories_widget.setMinimumWidth(1500)
        categories_layout.setAlignment(Qt.AlignLeft)

        self.category_buttons = []
        for image_file, tooltip in categories:
            image_path = os.path.join("images", image_file)
            btn = ExpandedImageCategoryButton(image_path, tooltip)
            self.category_buttons.append(btn)
            categories_layout.addWidget(btn)
            btn.clicked.connect(lambda checked, b=btn, t=tooltip: self.on_category_clicked(b, t))

        scroll.setWidget(categories_widget)
        scroll.setWidgetResizable(True)
        container_layout.addWidget(scroll)
        layout.addWidget(category_container)

    def setup_popular_section(self, layout):
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)

        section_title = QLabel("Популярные игры")
        section_title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 26px;
                font-weight: bold;
                font-family: 'Arial';
            }
        """)

        all_games_btn = QPushButton("Все игры →")
        all_games_btn.setCursor(Qt.PointingHandCursor)
        all_games_btn.setStyleSheet("""
            QPushButton {
                color: #ffd700;
                font-size: 14px;
                font-weight: bold;
                border: 2px solid #ffd700;
                border-radius: 15px;
                padding: 8px 20px;
                background: transparent;
            }
            QPushButton:hover {
                background: rgba(255, 215, 0, 0.15);
            }
        """)

        title_layout.addWidget(section_title)
        title_layout.addStretch()
        title_layout.addWidget(all_games_btn)
        layout.addLayout(title_layout)

        self.setup_games_area(layout)

    def setup_games_area(self, layout):
        scroll = QScrollArea()
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
                margin: 0px;
            }
        """)

        self.games_widget = QWidget()
        self.games_widget.setStyleSheet("background: transparent;")
        self.games_layout = QGridLayout(self.games_widget)
        self.games_layout.setSpacing(15)
        self.games_layout.setContentsMargins(0, 2, 0, 0)
        self.games_layout.setVerticalSpacing(20)

        scroll.setWidget(self.games_widget)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

    def setup_games(self):
        games_data = [
            ("Notebook on Ba Deluxe", "book_of_ra.jpg", True),
            ("Bonso's Quest", "gonzos_quest.jpg", True),
            ("Moonstarburst XLXtreme", "starburst.jpg", True),
            ("MegaLoodah", "mega_moolah.jpg", True),
            ("Live 1 or Alive 2", "dead_or_alive.jpg", True),
            ("Sweet bombockal", "bonanza.jpg", True),
        ]

        for i in reversed(range(self.games_layout.count())):
            widget = self.games_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        row = 0
        col = 0

        for i, (game_title, image_file, is_featured) in enumerate(games_data):
            image_path = os.path.join("images", "games", image_file)
            game_card = AnimatedGameCard(game_title, image_path, is_featured)
            game_card.clicked_signal.connect(self.show_game_details)

            if is_featured:
                self.games_layout.addWidget(game_card, row, col, 2, 2)
                col += 2
            else:
                self.games_layout.addWidget(game_card, row, col)
                col += 1

                if col >= 6:
                    row += 1
                    col = 0

    def show_game_details(self, game_data):
        self.play_game_sound(game_data['title'])

        self.game_detail_window = GameDetailWindow(game_data, self)
        self.game_detail_window.show()

    def play_game_sound(self, game_title):
        try:
            self.stop_all_game_sounds()

            sound_mapping = {
                "Notebook on Ba Deluxe": "game1.mp3",
                "Bonso's Quest": "game2.mp3",
                "Moonstarburst XLXtreme": "game3.mp3",
                "MegaLoodah": "game4.mp3",
                "Live 1 or Alive 2": "game5.mp3",
                "Sweet bombockal": "game6.mp3"
            }

            sound_file = sound_mapping.get(game_title)
            if sound_file:
                sound_path = f"sounds/{sound_file}"
                if os.path.exists(sound_path):
                    if game_title not in self.game_media_players:
                        self.game_media_players[game_title] = QMediaPlayer()

                    player = self.game_media_players[game_title]
                    url = QUrl.fromLocalFile(os.path.abspath(sound_path))
                    content = QMediaContent(url)
                    player.setMedia(content)
                    player.play()
                else:
                    print(f"Звуковой файл не найден: {sound_path}")
            else:
                print(f"Для игры '{game_title}' не найден звуковой файл")

        except Exception as e:
            print(f"Ошибка воспроизведения звука для игры {game_title}: {e}")

    def on_category_clicked(self, clicked_button, category_name):
        print(f"Категория изменена на: {category_name}")

    def on_bonus_clicked(self, bonus_data):
        print(f"Активация бонуса: {bonus_data['title']}")

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lubbi Casino - Premium Experience")
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #2a1a4a, stop:0.5 #36215e, stop:1 #4a2a8a);
        """)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.casino_page = EnhancedCasinoPage()
        layout.addWidget(self.casino_page)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = MainWindow()
    window.showFullScreen()

    sys.exit(app.exec_())