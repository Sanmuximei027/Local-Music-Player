import sys
import os
import random
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFileDialog,
    QMessageBox,
)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtGui import QFont


class ModernNativePlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("极简本地音乐播放器 (全格式版)")
        self.setFixedSize(450, 300)

        # 设置全局暗色主题样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #333333;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-family: "Microsoft YaHei";
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #444444;
            }
            QPushButton:pressed {
                background-color: #555555;
            }
            #playBtn {
                background-color: #1f538d;
                font-weight: bold;
                font-size: 14px;
            }
            #playBtn:hover {
                background-color: #14375e;
            }
            #trackLabel {
                background-color: #2b2b2b;
                border-radius: 12px;
                padding: 20px;
                font-size: 15px;
                font-weight: bold;
            }
        """)

        # 初始化播放器 (QtMultimedia 会调用系统底层解码器，原生支持 AAC/M4A)
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)

        # 监听播放状态和结束事件
        self.player.mediaStatusChanged.connect(self.check_status)

        self.playlist = []
        self.current_index = 0
        self.play_mode = "顺序播放"

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # 顶部：文件夹选择和模式切换
        top_layout = QHBoxLayout()
        self.btn_load = QPushButton("选择文件夹")
        self.btn_load.clicked.connect(self.load_folder)
        self.btn_mode = QPushButton(self.play_mode)
        self.btn_mode.clicked.connect(self.toggle_mode)
        top_layout.addWidget(self.btn_load)
        top_layout.addStretch()
        top_layout.addWidget(self.btn_mode)
        main_layout.addLayout(top_layout)

        # 中部：歌曲信息显示
        self.track_label = QLabel("尚未选择文件夹")
        self.track_label.setObjectName("trackLabel")
        self.track_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.track_label.setWordWrap(True)
        main_layout.addWidget(self.track_label, stretch=1)

        # 底部：播放控制
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(15)

        self.btn_prev = QPushButton("上一首")
        self.btn_prev.clicked.connect(self.prev_track)

        self.btn_play = QPushButton("播放")
        self.btn_play.setObjectName("playBtn")
        self.btn_play.clicked.connect(self.toggle_play)
        self.btn_play.setMinimumWidth(100)
        self.btn_play.setMinimumHeight(45)

        self.btn_next = QPushButton("下一首")
        self.btn_next.clicked.connect(self.next_track)

        bottom_layout.addWidget(self.btn_prev)
        bottom_layout.addWidget(self.btn_play)
        bottom_layout.addWidget(self.btn_next)
        main_layout.addLayout(bottom_layout)

    def load_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "选择包含音乐的文件夹")
        if not folder_path:
            return

        # 扩展支持了 m4a, aac 等格式
        supported_formats = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma")
        self.playlist = []

        for root_dir, _, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(supported_formats):
                    self.playlist.append(os.path.join(root_dir, file))

        if not self.playlist:
            self.track_label.setText(
                "未找到支持的音乐\n(支持 mp3, m4a, aac, flac, wav 等)"
            )
            return

        self.current_index = 0
        self.play_music()

    def toggle_mode(self):
        self.play_mode = "随机播放" if self.play_mode == "顺序播放" else "顺序播放"
        self.btn_mode.setText(self.play_mode)

    def toggle_play(self):
        if not self.playlist:
            return

        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.btn_play.setText("继续")
        else:
            if self.player.playbackState() == QMediaPlayer.PlaybackState.PausedState:
                self.player.play()
                self.btn_play.setText("暂停")
            else:
                self.play_music()

    def play_music(self):
        if not self.playlist:
            return

        track_path = self.playlist[self.current_index]
        self.player.setSource(QUrl.fromLocalFile(track_path))
        self.player.play()

        self.btn_play.setText("暂停")

        # 显示文件名
        track_name = os.path.basename(track_path)
        name_without_ext = os.path.splitext(track_name)[0]
        if len(name_without_ext) > 35:
            name_without_ext = name_without_ext[:32] + "..."

        self.track_label.setText(f"正在播放:\n\n{name_without_ext}")

    def next_track(self):
        if not self.playlist:
            return
        if self.play_mode == "随机播放":
            self.current_index = random.randint(0, max(0, len(self.playlist) - 1))
        else:
            self.current_index = (self.current_index + 1) % len(self.playlist)
        self.play_music()

    def prev_track(self):
        if not self.playlist:
            return
        if self.play_mode == "随机播放":
            self.current_index = random.randint(0, max(0, len(self.playlist) - 1))
        else:
            self.current_index = (self.current_index - 1) % len(self.playlist)
        self.play_music()

    def check_status(self, status):
        # 捕获音乐播放完毕事件 (EndOfMedia) 自动切歌
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next_track()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = ModernNativePlayer()
    player.show()
    sys.exit(app.exec())
