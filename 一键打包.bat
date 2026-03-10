@echo off
chcp 65001 >nul
title TFT助手一键打包

echo ========================================
echo    TFT助手一键打包
echo ========================================
echo.
echo 请选择要打包的版本:
echo.
echo 1. 完整版 (自动OCR识别，~80MB)
echo 2. 轻量版 (手动输入，~50MB)
echo 3. 极简版 (命令行，~15MB)
echo 4. 全部打包
echo 0. 退出
echo.

set /p choice="选择 (0-4): "

if "%choice%"=="1" goto full
if "%choice%"=="2" goto lite
if "%choice%"=="3" goto simple
if "%choice%"=="4" goto all
if "%choice%"=="0" exit
goto end

:full
echo.
echo 正在打包完整版...
pyinstaller --onefile --windowed --name="TFT助手-完整版" --add-data="tft_data_parser.py;." --add-data="offline_data.json;." --hidden-import=cv2 --hidden-import=numpy --hidden-import=pyautogui --hidden-import=pytesseract --hidden-import=keyboard --hidden-import=PIL --hidden-import=requests tft_assistant.py
echo.
echo [√] 打包完成: dist\TFT助手-完整版.exe
goto end

:lite
echo.
echo 正在打包轻量版...
pyinstaller --onefile --windowed --name="TFT助手-轻量版" --add-data="offline_data.json;." --hidden-import=cv2 --hidden-import=numpy --hidden-import=keyboard tft_assistant_lite.py
echo.
echo [√] 打包完成: dist\TFT助手-轻量版.exe
goto end

:simple
echo.
echo 正在打包极简版...
pyinstaller --onefile --windowed --name="TFT助手-极简版" tft_helper_simple.py
echo.
echo [√] 打包完成: dist\TFT助手-极简版.exe
goto end

:all
echo.
echo 正在打包全部版本...
echo.
echo [1/3] 完整版...
pyinstaller --onefile --windowed --name="TFT助手-完整版" --add-data="tft_data_parser.py;." --add-data="offline_data.json;." --hidden-import=cv2 --hidden-import=numpy --hidden-import=pyautogui --hidden-import=pytesseract --hidden-import=keyboard --hidden-import=PIL --hidden-import=requests tft_assistant.py
echo.
echo [2/3] 轻量版...
pyinstaller --onefile --windowed --name="TFT助手-轻量版" --add-data="offline_data.json;." --hidden-import=cv2 --hidden-import=numpy --hidden-import=keyboard tft_assistant_lite.py
echo.
echo [3/3] 极简版...
pyinstaller --onefile --windowed --name="TFT助手-极简版" tft_helper_simple.py
echo.
echo ========================================
echo [√] 全部打包完成!
echo ========================================
dir dist\*.exe /b
goto end

:end
echo.
pause
