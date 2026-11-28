# 崩坏3 B服扫码登录器 v1.3

纯 Python 实现的崩坏3 Bilibili 渠道服扫码登录工具。

## 📋 版本更新日志 v1.3

### ✨ 主要修复
1. **修复打包版扫码确认失败问题** - 修正 Flask 模板路径、配置文件路径、SSL 证书打包等问题，解决打包版无法完成扫码登录的核心 Bug。
2. **扫码态 UI 增强** - 登录按钮在扫码阶段变为"返回登录界面"，支持随时中断扫码回输入态；清除按钮恢复原生两态不变。
3. **保存态一键扫码** - 检测到已保存凭证且输入框未改动时，点击登录直接进入扫码监视，无需重输账密。
4. **旧验证码票据自动作废** - 返回登录界面/清除登录时自动清空 `cap` 全局变量，防止下次登录误用旧票据。
5. **扫描线程退役防竞态** - 停止扫描时持有线程引用防止 GC 竞态，关闭窗口时等待旧线程退出。

### 🔧 技术改进
- **路径解析统一**：新增 `get_resource_path()`、`get_config_path()`、`get_template_path()`，完美兼容开发环境与 PyInstaller 打包环境。
- **Flask 模板修复**：打包环境下自动指向 `sys._MEIPASS/templates`，验证码页面正常加载。
- **SSL 证书打包**：引入 `certifi` 并加入 hiddenimports，HTTPS 请求（米哈游/B站 API）不再报 `SSLError`。
- **spec 文件规范化**：移除硬编码绝对路径，改用相对路径，任意机器可直接构建。
- **config.json 分发策略**：打包版首次运行在 exe 同目录自动生成，不含用户敏感信息，分发安全。
- **依赖瘦身**：排除 `cv2`、`numpy`、`tkinter` 等未用模块，单文件体积更小。
- **网络重试上限**：请求失败最多重试 3 次，避免无限递归。
- **代码规范化**：移除重复导入、无用依赖，统一签名密钥常量。

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Windows 10/11 (主要测试平台)

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行（开发调试）
```bash
python main.py
```

### 打包为单文件 exe

#### 方式一：使用 build.py（推荐，自带瘦身与分发 zip）
```bash
# 诊断版（带控制台，便于看报错）
python build.py --console

# 正式版（无控制台，生成分发 zip，不含 config.json）
python build.py
```
生成的文件在 `dist/BH3ScannerLite.exe`，分发包在 `dist/BH3ScannerLite_win64.zip`（仅含 exe）。

#### 方式二：直接用 PyInstaller + spec 文件
```bash
# 诊断版
pyinstaller BH3ScannerLite.spec --clean

# 正式版（需先把 spec 里 console=True 改为 False）
pyinstaller BH3ScannerLite.spec --clean
```

## 📦 项目结构
```
MHY_Scanner_BH3bilibili_lite/
├── main.py              # 主程序入口
├── bsgamesdk.py         # B站游戏SDK登录模块
├── mihoyosdk.py         # 米哈游SDK模块 (扫码确认/版本动态获取)
├── rsacr.py             # RSA加密模块
├── loginDialog.py       # 登录对话框
├── mainWindow.py        # 主窗口UI (含扫码动画 ScanFrame)
├── network.py           # 网络请求封装
├── config.json          # 配置文件 (打包版首跑自动生成于 exe 同目录)
├── MHY_Scanner.ico      # 统一图标文件
├── templates/           # Flask模板 (验证码页面)
│   ├── index.html
│   └── geetest.html
├── deps/                # 内置依赖 (pyzbar DLL 等)
├── requirements.txt     # Python依赖
├── BH3ScannerLite.spec  # PyInstaller spec 文件
├── build.py             # 一键打包脚本 (瘦身版)
└── README.md            # 说明文档
```

## 🔑 核心修复详情

### 1. 打包环境路径解析 (main.py)
```python
def get_resource_path(relative_path: str) -> str:
    """获取只读资源路径 (图标、模板等)"""
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def get_config_path() -> str:
    """获取可读写配置路径 (config.json)"""
    if getattr(sys, 'frozen', False):
        return os.path.join(os.path.dirname(sys.executable), 'config.json')
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')

def get_template_path() -> str:
    """Flask 模板目录"""
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, 'templates')
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
```

### 2. Flask 模板目录指定 (main.py)
```python
def create_flask_app():
    template_dir = get_template_path()
    fapp = Flask(__name__, template_folder=template_dir)  # 关键修复
    ...
```

### 3. SSL 证书打包 (requirements.txt + spec)
```txt
# requirements.txt 新增
certifi==2024.8.30
```
```python
# spec hiddenimports 新增
'certifi',
```

### 4. mihoyosdk.py getOAServer 简化
```python
async def getOAServer(config=None):
    """优先用传入 config 的 bh_oa，移除直接读文件 fallback"""
    if config and config.get('bh_oa'):
        return str(config['bh_oa'])
    ...
```

## 🙏 致谢与参考
本项目综合参考了以下优秀开源项目：
- [DSVVA/MHY_Scanner](https://github.com/DSVVA/MHY_Scanner) - C++ 版扫码器，版本获取/扫码确认逻辑参考
- [DSVVA/KuRo_Scanner](https://github.com/DSVVA/KuRo_Scanner) - 库街区扫码器
- [HonkaiScanner/bh3_login_simulation-memories](https://github.com/HonkaiScanner/bh3_login_simulation-memories) - Android 版登录模拟
- [Woozy1009/MHY_Scanner_BH3bilibili_lite](https://github.com/Woozy1009/MHY_Scanner_BH3bilibili_lite) - 本项目 v1.1 基础版
- [scannerHelper-memories](https://github.com/...) - Python 版扫码助手核心逻辑

## ⚠️ 免责声明
- 仅供学习研究使用，请勿用于商业用途
- 使用前请确保遵守相关服务条款
- 由使用不当造成的后果由使用者自行承担

## 📄 许可证
MIT License