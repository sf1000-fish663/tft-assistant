"""
打包脚本 - 生成可执行文件
用于网吧环境, 无需安装Python
"""

import PyInstaller.__main__
import os
import shutil
import sys


def build_lite_version():
    """打包轻量版"""
    print("=" * 50)
    print("正在打包云顶之弈辅助工具 - 轻量版")
    print("=" * 50)
    
    # 清理旧构建
    if os.path.exists("build"):
        shutil.rmtree("build")
    if os.path.exists("dist"):
        shutil.rmtree("dist")
    
    # PyInstaller参数
    args = [
        "tft_assistant_lite.py",
        "--name=TFT助手-轻量版",
        "--onefile",
        "--windowed",
        "--icon=NONE",
        "--add-data=offline_data.json;.",
        "--hidden-import=cv2",
        "--hidden-import=numpy",
        "--hidden-import=keyboard",
    ]
    
    print("\n打包参数:")
    for arg in args:
        print(f"  {arg}")
    
    print("\n开始打包...")
    PyInstaller.__main__.run(args)
    
    print("\n✓ 打包完成!")
    print("输出文件: dist/TFT助手-轻量版.exe")


def build_full_version():
    """打包完整版"""
    print("=" * 50)
    print("正在打包云顶之弈辅助工具 - 完整版")
    print("=" * 50)
    
    # 清理旧构建
    if os.path.exists("build"):
        shutil.rmtree("build")
    if os.path.exists("dist"):
        shutil.rmtree("dist")
    
    # PyInstaller参数
    args = [
        "tft_assistant.py",
        "--name=TFT助手-完整版",
        "--onefile",
        "--windowed",
        "--icon=NONE",
        "--add-data=tft_data_parser.py;.",
        "--add-data=offline_data.json;.",
        "--hidden-import=cv2",
        "--hidden-import=numpy",
        "--hidden-import=pyautogui",
        "--hidden-import=pytesseract",
        "--hidden-import=keyboard",
        "--hidden-import=PIL",
        "--hidden-import=requests",
    ]
    
    print("\n打包参数:")
    for arg in args:
        print(f"  {arg}")
    
    print("\n开始打包...")
    PyInstaller.__main__.run(args)
    
    print("\n✓ 打包完成!")
    print("输出文件: dist/TFT助手-完整版.exe")


def create_portable_package():
    """创建便携版包"""
    print("=" * 50)
    print("正在创建便携版包")
    print("=" * 50)
    
    package_dir = "TFT助手便携版"
    
    # 创建目录
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    os.makedirs(package_dir)
    
    # 复制文件
    files_to_copy = [
        ("tft_assistant_lite.py", "tft_assistant_lite.py"),
        ("offline_data.json", "offline_data.json"),
        ("requirements.txt", "requirements.txt"),
    ]
    
    for src, dst in files_to_copy:
        if os.path.exists(src):
            shutil.copy(src, os.path.join(package_dir, dst))
    
    # 创建启动脚本
    with open(os.path.join(package_dir, "启动.bat"), 'w', encoding='utf-8') as f:
        f.write("@echo off\n")
        f.write("chcp 65001\n")
        f.write("echo 正在启动云顶之弈助手...\n")
        f.write("python tft_assistant_lite.py\n")
        f.write("pause\n")
    
    # 创建说明文件
    with open(os.path.join(package_dir, "使用说明.txt"), 'w', encoding='utf-8') as f:
        f.write("云顶之弈S16辅助工具 - 便携版\n")
        f.write("=" * 50 + "\n\n")
        f.write("【使用方法】\n")
        f.write("1. 确保已安装Python 3.8+\n")
        f.write("2. 双击'启动.bat'运行\n")
        f.write("3. 首次使用需安装依赖:\n")
        f.write("   pip install -r requirements.txt\n\n")
        f.write("【热键说明】\n")
        f.write("  Num7 - 输入金币\n")
        f.write("  Num8 - 输入等级\n")
        f.write("  Num9 - 输入商店弈子\n")
        f.write("  Num- - 清空商店\n")
        f.write("  NumLock - 暂停/继续\n")
        f.write("  Num. - 退出\n\n")
        f.write("【注意事项】\n")
        f.write("- 本工具为纯提示版本, 不会自动操作游戏\n")
        f.write("- 建议在窗口模式下使用\n")
        f.write("- 游戏分辨率需设置为1920x1080\n")
    
    print(f"\n✓ 便携版包已创建: {package_dir}/")


if __name__ == "__main__":
    print("云顶之弈辅助工具 - 打包脚本")
    print("=" * 50)
    print("\n选择打包方式:")
    print("1. 轻量版EXE (推荐, 无需Python)")
    print("2. 完整版EXE (含OCR, 文件较大)")
    print("3. 便携版包 (需Python环境)")
    print("4. 全部打包")
    
    choice = input("\n选择 (1-4): ").strip()
    
    if choice == "1":
        build_lite_version()
    elif choice == "2":
        build_full_version()
    elif choice == "3":
        create_portable_package()
    elif choice == "4":
        build_lite_version()
        build_full_version()
        create_portable_package()
    else:
        print("无效选择")
        sys.exit(1)
