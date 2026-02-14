@echo off
chcp 65001 >nul
echo 正在启动会计记账软件...
"C:\Users\Administrator\AppData\Local\Programs\Python\Python314\python.exe" accounting_app.py
if errorlevel 1 (
    echo.
    echo 启动失败！请确保已安装Python 3.x
    pause
)
