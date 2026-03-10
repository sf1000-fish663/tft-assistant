@echo off
chcp 65001 >nul
title 云顶之弈S16辅助工具

echo ========================================
echo    云顶之弈S16辅助工具
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python, 请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [√] Python已安装

:: 检查依赖
echo.
echo 正在检查依赖...
python -c "import cv2, numpy, keyboard" >nul 2>&1
if errorlevel 1 (
    echo [!] 依赖未安装, 正在安装...
    pip install -r requirements.txt -q
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
    echo [√] 依赖安装完成
) else (
    echo [√] 依赖已安装
)

:: 选择版本
:menu
echo.
echo ========================================
echo    选择版本
echo ========================================
echo.
echo 1. 轻量版 (推荐, 手动输入, 适合网吧)
echo 2. 完整版 (自动识别, 需要OCR)
echo 3. 仅更新数据
echo 4. 退出
echo.
set /p choice="选择 (1-4): "

if "%choice%"=="1" goto lite
if "%choice%"=="2" goto full
if "%choice%"=="3" goto update
if "%choice%"=="4" goto exit
goto menu

:lite
echo.
echo 正在启动轻量版...
python tft_assistant_lite.py
goto end

:full
echo.
echo 正在启动完整版...
python tft_assistant.py
goto end

:update
echo.
echo 正在更新数据...
python -c "from tft_data_parser import TFTDataParser; p = TFTDataParser(); p.update_data(); print('数据更新完成')"
pause
goto menu

:exit
exit /b 0

:end
echo.
echo 感谢使用!
pause
