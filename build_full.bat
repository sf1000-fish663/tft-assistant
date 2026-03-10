@echo off
chcp 65001 >nul
title TFT助手 - 完整版打包

echo ========================================
echo    TFT助手 - 完整版打包脚本
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python!
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)

echo [√] Python已安装

:: 检查PyInstaller
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo [!] PyInstaller未安装，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller安装失败!
        echo 请检查网络连接或手动安装:
        echo   pip install pyinstaller
        pause
        exit /b 1
    )
)

echo [√] PyInstaller已安装

:: 检查依赖
echo.
echo 正在检查依赖...
pip show opencv-python >nul 2>&1
if errorlevel 1 (
    echo [!] 依赖未完全安装，正在安装...
    pip install -r requirements.txt
)

echo [√] 依赖检查完成

:: 清理旧构建
echo.
echo 正在清理旧构建...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

:: 打包完整版
echo.
echo ========================================
echo    正在打包完整版...
echo ========================================
echo.

pyinstaller --onefile --windowed --name="TFT助手-完整版" ^
    --add-data="tft_data_parser.py;." ^
    --add-data="offline_data.json;." ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=pyautogui ^
    --hidden-import=pytesseract ^
    --hidden-import=keyboard ^
    --hidden-import=PIL ^
    --hidden-import=requests ^
    tft_assistant.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败!
    pause
    exit /b 1
)

echo.
echo ========================================
echo    打包成功!
echo ========================================
echo.
echo 输出文件: dist\TFT助手-完整版.exe
echo.
echo 文件大小:
dir "dist\TFT助手-完整版.exe" /-c | findstr "TFT助手"
echo.

:: 询问是否继续打包其他版本
set /p continue="是否继续打包轻量版? (y/n): "
if /i "%continue%"=="y" goto build_lite
goto end

:build_lite
echo.
echo ========================================
echo    正在打包轻量版...
echo ========================================
echo.

pyinstaller --onefile --windowed --name="TFT助手-轻量版" ^
    --add-data="offline_data.json;." ^
    --hidden-import=cv2 ^
    --hidden-import=numpy ^
    --hidden-import=keyboard ^
    tft_assistant_lite.py

if errorlevel 1 (
    echo.
    echo [警告] 轻量版打包失败，但完整版已成功
) else (
    echo.
    echo [√] 轻量版打包成功!
    echo 输出文件: dist\TFT助手-轻量版.exe
)

:build_simple
set /p continue2="是否继续打包极简版? (y/n): "
if /i "%continue2%"=="y" goto build_simple_continue
goto finish

:build_simple_continue
echo.
echo ========================================
echo    正在打包极简版...
echo ========================================
echo.

pyinstaller --onefile --windowed --name="TFT助手-极简版" ^
    tft_helper_simple.py

if errorlevel 1 (
    echo.
    echo [警告] 极简版打包失败
) else (
    echo.
    echo [√] 极简版打包成功!
    echo 输出文件: dist\TFT助手-极简版.exe
)

:finish
echo.
echo ========================================
echo    所有打包完成!
echo ========================================
echo.
echo 输出目录: dist\
dir dist\*.exe /b
echo.

:end
echo 按任意键退出...
pause >nul
