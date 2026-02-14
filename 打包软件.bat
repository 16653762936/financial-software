@echo off
chcp 65001 >nul
echo 正在打包会计记账软件...
echo 请稍候，这可能需要几分钟时间...

pyinstaller accounting_app.spec

if errorlevel 1 (
    echo.
    echo 打包失败！请确保已安装PyInstaller
    echo 并以管理员身份运行此脚本
    pause
) else (
    echo.
    echo 打包成功！
    echo 可执行文件位于 dist 目录中
    echo 您可以直接运行 "会计记账软件.exe" 来启动程序
    pause
)
