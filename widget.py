#!/usr/bin/env python3
import sys
import subprocess
import requests
from PyQt5 import QtWidgets, QtGui, QtCore

class SpotifyWidget(QtWidgets.QWidget):
    # SVG Icon Definitions
    PLAY_ICON_SVG = """<svg width='24' height='24' viewBox='0 0 24 24' fill='none' xmlns='http://www.w3.org/2000/svg'><path d='M8 5V19L19 12L8 5Z' fill='white'/></svg>"""
    PAUSE_ICON_SVG = """<svg width='24' height='24' viewBox='0 0 24 24' fill='none' xmlns='http://www.w3.org/2000/svg'><path d='M6 19H10V5H6V19ZM14 5V19H18V5H14Z' fill='white'/></svg>"""
    NEXT_ICON_SVG = """<svg width='24' height='24' viewBox='0 0 24 24' fill='none' xmlns='http://www.w3.org/2000/svg'><path d='M6 18L14.5 12L6 6V18ZM16 6V18H18V6H16Z' fill='white'/></svg>"""
    PREV_ICON_SVG = """<svg width='24' height='24' viewBox='0 0 24 24' fill='none' xmlns='http://www.w3.org/2000/svg'><path d='M18 6L9.5 12L18 18V6ZM6 6V18H8V6H6Z' fill='white'/></svg>"""

    def _get_svg_icon(self, svg_string):
        pixmap = QtGui.QPixmap()
        pixmap.loadFromData(QtCore.QByteArray(svg_string.encode('utf-8')))
        return QtGui.QIcon(pixmap)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Music Widget")
        self.setGeometry(100, 100, 350, 120)
        self.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint)
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint)
        self.setWindowFlag(QtCore.Qt.Tool) # Prevents appearing in taskbar
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setMinimumSize(300, 120)
        self.setMaximumSize(450, 120)
        self.oldPos = None

        # Create a container widget for the main layout and styling
        self.container = QtWidgets.QWidget(self)
        self.container.setGeometry(0, 0, 350, 120)
        self.container.setStyleSheet("""
            background-color: #282828;
            border-radius: 15px;
        """)

        # Main layout
        layout = QtWidgets.QHBoxLayout(self.container)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # Album art
        self.album_label = QtWidgets.QLabel()
        self.album_label.setFixedSize(90, 90)
        self.album_label.setStyleSheet("border-radius: 10px;")
        layout.addWidget(self.album_label)

        # Info layout
        info_layout = QtWidgets.QVBoxLayout()
        info_layout.setSpacing(5)
        layout.addLayout(info_layout)

        # Close button
        self.close_btn = QtWidgets.QPushButton("X")
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #B3B3B3;
                font-size: 16px;
                border: none;
            }
            QPushButton:hover {
                color: #FFFFFF;
            }
        """)
        self.close_btn.setFixedSize(20, 20)
        self.close_btn.clicked.connect(self.close)

        # Title and close button layout
        title_bar_layout = QtWidgets.QHBoxLayout()
        title_bar_layout.addStretch()
        title_bar_layout.addWidget(self.close_btn)
        info_layout.addLayout(title_bar_layout)

        # Song title
        self.song_label = QtWidgets.QLabel("No player found")
        self.song_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFFFFF;")
        info_layout.addWidget(self.song_label)

        # Artist name
        self.artist_label = QtWidgets.QLabel("")
        self.artist_label.setStyleSheet("font-size: 12px; color: #B3B3B3;")
        info_layout.addWidget(self.artist_label)

        info_layout.addStretch()

        # Buttons layout
        btn_layout = QtWidgets.QHBoxLayout()
        info_layout.addLayout(btn_layout)
        btn_layout.setSpacing(10)
        style_btn = """
            QPushButton {
                background-color: #1DB954;
                color: white;
                font-size: 20px;
                border-radius: 15px;
                width: 30px;
                height: 30px;
            }
            QPushButton:hover {
                background-color: #1ED760;
            }
        """

        self.prev_btn = QtWidgets.QPushButton()
        self.prev_btn.setIcon(self._get_svg_icon(self.PREV_ICON_SVG))
        self.prev_btn.setStyleSheet(style_btn)
        self.prev_btn.clicked.connect(lambda: self.control_player("previous"))
        btn_layout.addWidget(self.prev_btn)

        self.play_btn = QtWidgets.QPushButton()
        self.play_btn.setIcon(self._get_svg_icon(self.PLAY_ICON_SVG)) # Initial icon
        self.play_btn.setStyleSheet(style_btn)
        self.play_btn.clicked.connect(lambda: self.control_player("play-pause"))
        btn_layout.addWidget(self.play_btn)

        self.next_btn = QtWidgets.QPushButton()
        self.next_btn.setIcon(self._get_svg_icon(self.NEXT_ICON_SVG))
        self.next_btn.setStyleSheet(style_btn)
        self.next_btn.clicked.connect(lambda: self.control_player("next"))
        btn_layout.addWidget(self.next_btn)

        btn_layout.addStretch()

        # Timer to update song info every 1.5 seconds
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_song)
        self.timer.start(1500)

        # Detect available player
        self.player = self.get_player()
        self.update_song()

    # --- Detect first available player ---
    def get_player(self):
        try:
            players = subprocess.check_output(["playerctl", "--list-all"], universal_newlines=True).strip().splitlines()
            if players:
                return players[0]
            else:
                return None
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None

    # --- Control playback ---
    def control_player(self, command):
        if self.player:
            try:
                subprocess.run(["playerctl", "-p", self.player, command])
            except FileNotFoundError:
                pass

    # --- Update song info ---
    def update_song(self):
        if not self.player:
            self.player = self.get_player()
        if self.player:
            try:
                status = subprocess.check_output(["playerctl", "-p", self.player, "status"], universal_newlines=True).strip()
                song = subprocess.check_output(["playerctl", "-p", self.player, "metadata", "title"], universal_newlines=True).strip()
                artist = subprocess.check_output(["playerctl", "-p", self.player, "metadata", "artist"], universal_newlines=True).strip()
                art_url = subprocess.check_output(["playerctl", "-p", self.player, "metadata", "mpris:artUrl"], universal_newlines=True).strip()
                self.song_label.setText(song)
                self.artist_label.setText(artist)

                if status == "Playing":
                    self.play_btn.setIcon(self._get_svg_icon(self.PAUSE_ICON_SVG))
                else:
                    self.play_btn.setIcon(self._get_svg_icon(self.PLAY_ICON_SVG))

                # Load album art
                pixmap = None
                if art_url.startswith("file://"):
                    path = art_url.replace("file://", "")
                    pixmap = QtGui.QPixmap(path)
                elif art_url:
                    try:
                        response = requests.get(art_url)
                        pixmap = QtGui.QPixmap()
                        pixmap.loadFromData(response.content)
                    except requests.exceptions.RequestException:
                        pixmap = None

                if pixmap:
                    pixmap = self.round_pixmap(pixmap, 90)
                    self.album_label.setPixmap(pixmap)
                else:
                    self.album_label.clear()
                    self.album_label.setText("?")
                    self.album_label.setAlignment(QtCore.Qt.AlignCenter)
                    self.album_label.setStyleSheet("font-size: 40px; color: #B3B3B3; border-radius: 10px;")


            except subprocess.CalledProcessError:
                self.song_label.setText("No player found")
                self.artist_label.setText("")
                self.album_label.clear()
                self.play_btn.setIcon(self._get_svg_icon(self.PLAY_ICON_SVG))
        else:
            self.song_label.setText("No player found")
            self.artist_label.setText("")

    # --- Round album art ---
    def round_pixmap(self, pixmap, size):
        pixmap = pixmap.scaled(size, size, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)
        rounded = QtGui.QPixmap(size, size)
        rounded.fill(QtCore.Qt.transparent)
        
        painter = QtGui.QPainter(rounded)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        
        path = QtGui.QPainterPath()
        path.addRoundedRect(0, 0, size, size, 10, 10)
        
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        return rounded

    # --- Drag widget ---
    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.oldPos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.oldPos:
            delta = QtCore.QPoint(event.globalPos() - self.oldPos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.oldPos = event.globalPos()

    def mouseReleaseEvent(self, event):
        self.oldPos = None
        
    def resizeEvent(self, event):
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(event)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    widget = SpotifyWidget()
    widget.show()
    sys.exit(app.exec_())
