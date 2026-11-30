## 🎯 v1.4 发布说明

### ✨ 主要修复
1. **修复登录按钮显示用户名** - 登录成功后按钮文字保持"登录"，不再显示账号昵称。
2. **修复密码框泄露 UID** - 登录及保存凭证后密码框自动清空，不再回填 UID。
3. **修复复选框可见性异常** - 从扫码态返回登录界面后，四个选项复选框全部正常显示。
4. **修复 OA 刷新按钮卡在"刷新中..."** - 修正后台线程回调的 UI 线程路由。
5. **修复扫码态界面错位** - 扫码动画改为覆盖层，下方按钮不再下移；选项区改为 2x2 网格对齐。
6. **输入框左对齐** - 账号框与密码框占位文本改为左对齐，清除按钮常态显示。

### 🔧 技术改进
- 统一 `_set_login_controls_visible()` 管理登录控件显隐，清理重复代码。
- 延续 v1.3 的路径解析、Flask 模板、SSL 证书打包与依赖瘦身方案，打包版继续免依赖单文件运行。

### 📦 发布文件
- `BH3ScannerLite.exe` - 单文件可执行程序 (45.6 MB)
- `BH3ScannerLite_win64.zip` - 同一程序的压缩包（内含上述 EXE），便于下载与分发

### ⚠️ 使用说明
1. 将 `BH3ScannerLite.exe` 放入**空目录**运行
2. 首次运行自动生成 `config.json` (含默认 `bh_oa`、`auto_clip=true`)
3. 登录 B 站账号 → 游戏内打开扫码 → 程序自动识别完成登录
4. 开启 `auto_close` 时扫码成功后 3 秒自动退出

### 🙏 致谢
参考项目：[DSVVA/MHY_Scanner](https://github.com/DSVVA/MHY_Scanner)、[DSVVA/KuRo_Scanner](https://github.com/DSVVA/KuRo_Scanner)、[HonkaiScanner/bh3_login_simulation-memories](https://github.com/HonkaiScanner/bh3_login_simulation-memories)、[Woozy1009/MHY_Scanner_BH3bilibili_lite](https://github.com/Woozy1009/MHY_Scanner_BH3bilibili_lite)

---
**仅供学习研究使用，请勿用于商业用途**