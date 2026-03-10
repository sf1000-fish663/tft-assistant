# 云顶之弈S16辅助工具

[![Build EXE](https://github.com/你的用户名/tft-assistant/actions/workflows/build-full.yml/badge.svg)](https://github.com/你的用户名/tft-assistant/actions/workflows/build-full.yml)
[![Release](https://img.shields.io/github/v/release/你的用户名/tft-assistant)](https://github.com/你的用户名/tft-assistant/releases)

基于tactics.tools实时数据的云顶之弈S16赛季辅助工具，纯提示版本，安全不封号。

## 📥 直接下载EXE（推荐）

**最新版本下载**: [GitHub Releases](https://github.com/你的用户名/tft-assistant/releases/latest)

| 版本 | 大小 | 功能 | 下载 |
|------|------|------|------|
| **完整版** | ~80MB | 自动OCR识别屏幕 | [下载](https://github.com/你的用户名/tft-assistant/releases/latest) |
| **轻量版** | ~50MB | 手动输入，有覆盖层 | [下载](https://github.com/你的用户名/tft-assistant/releases/latest) |
| **极简版** | ~15MB | 命令行交互 | [下载](https://github.com/你的用户名/tft-assistant/releases/latest) |

## ✨ 功能特点

- 🔄 **实时数据**: 从tactics.tools获取最新阵容数据
- 🧠 **智能推荐**: 根据等级和金币推荐最优拿牌策略
- 🛒 **商店分析**: 实时分析商店弈子，给出购买建议
- 🎒 **装备推荐**: 显示每个弈子的最佳装备搭配
- 🛡️ **纯提示**: 仅显示提示信息，不自动操作游戏
- ⌨️ **热键控制**: 小键盘热键，游戏内随时控制

## 🚀 快速开始

### 完整版使用方法

1. 下载 `TFT助手-完整版.exe`
2. 双击运行
3. 工具自动识别屏幕上的金币、等级、商店
4. 覆盖层显示推荐弈子

**热键**:
- `Num Lock` - 暂停/继续
- `Num 0` - 手动扫描
- `Num 1` - 显示推荐
- `Num 2` - 刷新数据
- `Num 5` - 锁定模式
- `Num .` - 紧急退出

### 轻量版使用方法（推荐网吧）

1. 下载 `TFT助手-轻量版.exe`
2. 双击运行
3. 按 `Num 8` 输入当前等级
4. 按 `Num 7` 输入当前金币
5. 按 `Num 9` 输入商店5个弈子
6. 覆盖层显示推荐购买

## 📁 文件说明

```
tft-assistant/
├── tft_assistant.py          # 完整版主程序
├── tft_assistant_lite.py     # 轻量版主程序
├── tft_helper_simple.py      # 极简版主程序
├── tft_data_parser.py        # 数据解析模块
├── offline_data.json         # 离线数据
├── requirements.txt          # 依赖列表
└── .github/workflows/        # GitHub Actions配置
```

## 🔧 自行打包

如果你有Python环境，可以自行打包：

```bash
# 安装依赖
pip install pyinstaller
pip install -r requirements.txt

# 打包完整版
pyinstaller --onefile --windowed --name="TFT助手-完整版" ^
  --add-data="tft_data_parser.py;." ^
  --add-data="offline_data.json;." ^
  tft_assistant.py

# 输出在 dist/TFT助手-完整版.exe
```

或者双击运行 `一键打包.bat` 选择版本自动打包。

## 🎮 推荐策略

### 各等级拿牌建议

| 等级 | 目标费用 | 策略 |
|------|----------|------|
| 1-4级 | 1-2费 | 拿1费打工 |
| 5-6级 | 2-3费 | 找3费主C |
| 7级 | 3-4费 | D牌追3星 |
| 8级+ | 4-5费 | 找5费大哥 |

### 金币管理

- 拉7级后至少留 **33金币**
- 拉8级后至少留 **33金币**
- 拉9级后至少留 **20金币**

## ⚠️ 注意事项

1. **分辨率**: 请确保游戏分辨率为 **1920x1080**
2. **窗口模式**: 建议使用窗口模式或无边框窗口
3. **完整版需要Tesseract OCR**: 下载地址 https://github.com/UB-Mannheim/tesseract/wiki
4. **安全**: 本工具仅显示提示，不会自动操作游戏

## 📊 数据来源

- **tactics.tools**: https://tactics.tools/zh/units
- **API端点**: `/_next/data/{buildId}/zh/units.json`

## 📝 更新日志

### v1.0 (2025-01-15)
- 初始版本
- 支持S16赛季
- 三种版本可选

## 📄 许可证

MIT License

---

**免责声明**: 本工具仅供学习交流使用，不构成任何游戏操作建议。使用本工具产生的任何后果由用户自行承担。
