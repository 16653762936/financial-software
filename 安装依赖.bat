@echo off
chcp 65001 >nul
echo 正在安装会计记账软件依赖...
echo 请稍候，这可能需要几分钟时间...

"C:\Users\Administrator\AppData\Local\Programs\Python\Python314\Scripts\pip.exe" install -r requirements.txt

if errorlevel 1 (
    echo.
    echo 安装失败！请确保已安装Python 3.x
    echo 并以管理员身份运行此脚本
    pause
) else (
    echo.
    echo 依赖安装成功！
    echo 您现在可以运行 "启动记账软件.bat" 来启动程序
    pause
)
