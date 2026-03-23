# 本地音乐播放器 (Local Music Player)

<p align="center">
  <img src=".github/assets/screenshot.png" alt="本地音乐播放器效果图" width="800">
</p>

一个使用 Python 和 PyQt6 构建的轻量级、现代化的本地音乐播放器。

## ✨ 特性 (Features)
- 简洁现代的用户界面
- 支持歌单和本地目录管理
- 完整的播放控制（播放、暂停、上一首、下一首、单曲循环/随机播放等模式）
- 自动保存播放历史和状态记忆

## 🛠️ 环境要求 (Requirements)
- Python 3.8 或更高版本
- Windows 操作系统（用于运行桌面快捷方式创建脚本）

## 📦 安装说明 (Installation)

1. 克隆此代码仓库：
   ```bash
   git clone https://github.com/sanmuximei027/Local_Music_Player.git
   cd Local_Music_Player
   ```

2. 一键安装所需的依赖库：
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 使用指南 (Usage)

### 开发者模式 / 源码运行 (推荐)
如果您想在没有后台终端黑框的情况下运行播放器，并且希望在桌面上创建一个方便的快捷方式（带精美图标），只需双击运行项目根目录下的批处理脚本：
- **`create_desktop_shortcut.bat`**

或者，您也可以直接通过 Python 命令行测试运行：
```bash
python mini_player.py
```

## 🤝 参与贡献 (Contributing)
欢迎提交 Pull Request。如果是重大的功能修改，请先提交 Issue 讨论您想要改变的内容。
