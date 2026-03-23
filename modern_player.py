import os
import random
import customtkinter as ctk
import pygame

# 音乐结束事件
TRACK_END = pygame.USEREVENT + 1


class ModernMusicPlayer(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 配置窗口
        self.title("极简本地音乐播放器")
        self.geometry("450x300")
        self.resizable(False, False)

        # 统一主题颜色
        ctk.set_appearance_mode("Dark")  # 暗色模式
        ctk.set_default_color_theme("blue")  # 主题色

        # 初始化音频模块
        pygame.init()
        pygame.mixer.init()
        pygame.mixer.music.set_endevent(TRACK_END)

        self.playlist = []
        self.current_index = 0
        self.play_mode = "顺序播放"
        self.is_playing = False

        self.setup_ui()
        self.check_events()

    def setup_ui(self):
        # 顶部区域 - 控制按钮
        self.top_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.top_frame.pack(pady=20, padx=20, fill="x")

        self.btn_load = ctk.CTkButton(
            self.top_frame,
            text="选择文件夹",
            command=self.load_folder,
            width=120,
            height=35,
        )
        self.btn_load.pack(side="left", padx=10)

        self.btn_mode = ctk.CTkButton(
            self.top_frame,
            text=self.play_mode,
            command=self.toggle_mode,
            width=120,
            height=35,
            fg_color="#4a4a4a",
            hover_color="#3a3a3a",
        )
        self.btn_mode.pack(side="right", padx=10)

        # 中部区域 - 状态显示面板
        self.status_frame = ctk.CTkFrame(self, corner_radius=15)
        self.status_frame.pack(pady=10, padx=20, fill="both", expand=True)

        self.track_label = ctk.CTkLabel(
            self.status_frame,
            text="尚未选择文件夹",
            font=ctk.CTkFont(family="Microsoft YaHei", size=14, weight="bold"),
            wraplength=350,
            justify="center",
        )
        self.track_label.pack(expand=True, pady=10)

        # 底部区域 - 播放控制
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.pack(pady=20, padx=20, fill="x")

        self.btn_prev = ctk.CTkButton(
            self.bottom_frame,
            text="上一首",
            command=self.prev_track,
            width=80,
            height=35,
            fg_color="#333",
            hover_color="#222",
        )
        self.btn_prev.pack(side="left", expand=True)

        self.btn_play = ctk.CTkButton(
            self.bottom_frame,
            text="播放",
            command=self.toggle_play,
            width=100,
            height=40,
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.btn_play.pack(side="left", expand=True)

        self.btn_next = ctk.CTkButton(
            self.bottom_frame,
            text="下一首",
            command=self.next_track,
            width=80,
            height=35,
            fg_color="#333",
            hover_color="#222",
        )
        self.btn_next.pack(side="left", expand=True)

    def load_folder(self):
        folder_path = ctk.filedialog.askdirectory(title="选择包含音乐的文件夹")
        if not folder_path:
            return

        # 支持的标准音频格式
        supported_formats = (".mp3", ".wav", ".ogg", ".flac")
        self.playlist = []

        for root_dir, _, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(supported_formats):
                    self.playlist.append(os.path.join(root_dir, file))

        if not self.playlist:
            self.track_label.configure(
                text="未找到支持的音乐\n(仅支持 mp3, wav, ogg, flac)"
            )
            return

        self.current_index = 0
        self.play_music()

    def toggle_mode(self):
        self.play_mode = "随机播放" if self.play_mode == "顺序播放" else "顺序播放"
        self.btn_mode.configure(text=self.play_mode)

    def toggle_play(self):
        if not self.playlist:
            return

        if pygame.mixer.music.get_busy() and self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False
            self.btn_play.configure(text="继续")
        else:
            if not self.is_playing and pygame.mixer.music.get_pos() > 0:
                pygame.mixer.music.unpause()
                self.is_playing = True
                self.btn_play.configure(text="暂停")
            else:
                self.play_music()

    def play_music(self):
        if not self.playlist:
            return

        try:
            track_path = self.playlist[self.current_index]
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.play()

            self.is_playing = True
            self.btn_play.configure(text="暂停")

            # 显示文件名并去掉后缀
            track_name = os.path.basename(track_path)
            name_without_ext = os.path.splitext(track_name)[0]

            # 缩短超长文件名
            if len(name_without_ext) > 35:
                name_without_ext = name_without_ext[:32] + "..."

            self.track_label.configure(text=f"正在播放:\n\n{name_without_ext}")
        except Exception as e:
            print(f"播放出错: {e}")
            self.next_track()  # 出错自动跳过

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

    def check_events(self):
        # 轮询 pygame 事件，捕获音乐结束事件自动切歌
        for event in pygame.event.get():
            if event.type == TRACK_END:
                self.next_track()
        # 每 100 毫秒检查一次
        self.after(100, self.check_events)


if __name__ == "__main__":
    app = ModernMusicPlayer()
    app.mainloop()
