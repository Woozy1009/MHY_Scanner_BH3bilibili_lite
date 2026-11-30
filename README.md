# 崩坏3 B服扫码登录器 v1.4

纯 Python 实现的崩坏3 Bilibili 渠道服扫码登录工具。

## 📋 版本更新日志 v1.4

### ✨ 主要修复
1. **修复登录成功后按钮显示用户名问题** - 移除 `on_login_result()` 中对登录按钮的 `setText(uname)`，按钮始终保持"登录"文本。
2. **修复登录后密码框泄露 UID 问题** - `load_account_ui()` 和 `save_account()` 中 `lineEditPwd` 不再填充 uid，改为 `clear()`，登录成功后密码框保持空白。
3. **修复扫码态返回后第二列复选框不显示问题** - `return_to_input()` 和 `start_screen_scan()` 新增 `checkBoxAutoScreen`、`checkBoxClipCheck`、`checkBoxAutoExit` 的可见性切换，统一封装为 `_set_login_controls_visible()` 方法。
4. **修复刷新 OA 按钮卡在"刷新中..."问题** - `_on_oa_refresh_done()` 新增 `@pyqtSlot(bool, str)` 装饰器，使 `QMetaObject.invokeMethod` 能正确路由后台线程回调到 UI 线程。
5. **修复扫码态下方按钮自动下移问题** - `ScanFrame` 改为覆盖层，不再占据垂直布局流，扫码动画覆盖输入框区域，登录按钮位置保持不变。
6. **修复复选框排布对齐问题** - 选项区域改用 `QGridLayout` 2x2 网格，第二列复选框（自动截图、自动退出）从窗口中线开始，且与上方对齐。
7. **输入框左对齐显示** - 账号框和密码框的占位文本由居中改为左对齐，清空按钮（×）保持常态显示。

### 🔧 代码精简
- 封装 `_set_login_controls_visible(bool)` 替代 `return_to_input()` / `start_screen_scan()` 中重复的 `setVisible()` 调用。
- 删除 `on_login_result()` 中重复的 `pBtLogin.setEnabled(True)` 调用。
- 删除 `ScanFrame` 中未使用的 `_target_rect` 变量及 `resizeEvent` 耦合代码，定位逻辑下放至 `_enter_scan_ui()`。

### 🔧 技术改进（继承 v1.3）
- **路径解析统一**：新增 `get_resource_path()`、`get_config_path()`、`get_template_path()`，完美兼容开发环境与 PyInstaller 打包环境。
- **Flask 模板修复**：打包环境下自动指向 `sys._MEIPASS/templates`，验证码页面正常加载。
- **SSL 证书打包**：引入 `certifi` 并加入 hiddenimports，HTTPS 请求（米哈游/B站 API）不再报 `SSLError`。
- **spec 文件规范化**：移除硬编码绝对路径，改用相对路径，任意机器可直接构建。
- **config.json 分发策略**：打包版首次运行在 exe 同目录自动生成，不含用户敏感信息，分发安全。
- **依赖瘦身**：排除 `cv2`、`numpy`、`tkinter` 等未用模块，单文件体积更小（~45MB）。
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

**方式一：激活虚拟环境后运行**
```powershell
# 激活虚拟环境
& "D:\DSH\MHY_Scanner_BH3bilibili_lite\.venv\Scripts\Activate.ps1"

# 运行程序
python main.py
```

**方式二：直接指定虚拟环境 Python 运行（推荐）**
```powershell
D:\DSH\MHY_Scanner_BH3bilibili_lite\.venv\Scripts\python.exe main.py
```

程序启动后会在本地开启 Flask 回调服务器（端口 12983），用于接收极验验证回调。

### 打包为单文件 exe

#### 方式一：使用 build.py（推荐，自带瘦身）
```bash
# 诊断版（带控制台，便于看报错）
python build.py --console

# 正式版（无控制台）
python build.py
```
生成的文件在 `dist/BH3ScannerLite.exe`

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
├── README.md            # 说明文档
└── oa_snapshot.txt      # OA 串快照 (本地缓存)
```

## 🔑 核心修复详情

### 1. 登录按钮文本修复 (main.py:on_login_result)
```python
# 删除：self.ui.pBtLogin.setText(data['uname'])
self.start_screen_scan(data['uid'], data['access_key'], data['uname'], data['bh_info'])
# 登录成功后按钮保持"登录"文本，不再显示用户名
```

### 2. 密码框 UID 泄露修复 (main.py:load_account_ui / save_account)
```python
# 删除：self.ui.lineEditPwd.setText(str(uid)) / setText(str(config.get('uid')))
self.ui.lineEditPwd.clear()  # 登录后密码框保持空白
```

### 3. 复选框可见性统一 (main.py:_set_login_controls_visible)
```python
def _set_login_controls_visible(self, visible: bool):
    """统一切换登录控件可见性（账号框/密码框/4个复选框）"""
    self.ui.lineEditAccount.setVisible(visible)
    self.ui.lineEditPwd.setVisible(visible)
    self.ui.checkBoxSavePwd.setVisible(visible)
    self.ui.checkBoxAutoScreen.setVisible(visible)
    self.ui.checkBoxClipCheck.setVisible(visible)
    self.ui.checkBoxAutoExit.setVisible(visible)
```

### 4. OA 刷新回调修复 (main.py:_on_oa_refresh_done)
```python
@pyqtSlot(bool, str)  # 新增装饰器，使 QMetaObject.invokeMethod 能正确路由
def _on_oa_refresh_done(self, ok, msg):
    ...
```

### 5. ScanFrame 覆盖层 (mainWindow.py)
- 移除 `resizeEvent` 中的 ui 几何探测耦合代码和未使用的 `_target_rect` 变量。
- 扫码动画改为覆盖层，不再占据垂直布局流，扫码态下方按钮位置不变。

### 6. 选项区域网格布局 (mainWindow.py:setupUi)
- 两个 `QHBoxLayout` 替换为单个 `QGridLayout`，2x2 网格：
  - 列0：保存密码 / 剪贴板检查
  - 列1：自动截图 / 自动退出
- 第二列从窗口中线开始，上下对齐。

## 🙏 致谢与参考
本项目参考了以下优秀开源项目：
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