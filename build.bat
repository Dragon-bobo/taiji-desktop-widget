@echo off
chcp 65001 >nul
echo ========================================
echo 太极桌面灵宠 - 打包脚本
echo ========================================
echo.

echo [1/3] 清理旧的打包文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo 清理完成
echo.

echo [2/3] 开始打包...
pyinstaller taiji.spec
if errorlevel 1 (
    echo 打包失败！
    pause
    exit /b 1
)
echo 打包完成
echo.

echo [3/3] 复制图片文件到打包目录...
copy /y taiji_pet.png dist\taiji\ >nul
if errorlevel 1 (
    echo 复制图片失败！
    pause
    exit /b 1
)
echo 复制完成
echo.

echo ========================================
echo 打包成功！
echo 输出目录: dist\taiji\
echo 主程序: taiji.exe
echo 图片文件: taiji_pet.png
echo ========================================
echo.
echo 支持平台: Windows 7 / Windows 10 / Windows 11
echo.

pause
