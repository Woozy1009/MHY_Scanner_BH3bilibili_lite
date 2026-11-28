# 崩坏3 B服扫码登录器

纯 Python 实现的崩坏3 Bilibili 渠道服扫码登录工具，基于AI工具精简上游项目。

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Windows 10/11 (主要测试平台)

### 安装依赖
```bash
pip install -r requirements.txt
```

## 📦 项目结构
```
MHY_Scanner_BH3bilibili_lite/
├── main.py              # 主程序入口
├── bsgamesdk.py         # B站游戏SDK登录模块
├── mihoyosdk.py         # 米哈游SDK模块 (扫码确认)
├── rsacr.py             # RSA加密模块
├── loginDialog.py       # 登录对话框
├── mainWindow.py        # 主窗口UI (含扫码动画 ScanFrame)
├── network.py           # 网络请求封装
├── config.json          # 配置文件 (打包版首跑自动生成于 exe 同目录)
├── MHY_Scanner.ico      # 统一图标文件
├── templates/           # Flask模板 (验证码页面)
│   ├── index.html
│   └── geetest.html
├── requirements.txt     # Python依赖
├── BH3ScannerLite.spec  # PyInstaller spec 文件
├── build.py             # 一键打包脚本 (瘦身版)
└── README.md            # 说明文档
```

## 🙏 致谢与参考
本项目参考了以下优秀开源项目：
- [DSVVA/MHY_Scanner](https://github.com/DSVVA/MHY_Scanner) - C++ 版扫码器，版本获取/扫码确认逻辑参考
- [DSVVA/KuRo_Scanner](https://github.com/DSVVA/KuRo_Scanner) - 库街区扫码器
- [HonkaiScanner/bh3_login_simulation-memories](https://github.com/HonkaiScanner/bh3_login_simulation-memories) - Android 版登录模拟
- [scannerHelper-memories](https://github.com/...) - Python 版扫码助手核心逻辑

## ⚠️ 免责声明
- 仅供学习研究使用，请勿用于商业用途
- 使用前请确保遵守相关服务条款
- 由使用不当造成的后果由使用者自行承担

## 📄 许可证
MIT License
