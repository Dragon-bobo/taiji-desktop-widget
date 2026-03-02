# 太极桌面灵宠 - 打包脚本 (PowerShell版本)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "太极桌面灵宠 - 打包脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# [1/3] 清理旧的打包文件
Write-Host "[1/3] 清理旧的打包文件..." -ForegroundColor Yellow
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
}
Write-Host "清理完成" -ForegroundColor Green
Write-Host ""

# [2/3] 开始打包
Write-Host "[2/3] 开始打包..." -ForegroundColor Yellow
pyinstaller taiji.spec
if ($LASTEXITCODE -ne 0) {
    Write-Host "打包失败！" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}
Write-Host "打包完成" -ForegroundColor Green
Write-Host ""

# [3/3] 复制图片文件到打包目录
Write-Host "[3/3] 复制图片文件到打包目录..." -ForegroundColor Yellow
Copy-Item "taiji_pet.png" "dist\taiji\" -Force
if ($LASTEXITCODE -ne 0) {
    Write-Host "复制图片失败！" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}
Write-Host "复制完成" -ForegroundColor Green
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "打包成功！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "输出目录: dist\taiji\" -ForegroundColor White
Write-Host "主程序: taiji.exe" -ForegroundColor White
Write-Host "图片文件: taiji_pet.png" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "支持平台: Windows 7 / Windows 10 / Windows 11" -ForegroundColor White
Write-Host ""

Read-Host "按回车键退出"
