#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地运行脚本 - 使用本地 deps 目录
"""

import sys
import os

# 添加本地 deps 目录到 Python 路径
deps_path = os.path.join(os.path.dirname(__file__), 'deps')
if os.path.exists(deps_path):
    sys.path.insert(0, deps_path)
    # 也添加 bin 目录（如果有 .pyd 文件）
    bin_path = os.path.join(deps_path, 'bin')
    if os.path.exists(bin_path):
        sys.path.insert(0, bin_path)

print(f"Python 路径: {sys.executable}")
print(f"Deps 路径: {deps_path}")
print(f"路径已添加: {deps_path in sys.path}")

# 检查关键依赖
import importlib.util
packages = ['PIL', 'pyzbar', 'requests', 'PyQt5', 'flask', 'psutil', 'pygetwindow', 'pyautogui', 'Crypto']
print("\n依赖检查:")
for p in packages:
    spec = importlib.util.find_spec(p)
    status = "OK" if spec else "MISSING"
    print(f"  {p}: {status}")

# 导入并运行主程序
try:
    import main
    print("\n启动主程序...")
except Exception as e:
    print(f"\n启动失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)