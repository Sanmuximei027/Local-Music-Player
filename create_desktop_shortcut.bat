@echo off
chcp 65001 >nul
echo 正在为您创建 Local Music Player 的桌面快捷方式...

REM 获取当前批处理文件所在目录
set "SCRIPT_DIR=%~dp0"
REM 去除最后的反斜杠
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

set "TARGET_SCRIPT=%SCRIPT_DIR%\mini_player.py"
set "SHORTCUT_PATH=%USERPROFILE%\Desktop\Local Music Player.lnk"

REM 创建一个临时的 VBS 脚本来生成快捷方式
set "VBS_SCRIPT=%temp%\CreateShortcut.vbs"

echo Set oWS = WScript.CreateObject("WScript.Shell") > "%VBS_SCRIPT%"
echo sLinkFile = "%SHORTCUT_PATH%" >> "%VBS_SCRIPT%"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%VBS_SCRIPT%"
REM 使用 pythonw.exe 运行，这样就不会有黑色的命令行窗口
echo oLink.TargetPath = "pythonw.exe" >> "%VBS_SCRIPT%"
echo oLink.Arguments = """" ^& "%TARGET_SCRIPT%" ^& """" >> "%VBS_SCRIPT%"
echo oLink.WorkingDirectory = "%SCRIPT_DIR%" >> "%VBS_SCRIPT%"
echo oLink.Description = "Local Music Player (Developer Mode)" >> "%VBS_SCRIPT%"
REM 可以在这里指定一个 .ico 图标文件路径。如果您在 icons 文件夹放了一个 app.ico，就去掉下一行的注释
echo oLink.IconLocation = "%SCRIPT_DIR%\icons\app.ico" >> "%VBS_SCRIPT%"
echo oLink.Save >> "%VBS_SCRIPT%"

REM 执行 VBS 脚本
cscript /nologo "%VBS_SCRIPT%"

REM 删除临时的 VBS 脚本
del "%VBS_SCRIPT%"

echo.
echo 创建成功！快捷方式已生成在您的桌面上：Local Music Player
echo (注：双击快捷方式将无终端黑框后台启动程序)
echo.
pause
