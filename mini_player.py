import sys
import os
import json
import random
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFileDialog,
    QMenu,
    QWidgetAction,
)
from PyQt6.QtCore import Qt, QUrl, QTimer, QPoint, QSize
from PyQt6.QtGui import QAction, QIcon, QCursor
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput

HISTORY_FILE = "music_history.json"


class PlaylistItem(QWidget):
    """自定义下拉菜单项，包含歌单名和删除按钮"""

    def __init__(self, folder_path, folder_name, load_callback, delete_callback):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)

        self.btn_name = QPushButton(f"🎵 {folder_name}")
        self.btn_name.setStyleSheet(
            "text-align: left; background: transparent; border: none; color: #333; font-size: 13px;"
        )
        self.btn_name.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_name.clicked.connect(lambda: load_callback(folder_path))

        self.btn_del = QPushButton("✕")
        self.btn_del.setFixedSize(20, 20)
        self.btn_del.setStyleSheet("""
            QPushButton { background: transparent; color: #999; border: none; font-weight: bold; }
            QPushButton:hover { color: #ff4757; background: #ffeaa7; border-radius: 10px; }
        """)
        self.btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_del.clicked.connect(lambda: delete_callback(folder_path))

        layout.addWidget(self.btn_name, stretch=1)
        layout.addWidget(self.btn_del)
        self.setStyleSheet(
            "QWidget:hover { background-color: rgba(255, 255, 255, 0.5); border-radius: 5px; }"
        )


