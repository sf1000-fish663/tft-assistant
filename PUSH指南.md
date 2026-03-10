# GitHub Push 指南

## 第一步：创建GitHub仓库

1. 打开 https://github.com/new
2. 填写信息：
   - **Repository name**: `tft-assistant`
   - **Description**: 云顶之弈S16辅助工具
   - **Public** (勾选)
   - **Add a README file** (不要勾选，我们已有README)
3. 点击 **Create repository**

## 第二步：Push代码到GitHub

打开CMD或PowerShell，执行以下命令：

```bash
# 进入代码目录
cd C:\Users\expd\Downloads\tft_github

# 初始化Git仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: TFT Assistant S16"

# 添加远程仓库（把 你的用户名 换成你的GitHub用户名）
git remote add origin https://github.com/你的用户名/tft-assistant.git

# Push到GitHub
git push -u origin main
```

如果提示输入用户名密码，输入你的GitHub账号和密码（或Token）。

## 第三步：等待自动打包

Push完成后：

1. 打开你的GitHub仓库页面
2. 点击 **Actions** 标签
3. 你会看到 "Build TFT Assistant EXE" 正在运行
4. 等待约2-3分钟，直到显示绿色 ✓

## 第四步：下载EXE

打包完成后：

### 方法1：从Releases下载（推荐）

1. 点击仓库页面的 **Releases**（右侧）
2. 点击最新的版本（如 v1）
3. 下载 Assets 中的EXE文件：
   - `TFT助手-完整版.exe`
   - `TFT助手-轻量版.exe`
   - `TFT助手-极简版.exe`

### 方法2：从Artifacts下载

1. 点击 **Actions** 标签
2. 点击最新完成的 workflow
3. 页面底部找到 **Artifacts**
4. 点击下载 `TFT-Assistant-All-Versions`

## 常见问题

### Q: git命令不存在？

下载安装Git：https://git-scm.com/download/win

### Q: Push被拒绝？

可能是GitHub不再支持密码登录，需要使用Token：

1. 打开 https://github.com/settings/tokens
2. 点击 **Generate new token (classic)**
3. 勾选 **repo** 权限
4. 生成Token后复制
5. Push时用这个Token代替密码

### Q: 如何更新代码后重新打包？

```bash
# 修改代码后
git add .
git commit -m "Update: xxx"
git push

# GitHub Actions会自动重新打包
```

### Q: 打包失败了？

1. 点击 **Actions** 查看失败原因
2. 检查 `.github/workflows/build-full.yml` 文件是否正确
3. 常见问题：文件路径错误、依赖版本冲突

## 完整流程图

```
创建GitHub仓库
     ↓
Push代码
     ↓
GitHub Actions自动打包
     ↓
下载EXE文件
     ↓
双击运行！
```

## 需要帮助？

如果遇到问题：
1. 检查GitHub Actions日志
2. 确认所有文件都已Push
3. 检查workflow文件语法

---

**打包完成后，EXE文件可以直接在任意Windows电脑上运行，无需Python环境！**
