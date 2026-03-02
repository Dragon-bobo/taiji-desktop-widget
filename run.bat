@echo off
chcp 65001 >nul
echo ========================================
echo 太极桌面灵宠 - 运行脚本
echo ========================================
echo.

rem 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python。请先安装Python 3.10或更高版本。
    pause
    exit /b 1
)

rem 检查依赖是否安装
echo 检查依赖...
pip list | findstr "PyQt5 psutil pywin32" >nul 2>&1
if errorlevel 1 (
    echo 安装依赖...
    pip install PyQt5 psutil pywin32
    if errorlevel 1 (
        echo 错误: 安装依赖失败。
        pause
        exit /b 1
    )
)

echo 启动太极桌面灵宠...
python taiji.py

pause