class MiniTabPlayer(QMainWindow):
    def __init__(self):
        super().__init__()

        # 默认开启置顶
        self.is_pinned = True

        # 窗口设置：无边框，默认置顶，背景透明
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(560, 65)  # 稍微加宽一点点以容纳新按钮

        self.drag_pos = QPoint()

        self.history = self.load_history()
        self.playlist = []
        self.current_index = 0
        self.play_mode = "顺序"

        self.scroll_timer = QTimer(self)
        self.scroll_timer.timeout.connect(self.scroll_track_name)
        self.scroll_text_str = ""
        self.scroll_pos = 0
        self.display_len = 16

        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.player.mediaStatusChanged.connect(self.check_status)

        self.setup_ui()

    def setup_ui(self):
        self.bg_widget = QWidget(self)
        self.bg_widget.setFixedSize(560, 65)
        self.bg_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(180, 220, 255, 210); /* 淡蓝透明背景 */
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 150);
            }
        """)

        layout = QHBoxLayout(self.bg_widget)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(10)

        # 样式表 (按钮等子元素)
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent; /* 默认完全透明，完美融入背景，无突兀感 */
                border: none;
                border-radius: 16px;
                color: #576574; /* 柔和的亮灰蓝，比纯黑更清爽 */
                font-size: 16px;
            }
            QPushButton:hover { 
                background-color: rgba(255, 255, 255, 100); /* 悬浮时散发微弱的柔和白光 */
            }
            QPushButton:pressed { 
                background-color: rgba(255, 255, 255, 50); 
            }
            
            QPushButton#playlistBtn {
                background-color: rgba(255, 255, 255, 80);
                color: #2c3e50;
                font-size: 13px;
                border-radius: 14px;
            }
            QPushButton#playlistBtn:hover {
                background-color: rgba(255, 255, 255, 160);
            }
            
            QPushButton#playBtn {
                background-color: rgba(255, 255, 255, 150); /* 自带高光的通透背景 */
                color: #ff9eaa; /* 播放键为明亮的淡粉色 */
                border-radius: 20px;
                font-size: 18px;
                border: 1px solid rgba(255, 255, 255, 180); /* 极细的高光描边增加立体感 */
            }
            QPushButton#playBtn:hover { 
                background-color: rgba(255, 255, 255, 230); 
                border: 1px solid white;
            }
            
            QPushButton#modeBtn { border-radius: 12px; font-size: 14px; }
            
            QPushButton#closeBtn { 
                background: transparent; color: #a4b0be; font-size: 16px; font-weight: bold; border-radius: 14px;
            }
            QPushButton#closeBtn:hover { background: rgba(255, 118, 117, 180); color: white; }
            
            QLabel {
                font-size: 14px;
                color: #2d3436;
                font-family: "Microsoft YaHei";
                font-weight: bold;
                background-color: transparent;
                border: none;
            }
        """)

        # 1. 歌单菜单按钮
        self.btn_playlist = QPushButton(" 选择歌单")
        self.btn_playlist.setIcon(QIcon("icons/playlist.svg"))
        self.btn_playlist.setIconSize(QSize(18, 18))
        self.btn_playlist.setObjectName("playlistBtn")
        self.btn_playlist.setFixedWidth(110)
        self.btn_playlist.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_playlist.clicked.connect(self.show_playlist_menu)
        layout.addWidget(self.btn_playlist)

        # 2. 控制按钮 (使用自定义图标)
        self.btn_prev = QPushButton("")
        self.btn_prev.setIcon(QIcon("icons/prev.svg"))
        self.btn_prev.setIconSize(QSize(20, 20))  # 调整图标大小以适应按钮
        self.btn_prev.setFixedSize(32, 32)
        self.btn_prev.clicked.connect(self.prev_track)

        self.btn_play = QPushButton("")
        self.btn_play.setIcon(QIcon("icons/play.svg"))
        self.btn_play.setIconSize(QSize(28, 28))
        self.btn_play.setObjectName("playBtn")
        self.btn_play.setFixedSize(40, 40)
        self.btn_play.clicked.connect(self.toggle_play)

        self.btn_next = QPushButton("")
        self.btn_next.setIcon(QIcon("icons/next.svg"))
        self.btn_next.setIconSize(QSize(20, 20))
        self.btn_next.setFixedSize(32, 32)
        self.btn_next.clicked.connect(self.next_track)

        self.btn_mode = QPushButton("")
        self.btn_mode.setIcon(QIcon("icons/loop.svg"))
        self.btn_mode.setIconSize(QSize(20, 20))
        self.btn_mode.setObjectName("modeBtn")
        self.btn_mode.setFixedSize(32, 32)
        self.btn_mode.clicked.connect(self.toggle_mode)

        layout.addWidget(self.btn_prev)
        layout.addWidget(self.btn_play)
        layout.addWidget(self.btn_next)
        layout.addWidget(self.btn_mode)

        # 3. 歌曲信息显示
        self.track_label = QLabel(" 🎶 听你想听...")
        self.track_label.setMinimumWidth(150)
        layout.addWidget(self.track_label, stretch=1)

        # 4. 置顶开关按钮
        self.btn_pin = QPushButton("📌")
        # 不再使用全局 ID 选择器，而是使用独立的 ObjectName 并直接设置行内样式
        self.btn_pin.setObjectName("pinBtn")
        self.btn_pin.setFixedSize(28, 28)
        self.btn_pin.setToolTip("取消置顶" if self.is_pinned else "置顶窗口")

        # 初始颜色 (开启=常亮背景)
        self.btn_pin.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,120); /* 开启时保持背景高亮 */
                color: #2d3436; /* 图标恢复统一的深色 */
                font-size: 16px;
                border-radius: 14px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,180); /* 悬浮时更亮 */
            }
        """)

        self.btn_pin.clicked.connect(self.toggle_pin)
        layout.addWidget(self.btn_pin)

        # 5. 关闭软件按钮
        self.btn_close = QPushButton("✕")
        self.btn_close.setObjectName("closeBtn")
        self.btn_close.setFixedSize(28, 28)
        self.btn_close.setToolTip("退出播放器")
        self.btn_close.clicked.connect(self.close)
        layout.addWidget(self.btn_close)

    # --- 无边框窗口拖拽逻辑 ---
    def mousePressEvent(self, a0):
        if a0 and a0.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = (
                a0.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            a0.accept()

    def mouseMoveEvent(self, a0):
        if a0 and a0.buttons() == Qt.MouseButton.LeftButton:
            self.move(a0.globalPosition().toPoint() - self.drag_pos)
            a0.accept()

    # --- 置顶切换逻辑 ---
    def toggle_pin(self):
        self.is_pinned = not self.is_pinned

        # 重新获取当前窗口的 Flag 以防覆盖其他设置
        flags = self.windowFlags()

        if self.is_pinned:
            # 开启置顶
            flags |= Qt.WindowType.WindowStaysOnTopHint
            self.setWindowFlags(flags)
            self.btn_pin.setToolTip("取消置顶")
            self.btn_pin.setStyleSheet("""
                QPushButton { background: rgba(255,255,255,120); color: #2d3436; font-size: 16px; border-radius: 14px; }
                QPushButton:hover { background: rgba(255,255,255,180); }
            """)
        else:
            # 取消置顶
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
            self.setWindowFlags(flags)
            self.btn_pin.setToolTip("置顶窗口")
            self.btn_pin.setStyleSheet("""
                QPushButton { background: transparent; color: #2d3436; font-size: 16px; border-radius: 14px; }
                QPushButton:hover { background: rgba(255,255,255,100); }
            """)

        self.show()  # 更新窗口状态必须调用show

    # --- 菜单与历史记录管理 ---
    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return []

    def save_history(self):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False)

    def show_playlist_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: rgba(240, 248, 255, 240);
                border-radius: 10px;
                border: 1px solid #74b9ff;
                padding: 5px;
            }
        """)

        for path in self.history:
            folder_name = os.path.basename(path)
            action = QWidgetAction(menu)
            item_widget = PlaylistItem(
                path, folder_name, self.handle_menu_load, self.handle_menu_delete
            )
            action.setDefaultWidget(item_widget)
            menu.addAction(action)

        if self.history:
            menu.addSeparator()

        add_action = QAction("➕ 添加新文件夹", menu)
        add_action.triggered.connect(self.add_new_folder)
        menu.addAction(add_action)

        menu.exec(self.btn_playlist.mapToGlobal(QPoint(0, self.btn_playlist.height())))

    def handle_menu_load(self, folder_path):
        if os.path.exists(folder_path):
            self.load_playlist(folder_path)
            popup = QApplication.activePopupWidget()
            if popup:
                popup.close()
        else:
            self.reset_label(" ❌ 文件夹失效")
            self.handle_menu_delete(folder_path)

    def handle_menu_delete(self, folder_path):
        if folder_path in self.history:
            self.history.remove(folder_path)
            self.save_history()
        popup = QApplication.activePopupWidget()
        if popup:
            popup.close()

    def add_new_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "选择包含音乐的文件夹")
        if not folder_path:
            return

        if folder_path in self.history:
            self.history.remove(folder_path)
        self.history.insert(0, folder_path)
        self.history = self.history[:10]
        self.save_history()
        self.load_playlist(folder_path)

    # --- 播放控制 ---
    def load_playlist(self, folder_path):
        supported_formats = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma")
        self.playlist = [
            os.path.join(root, f)
            for root, _, files in os.walk(folder_path)
            for f in files
            if f.lower().endswith(supported_formats)
        ]

        if not self.playlist:
            self.reset_label(" ⚠️ 目录下无音乐")
            self.player.stop()
            self.btn_play.setIcon(QIcon("icons/play.svg"))
            return

        self.current_index = (
            random.randint(0, len(self.playlist) - 1) if self.play_mode == "随机" else 0
        )
        self.play_music()

    def play_music(self):
        if not self.playlist:
            return
        track_path = self.playlist[self.current_index]
        self.player.setSource(QUrl.fromLocalFile(track_path))
        self.player.play()

        self.btn_play.setIcon(QIcon("icons/pause.svg"))
        self.btn_play.setStyleSheet("""
            QPushButton#playBtn { background-color: rgba(255, 255, 255, 150); color: #ff7675; border-radius: 20px; font-size: 18px; border: 1px solid rgba(255, 255, 255, 180); }
            QPushButton#playBtn:hover { background-color: rgba(255, 255, 255, 230); border: 1px solid white; }
        """)

        track_name = os.path.splitext(os.path.basename(track_path))[0]
        self.scroll_text_str = f"🎵 {track_name}"
        if len(self.scroll_text_str) > self.display_len:
            self.scroll_text_str += "        "
            self.scroll_pos = 0
            self.scroll_timer.start(350)
            self.track_label.setText(self.scroll_text_str[: self.display_len])
        else:
            self.scroll_timer.stop()
            self.track_label.setText(self.scroll_text_str)

    def scroll_track_name(self):
        if not self.scroll_text_str:
            return
        self.scroll_pos = (self.scroll_pos + 1) % len(self.scroll_text_str)
        display_str = (
            self.scroll_text_str[self.scroll_pos :]
            + self.scroll_text_str[: self.scroll_pos]
        )
        self.track_label.setText(display_str[: self.display_len])

    def reset_label(self, text):
        self.scroll_timer.stop()
        self.scroll_text_str = ""
        self.track_label.setText(text)

    def toggle_play(self):
        if not self.playlist:
            return
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.btn_play.setIcon(QIcon("icons/play.svg"))
            self.btn_play.setStyleSheet("""
                QPushButton#playBtn { background-color: rgba(255, 255, 255, 150); color: #ff9eaa; border-radius: 20px; font-size: 18px; border: 1px solid rgba(255, 255, 255, 180); }
                QPushButton#playBtn:hover { background-color: rgba(255, 255, 255, 230); border: 1px solid white; }
            """)
        else:
            if self.player.playbackState() == QMediaPlayer.PlaybackState.PausedState:
                self.player.play()
                self.btn_play.setIcon(QIcon("icons/pause.svg"))
                self.btn_play.setStyleSheet("""
                    QPushButton#playBtn { background-color: rgba(255, 255, 255, 150); color: #ff7675; border-radius: 20px; font-size: 18px; border: 1px solid rgba(255, 255, 255, 180); }
                    QPushButton#playBtn:hover { background-color: rgba(255, 255, 255, 230); border: 1px solid white; }
                """)
            else:
                self.play_music()

    def next_track(self):
        if not self.playlist:
            return
        self.current_index = (
            random.randint(0, len(self.playlist) - 1)
            if self.play_mode == "随机"
            else (self.current_index + 1) % len(self.playlist)
        )
        self.play_music()

    def prev_track(self):
        if not self.playlist:
            return
        self.current_index = (
            random.randint(0, len(self.playlist) - 1)
            if self.play_mode == "随机"
            else (self.current_index - 1) % len(self.playlist)
        )
        self.play_music()

    def toggle_mode(self):
        self.play_mode = "随机" if self.play_mode == "顺序" else "顺序"
        icon_name = "random.svg" if self.play_mode == "随机" else "loop.svg"
        self.btn_mode.setIcon(QIcon(f"icons/{icon_name}"))

    def check_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next_track()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = MiniTabPlayer()
    player.show()
    sys.exit(app.exec())
