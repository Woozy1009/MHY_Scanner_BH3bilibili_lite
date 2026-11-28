# -*- coding: utf-8 -*-
"""
build.py  v3.3  —  一键打包(v1.3 适配版)
用途回顾: 留 templates验证码页 / Crypto×3(rsacr) / certifi SSL / config.json不入包
v3.3 变更:
  1) 适配 v1.3: 新增 certifi hiddenimport、Flask template_folder 修复、路径解析统一
  2) EXCLUDES: cv2 numpy tkinter _tkinter (验证零引用)
  3) 移除 --collect-all=pyzbar (tests/scripts 不入包; 两个 DLL 照常 --add-binary)
  4) 预期体积 ~45 MB (实际以打包结果为准)

与 v3.2 一致: --console→诊断版(无-w) / 正式版 -w+清dist+分发zip(仅exe,不含config)
"""
import os
import sys
import shutil
import zipfile
import subprocess

# ---------------- 可调旋钮 ----------------
NAME_RELEASE = 'BH3ScannerLite'      # 发布版 exe 名
ZIP_TAG      = '_win64'              # 分发zip名后缀
EXCLUDES     = ['cv2', 'numpy', 'tkinter', '_tkinter']   # 瘦身排除单

ICON   = 'MHY_Scanner.ico'
ENTRY  = 'main.py'
DIST   = 'dist'
HIDDEN = [
    'Crypto.Cipher.PKCS1_v1_5',
    'Crypto.PublicKey.RSA',
    'Crypto.Hash.SHA',
    'certifi',           # v1.3 新增: SSL 证书
    'requests',
    'urllib3',
    'asyncio',
    'json',
]

DIAG = '--console' in sys.argv
NAME = NAME_RELEASE + ('_diag' if DIAG else '')

def die(msg):
    print('!!', msg)
    sys.exit(1)

# ---------------- 前置检查 ----------------
if not os.path.isdir('templates'):
    die('templates/ 缺失 — 账密验证码页需要')
if not os.path.isfile(ICON):
    die('图标缺失: ' + ICON)
if not os.path.isfile(ENTRY):
    die('入口缺失: ' + ENTRY)

try:
    import pyzbar
    PYZBAR_PKG = os.path.dirname(pyzbar.__file__)
except ImportError:
    die('当前解释器找不到 pyzbar — 请在 .venv 激活状态下运行')

dlls = [d for d in ('libiconv.dll', 'libzbar-64.dll')
        if os.path.isfile(os.path.join(PYZBAR_PKG, d))]
if len(dlls) != 2:
    die('pyzbar DLL 应有 2 个, 实际: %s' % dlls)

mode = '诊断(console)' if DIAG else '正式(-w)'
print('图标: %s [OK] | pyzbar DLL x%d: %s | 模式: %s' % (ICON, len(dlls), dlls, mode))
print('瘦身排除: ' + ', '.join(EXCLUDES))

# ---------------- 清理旧产物 ----------------
if os.path.isdir(DIST):
    shutil.rmtree(DIST)   # dist 里如有运行时 config.json 一并清空 — 属预期, exe首跑重新生成
    print('已清理旧 dist/')

# ---------------- 组装 PyInstaller 命令 ----------------
sep = os.pathsep
cmd = [sys.executable, '-m', 'PyInstaller',
       '--onefile', '--clean', '--noconfirm', '--name=' + NAME]
if not DIAG:
    cmd.append('-w')
cmd += ['--icon=' + ICON,
        '--add-data=' + ICON + sep + '.',
        '--add-data=templates' + sep + 'templates']
for d in dlls:
    cmd.append('--add-binary=' + os.path.join(PYZBAR_PKG, d) + sep + 'pyzbar')
for m in EXCLUDES:                    # 瘦身核心
    cmd.append('--exclude-module=' + m)
for h in HIDDEN:
    cmd.append('--hidden-import=' + h)
cmd.append(ENTRY)

print('执行:', ' '.join(cmd))
print('PyQt + onefile 常见 3-5 分钟, 请耐心...')

# ---------------- 执行打包 ----------------
try:
    subprocess.run(cmd, check=True, timeout=600)
except subprocess.TimeoutExpired:
    die('打包超时(600s) — 重跑一次; 再超时贴完整输出')
except subprocess.CalledProcessError as e:
    die('PyInstaller 失败(exit=%s) — 贴上方完整输出' % e.returncode)

exe = os.path.join(DIST, NAME + '.exe')
if not os.path.isfile(exe):
    die('产物缺失: ' + exe)
print('exe [OK] (%.1f MB) -> %s' % (os.path.getsize(exe) / 1048576, exe))

# ---------------- 产物后处理 ----------------
if DIAG:
    print('诊断版就绪: cmd 里跑 dist\\%s.exe, 摆真二维码, 贴全部输出' % NAME)
else:
    zpath = os.path.join(DIST, NAME + ZIP_TAG + '.zip')
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe, os.path.basename(exe))      # 只装 exe — config.json 不入包
    print('分发zip [OK] %s (仅exe, 不含config.json)' % zpath)
    print('验收: 1.双击无黑框 2.属性页图标 3.全新目录首跑config(auto_clip=true) 4.扫码闭环')