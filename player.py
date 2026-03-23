import os
import random
import tkinter as tk
from tkinter import filedialog, messagebox
import pygame

# 音乐结束事件
TRACK_END = pygame.USEREVENT + 1


class SimpleMusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("极简本地音乐播放器")
        self.root.geometry("400x250")
        self.root.resizable(False, False)

        # 初始化 pygame 音频模块
        pygame.init()
        pygame.mixer.init()
        pygame.mixer.music.set_endevent(TRACK_END)

        self.playlist = []
        self.current_index = 0
        self.play_mode = tk.StringVar(value="顺序播放")
        self.play_btn_text = tk.StringVar(value="播放")

        self.setup_ui()
        self.check_events()

    def setup_ui(self):
        # 顶部区域 - 控制
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=20)

        tk.Button(
            top_frame, text="选择文件夹", command=self.load_folder, width=12
        ).pack(side=tk.LEFT, padx=10)
        tk.Button(
            top_frame, textvariable=self.play_mode, command=self.toggle_mode, width=12
        ).pack(side=tk.LEFT, padx=10)

        # 中部区域 - 状态显示
        self.track_label = tk.Label(
            self.root,
            text="暂无播放曲目，请先选择文件夹",
            font=("微软雅黑", 12),
            fg="#333",
            wraplength=350,
            justify="center",
        )
        self.track_label.pack(pady=30)

        # 底部区域 - 播放控制
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(pady=10)

        tk.Button(bottom_frame, text="上一首", command=self.prev_track, width=8).pack(
            side=tk.LEFT, padx=10
        )
        tk.Button(
            bottom_frame,
            textvariable=self.play_btn_text,
            command=self.toggle_play,
            width=8,
        ).pack(side=tk.LEFT, padx=10)
        tk.Button(bottom_frame, text="下一首", command=self.next_track, width=8).pack(
            side=tk.LEFT, padx=10
        )

    def load_folder(self):
        folder_path = filedialog.askdirectory(title="选择包含音乐的文件夹")
        if not folder_path:
            return

        supported_formats = (".mp3", ".wav", ".ogg")
        self.playlist = []
        # 递归扫描文件夹内的音频文件
        for root_dir, _, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(supported_formats):
                    self.playlist.append(os.path.join(root_dir, file))

        if not self.playlist:
            messagebox.showinfo(
                "提示", "所选文件夹内未找到支持的音频文件 (mp3, wav, ogg)"
            )
            self.track_label.config(text="未找到音乐")
            return

        self.current_index = 0
        self.play_music()

    def toggle_mode(self):
        if self.play_mode.get() == "顺序播放":
            self.play_mode.set("随机播放")
        else:
            self.play_mode.set("顺序播放")

    def toggle_play(self):
        if not self.playlist:
            return

        if pygame.mixer.music.get_busy():
            # 正在播放，则暂停
            pygame.mixer.music.pause()
            self.play_btn_text.set("继续")
        else:
            # 判断是暂停状态还是停止状态
            if self.play_btn_text.get() == "继续":
                pygame.mixer.music.unpause()
                self.play_btn_text.set("暂停")
            else:
                self.play_music()

    def play_music(self):
        if not self.playlist:
            return

        try:
            track_path = self.playlist[self.current_index]
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.play()

            self.play_btn_text.set("暂停")
            track_name = os.path.basename(track_path)
            self.track_label.config(text=f"正在播放:\n{track_name}")
        except Exception as e:
            print(f"播放出错: {e}")
            self.next_track()  # 如果这首歌损坏，自动播放下一首

    def next_track(self):
        if not self.playlist:
            return

        if self.play_mode.get() == "随机播放":
            self.current_index = random.randint(0, max(0, len(self.playlist) - 1))
        else:
            self.current_index = (self.current_index + 1) % len(self.playlist)
        self.play_music()

    def prev_track(self):
        if not self.playlist:
            return

        if self.play_mode.get() == "随机播放":
            self.current_index = random.randint(0, max(0, len(self.playlist) - 1))
        else:
            self.current_index = (self.current_index - 1) % len(self.playlist)
        self.play_music()

    def check_events(self):
        # 轮询 pygame 事件，捕获音乐结束事件
        for event in pygame.event.get():
            if event.type == TRACK_END:
                self.next_track()
        # 每 100 毫秒检查一次
        self.root.after(100, self.check_events)


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleMusicPlayer(root)
    root.mainloop()
