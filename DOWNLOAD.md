# TFT助手 - 下载页面

## 直接下载EXE（自动打包）

### GitHub Actions 自动构建

每次代码更新都会自动打包，下载最新版本：

**📥 下载地址**: https://github.com/[你的用户名]/tft-assistant/releases/latest

### 版本说明

| 文件名 | 大小 | 功能 | 适用场景 |
|--------|------|------|----------|
| `TFT助手-完整版.exe` | ~80MB | 自动OCR识别屏幕 | 家用电脑 |
| `TFT助手-轻量版.exe` | ~50MB | 手动输入，有覆盖层 | 网吧推荐 |
| `TFT助手-极简版.exe` | ~15MB | 命令行交互 | 低配置电脑 |

---

## 手动打包（如果你有Python环境）

### 完整版打包

```bash
# 1. 安装依赖
pip install pyinstaller
pip install -r requirements.txt

# 2. 打包完整版（包含OCR）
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

# 3. 输出在 dist/TFT助手-完整版.exe
```

### 轻量版打包

```bash
pyinstaller --onefile --windowed --name="TFT助手-轻量版" ^
  --add-data="offline_data.json;." ^
  --hidden-import=cv2 ^
  --hidden-import=numpy ^
  --hidden-import=keyboard ^
  tft_assistant_lite.py
```

### 极简版打包

```bash
pyinstaller --onefile --windowed --name="TFT助手-极简版" ^
  tft_helper_simple.py
```

---

## 文件清单

打包需要以下文件：

```
tft_assistant/
├── tft_assistant.py          # 完整版主程序
├── tft_assistant_lite.py     # 轻量版主程序
├── tft_helper_simple.py      # 极简版主程序
├── tft_data_parser.py        # 数据解析模块
├── offline_data.json         # 离线数据
└── requirements.txt          # 依赖列表
```

---

## 使用说明

### 完整版

1. 双击 `TFT助手-完整版.exe`
2. 工具自动识别屏幕上的金币、等级、商店
3. 覆盖层显示推荐弈子
4. 热键控制：
   - `Num Lock` - 暂停/继续
   - `Num 0` - 手动扫描
   - `Num 1` - 显示推荐
   - `Num 2` - 刷新数据
   - `Num 5` - 锁定模式
   - `Num .` - 退出

### 轻量版

1. 双击 `TFT助手-轻量版.exe`
2. 按 `Num 8` 输入当前等级
3. 按 `Num 7` 输入当前金币
4. 按 `Num 9` 输入商店5个弈子
5. 覆盖层显示推荐购买

### 极简版

1. 双击 `TFT助手-极简版.exe`
2. 按菜单提示操作
3. 纯命令行交互

---

## 常见问题

### Q: 杀毒软件报毒？

A: PyInstaller打包的EXE有时会被误报，添加信任即可。本工具开源，可审计代码。

### Q: 完整版无法识别屏幕？

A: 确保：
- 游戏分辨率1920x1080
- 窗口模式或无边框窗口
- 安装Tesseract OCR（完整版需要）

### Q: 文件太大？

A: 因为打包了Python解释器和所有依赖：
- 完整版 ~80MB（含OCR库）
- 轻量版 ~50MB
- 极简版 ~15MB

---

## 更新日志

### v1.0 (2025-01-15)
- 初始版本
- 支持S16赛季
- 三种版本可选
