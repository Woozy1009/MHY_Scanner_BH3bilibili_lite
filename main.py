#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
崩坏3 B服扫码登录器 v1.3
纯Python实现，基于 v1.1 C++ 版 UI 完整移植
v1.3: 扫码态登录按钮=返回登录界面 / 清除钮两态不变 /
      保存态一键扫码增强 / 扫描线程退役防竞态 / 旧验证码票据自动作废
"""
import sys
import os

import asyncio
import ctypes
import hashlib
import hmac
import json
import os
import time
import traceback
import webbrowser
from threading import Thread
from ctypes import windll

import requests
from flask import Flask, abort, render_template, request
from PIL import Image, ImageGrab
from PyQt5.QtCore import (QThread, pyqtSignal, pyqtSlot, Qt, QPoint, QTimer,
                          QCoreApplication, QMetaObject, Q_ARG)
from PyQt5.QtGui import QIcon, QCursor, QFont
from PyQt5.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox,
                             QLineEdit)
from pyzbar.pyzbar import decode, ZBarSymbol
import pyautogui
import pygetwindow as gw

import mainWindow
import bsgamesdk
import mihoyosdk

# ===== 资源路径解析辅助函数（支持开发环境和打包环境）=====
def get_resource_path(relative_path: str) -> str:
    """
    获取资源文件的绝对路径
    开发环境：相对于项目根目录
    打包环境(PyInstaller)：相对于 sys._MEIPASS (只读资源) 或 exe 所在目录 (可写配置)
    """
    if getattr(sys, 'frozen', False):
        # 打包后环境
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def get_config_path() -> str:
    """
    获取 config.json 的路径
    打包版：exe 同目录（可读写，用户数据不进 bundle）
    开发版：项目根目录
    """
    if getattr(sys, 'frozen', False):
        # 打包后：exe 所在目录
        return os.path.join(os.path.dirname(sys.executable), 'config.json')
    else:
        # 开发环境：项目根目录
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.json')


def get_template_path() -> str:
    """
    获取 templates 目录路径（Flask 用）
    打包版：sys._MEIPASS/templates (只读)
    开发版：项目根目录/templates
    """
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, 'templates')
    else:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')


BH_OA_SNAPSHOT = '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'

# ===== 内嵌 OAProvider：单例、内置兜底、本地持久化、异步刷新 =====
class _OAProvider:
    _instance = None
    _lock = None

    # 内置兜底 OA 串（与 BH_OA_SNAPSHOT 同源）
    BUILTIN_OA = BH_OA_SNAPSHOT

    def __new__(cls):
        if cls._instance is None:
            with cls._get_lock():
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._load()
        return cls._instance

    @classmethod
    def _get_lock(cls):
        if cls._lock is None:
            import threading
            cls._lock = threading.Lock()
        return cls._lock

    def _load(self):
        try:
            with open(get_config_path(), 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            self.oa = cfg.get('bh_oa', '')
            self.updated = cfg.get('oa_updated', 0)
        except Exception:
            self.oa, self.updated = '', 0

        # 关键：配置为空时，自动落回内置常量
        if not self.oa:
            self.oa = self.BUILTIN_OA
            self.updated = 0  # 标记为内置版本

    def _save(self):
        try:
            with open(get_config_path(), 'r', encoding='utf-8') as f:
                cfg = json.load(f)
        except Exception:
            cfg = {}
        cfg['bh_oa'] = self.oa
        cfg['oa_updated'] = self.updated
        with open(get_config_path(), 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

    def get(self) -> str:
        """同步获取当前 OA 串（内存读取，极快）"""
        return self.oa

    def refresh_async(self, callback):
        """
        异步从第三方 API 刷新 OA 串
        :param callback: 回调函数 callback(success: bool, msg: str)
        """
        def _do():
            try:
                r = requests.get("https://api.v6qbb.cloud/get_bh3_bilibili_oa", timeout=10)
                if r.ok and r.text and len(r.text.strip()) > 200:
                    new_oa = r.text.strip()
                    with self._get_lock():
                        if new_oa != self.oa:
                            self.oa = new_oa
                            self.updated = int(time.time())
                            self._save()
                            callback(True, f"更新成功（{len(new_oa)} 字符）")
                        else:
                            callback(True, "内容无变化")
                else:
                    callback(False, f"API 返回异常：{r.status_code}")
            except Exception as e:
                callback(False, f"请求失败：{e}")

        Thread(target=_do, daemon=True).start()


# 配置常量
M_CAST_GROUP_IP = '239.0.1.255'
M_CAST_GROUP_PORT = 12585
FLASK_PORT = 12983
FLASK_HOST = '0.0.0.0'
MUTEX_NAME = "MHY_Scanner_BH3bilibili_lite_singleton"

# 全局变量
bh_info = {}
config = {}
cap = None
ui = None
window = None
app_icon = None


# ===== 单实例检查 =====
def check_single_instance():
    """检查是否已有实例运行"""
    mutex = windll.kernel32.CreateMutexW(None, True, MUTEX_NAME)
    return windll.kernel32.GetLastError() == 183  # ERROR_ALREADY_EXISTS


def activate_existing_window():
    """激活已有窗口"""
    hwnd = windll.user32.FindWindowW(None, "崩坏3bilibili渠道服登录程序")
    if hwnd:
        windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        windll.user32.SetForegroundWindow(hwnd)
        return True
    return False


# ===== 崩溃转储 =====
def setup_crash_handler():
    """设置异常处理器生成 minidump"""
    def exception_filter(exception_info):
        try:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            dump_file = f"MHY_Scanner_BH3bilibili_lite-{timestamp}.dmp"
            # 使用 dbghelp 生成 minidump
            from ctypes import windll, c_void_p, c_ulong, c_wchar_p, byref
            from ctypes.wintypes import HANDLE, DWORD, BOOL
            h_file = windll.kernel32.CreateFileW(
                dump_file, 0x40000000, 0x00000002, None, 2, 0x80, None
            )
            if h_file != -1:
                class MINIDUMP_EXCEPTION_INFORMATION(ctypes.Structure):
                    _fields_ = [
                        ("ThreadId", DWORD),
                        ("ExceptionPointers", c_void_p),
                        ("ClientPointers", BOOL),
                    ]
                ex_info = MINIDUMP_EXCEPTION_INFORMATION()
                ex_info.ThreadId = windll.kernel32.GetCurrentThreadId()
                ex_info.ExceptionPointers = exception_info
                ex_info.ClientPointers = False
                windll.dbghelp.MiniDumpWriteDump(
                    windll.kernel32.GetCurrentProcess(),
                    windll.kernel32.GetCurrentProcessId(),
                    h_file,
                    0x00000000,  # MiniDumpNormal
                    byref(ex_info), None, None
                )
            windll.kernel32.CloseHandle(h_file)
            windll.user32.MessageBoxW(
                None,
                f"即将退出，已写入小型内存转储: {dump_file}",
                "意外崩溃！",
                0x00000040 | 0x00000000  # MB_OK | MB_ICONINFORMATION
            )
        except:
            pass
        return 1  # EXCEPTION_EXECUTE_HANDLER

    try:
        import ctypes
        ctypes.windll.kernel32.SetUnhandledExceptionFilter(
            ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)(exception_filter)
        )
    except:
        pass


# ===== 配置管理 =====
def init_conf():
    """配置文件检查"""
    global config
    config_path = get_config_path()
    conf_loop = True
    while conf_loop:
        if not os.path.isfile(config_path):
            write_conf()
        try:
            with open(config_path, 'r', encoding='utf-8') as fp:
                config = json.loads(fp.read())
            if config.get('ver', 0) != 6:
                print('配置文件已更新，请注意重新修改文件')
                write_conf(config)
                continue
        except JSONDecodeError:
            print('配置文件格式不正确 重新写入中...')
            write_conf()
            continue
        conf_loop = False
    print("配置文件检查完成")
    config.setdefault('account_login', False)
    config.setdefault('bh_oa', BH_OA_SNAPSHOT)


def write_conf(old=None):
    """写入配置文件"""
    config_temp = {
        "sleep_time": 3,
        "ver": 6,
        "clip_check": True,
        "auto_close": True,
        "uid": 0,
        "access_key": "",
        "last_login_succ": True,
        "uname": "",
        "auto_clip": True,
        "bh_oa": BH_OA_SNAPSHOT,
    }
    if old is not None:
        for key in config_temp:
            try:
                config_temp[key] = old[key]
            except KeyError:
                continue
    config_temp['ver'] = 6
    config_path = get_config_path()
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config_temp, f, sort_keys=True, indent=4, separators=(',', ': '))


# ===== 线程类 =====
class LoginThread(QThread):
    update_log = pyqtSignal(str)
    login_result = pyqtSignal(object)  # (success, data_or_error)
    captcha_needed = pyqtSignal(object)  # GeetestData

    def __init__(self, account, password, cap_data, parent=None):
        super().__init__(parent)
        self.account = account
        self.password = password
        self.cap_data = cap_data

    def run(self):
        asyncio.run(self.login())

    async def login(self):
        global config, bh_info
        try:
            # B站登录
            self.printLog(f'登录B站账号 {self.account} 中...')
            bs_info = await bsgamesdk.login(self.account, self.password, self.cap_data)
            if "access_key" not in bs_info:
                if 'need_captch' in bs_info or bs_info.get('code') == 500002:
                    # 需要验证码
                    cap_result = await bsgamesdk.captcha()
                    geetest_data = {
                        'gt': cap_result.get('gt', ''),
                        'challenge': cap_result.get('challenge', ''),
                        'session_id': cap_result.get('gt_user_id', ''),
                        'GeeTestType': 'BH3_BiliBili'
                    }
                    # 生成验证码URL
                    cap_url = f"http://127.0.0.1:{FLASK_PORT}/geetest?captcha_type=1&challenge={geetest_data['challenge']}&gt={geetest_data['gt']}&userid={geetest_data['session_id']}&gs=1"
                    geetest_data['cap_url'] = cap_url
                    self.captcha_needed.emit(geetest_data)
                    return
                else:
                    self.printLog('登录失败！')
                    self.printLog(str(bs_info))
                    self.login_result.emit((False, bs_info.get('message', '未知错误')))
                    return

            # 获取用户信息
            bs_user_info = await bsgamesdk.getUserInfo(bs_info['uid'], bs_info['access_key'])
            self.printLog(f'登录B站账号 {bs_user_info["uname"]} 成功！')
            config['uid'] = bs_info['uid']
            config['access_key'] = bs_info['access_key']
            config['last_login_succ'] = True
            config['uname'] = bs_user_info["uname"]
            write_conf(config)

            # 登录崩坏3
            self.printLog('登录崩坏3账号中...')
            bh_info = await mihoyosdk.verify(bs_info['uid'], bs_info['access_key'])
            if bh_info.get('retcode', -1) != 0:
                self.printLog('崩坏3登录失败！')
                self.printLog(str(bh_info))
                self.login_result.emit((False, str(bh_info)))
                return
            self.printLog('登录成功！')

            # 获取版本和OA服务器
            self.printLog('获取游戏版本信息中...')
            write_conf(config)
            self.login_result.emit((True, {
                'uid': bs_info['uid'],
                'access_key': bs_info['access_key'],
                'uname': bs_user_info["uname"],
                'bh_info': bh_info
            }))
        except Exception as e:
            self.printLog(f'登录异常: {e}')
            traceback.print_exc()
            self.login_result.emit((False, str(e)))

    def printLog(self, msg):
        print_log(msg)
        self.update_log.emit(str(msg))


class CaptchaLoginThread(QThread):
    """验证码验证后的登录线程"""
    update_log = pyqtSignal(str)
    login_result = pyqtSignal(object)

    def __init__(self, account, password, geetest_data, validate, parent=None):
        super().__init__(parent)
        self.account = account
        self.password = password
        self.geetest_data = geetest_data
        self.validate = validate

    def run(self):
        asyncio.run(self.login())

    async def login(self):
        global config, bh_info
        try:
            self.printLog('验证码验证完成，正在登录...')
            bs_info = await bsgamesdk.login2(
                self.account, self.password,
                self.geetest_data['challenge'],
                self.geetest_data['session_id'],
                self.validate
            )
            if "access_key" not in bs_info:
                self.printLog('验证码登录失败！')
                self.printLog(str(bs_info))
                self.login_result.emit((False, bs_info.get('message', '验证码登录失败')))
                return

            bs_user_info = await bsgamesdk.getUserInfo(bs_info['uid'], bs_info['access_key'])
            self.printLog(f'登录B站账号 {bs_user_info["uname"]} 成功！')
            config['uid'] = bs_info['uid']
            config['access_key'] = bs_info['access_key']
            config['last_login_succ'] = True
            config['uname'] = bs_user_info["uname"]
            write_conf(config)

            self.printLog('登录崩坏3账号中...')
            bh_info = await mihoyosdk.verify(bs_info['uid'], bs_info['access_key'])
            if bh_info.get('retcode', -1) != 0:
                self.printLog('崩坏3登录失败！')
                self.printLog(str(bh_info))
                self.login_result.emit((False, str(bh_info)))
                return
            self.printLog('登录成功！')
            write_conf(config)
            self.login_result.emit((True, {
                'uid': bs_info['uid'],
                'access_key': bs_info['access_key'],
                'uname': bs_user_info["uname"],
                'bh_info': bh_info
            }))
        except Exception as e:
            self.printLog(f'验证码登录异常: {e}')
            traceback.print_exc()
            self.login_result.emit((False, str(e)))

    def printLog(self, msg):
        print_log(msg)
        self.update_log.emit(str(msg))


class ScanThread(QThread):
    update_log = pyqtSignal(str)
    scan_finished = pyqtSignal(bool)  # True=扫码成功, False=停止/失败

    def __init__(self, uid, access_key, uname, bh_info, parent=None):
        super().__init__(parent)
        self.uid = uid
        self.access_key = access_key
        self.uname = uname
        self.bh_info = bh_info
        self.running = True

    def run(self):
        asyncio.run(self.scan_loop())

    def stop(self):
        self.running = False

    async def scan_loop(self):
        self.printLog('开始监视屏幕，等待二维码...')
        self.last_ticket = ""
        while self.running:
            try:
                if config.get('auto_clip', False):
                    await self.try_auto_capture()
                if config.get('clip_check', False):
                    await self.check_clipboard()
                await asyncio.sleep(config.get('sleep_time', 3))
            except Exception as e:
                self.printLog(f'监视异常: {e}')
                await asyncio.sleep(5)

    async def try_auto_capture(self):
        try:
            active_title = gw.getActiveWindowTitle()
            if active_title and '崩坏3' in active_title:
                windows = gw.getWindowsWithTitle('崩坏3')
                if windows:
                    w = windows[0]
                    screenshot = pyautogui.screenshot(
                        region=(w.left, w.top, w.right - w.left, w.bottom - w.top)
                    )
                    await self.process_image(screenshot, from_clipboard=False)
                else:
                    # 游戏不在前台 - 全屏兜底(对齐上游C++全屏扫描, 多显示器全覆盖)
                    screenshot = ImageGrab.grab(all_screens=True)
                    await self.process_image(screenshot, from_clipboard=False)
        except Exception as e:
            self.printLog(f'自动截图异常: {e}')

    async def check_clipboard(self):
        try:
            im = ImageGrab.grabclipboard()
            if isinstance(im, Image.Image):
                await self.process_image(im, from_clipboard=True)
        except Exception as e:
            self.printLog(f'剪贴板检查异常: {e}')

    async def process_image(self, im, from_clipboard=False):
        result = decode(im, symbols=[ZBarSymbol.QRCODE])
        if len(result) >= 1:
            url = result[0].data.decode('utf-8')
            if 'ticket=' in url:
                ticket = url.split('ticket=')[1].split('&')[0]
                if ticket and ticket != self.last_ticket:
                    self.last_ticket = ticket
                    self.printLog('二维码识别成功，正在请求崩坏3服务器完成扫码')
                    success, msg = await mihoyosdk.scanCheck(self.printLog, self.bh_info, ticket, config)
                    self.scan_finished.emit(success)
                    if success:
                        self.running = False  # 扫码成功后停止循环
                    if from_clipboard:
                        clear_clipboard()

    def printLog(self, msg):
        print_log(msg)
        self.update_log.emit(str(msg))


# ===== 工具函数 =====
def print_log(msg: str) -> None:
    """模块级日志打印：带时间戳的控制台输出"""
    print('[' + time.strftime('%H:%M:%S') + '] ' + str(msg))


def clear_clipboard():
    try:
        if windll.user32.OpenClipboard(None):
            windll.user32.EmptyClipboard()
            windll.user32.CloseClipboard()
    except:
        pass


# ===== Flask 应用 =====
def create_flask_app():
    # 关键修复：打包环境下指定 template_folder 为 sys._MEIPASS/templates
    template_dir = get_template_path()
    fapp = Flask(__name__, template_folder=template_dir)

    @fapp.route("/")
    def index():
        return render_template("index.html")

    @fapp.route("/geetest")
    def geetest():
        return render_template("geetest.html")

    @fapp.route('/ret', methods=["GET", "POST"])
    def ret():
        if not request.json:
            abort(400)
        global cap
        cap = request.json
        # 通知主窗口验证码完成
        if window and hasattr(window, 'on_captcha_done'):
            window.on_captcha_done(cap)
        return "1"

    return fapp


# ===== 主窗口 =====
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setWindowTitle("崩坏3bilibili渠道服登录程序")
        self.resize(320, 480)
        self.setMinimumSize(320, 480)
        self.setMaximumSize(320, 480)

        # UI 初始化
        self.ui = mainWindow.Ui_MainWindow()
        self.ui.setupUi(self)

        # 设置图标
        if app_icon:
            self.setWindowIcon(app_icon)

        # 密码框眼睛图标
        self.pwd_visible = False
        self.pwd_toggle_action = self.ui.lineEditPwd.addAction(
            mainWindow.EyeIconHelper.make_eye_icon(False),
            QLineEdit.TrailingPosition
        )
        if self.pwd_toggle_action:
            self.pwd_toggle_action.setToolTip("显示/隐藏密码")
            self.pwd_toggle_action.triggered.connect(self.toggle_pwd_visibility)

        # 账号框始终显示的清除按钮（×）
        self.acct_clear_action = self.ui.lineEditAccount.addAction(
            mainWindow.EyeIconHelper.make_clear_icon(),
            QLineEdit.TrailingPosition
        )
        if self.acct_clear_action:
            self.acct_clear_action.setToolTip("清除账号")
            self.acct_clear_action.triggered.connect(lambda: self.ui.lineEditAccount.clear())

        # 连接信号
        self.ui.pBtLogin.clicked.connect(self.on_login_clicked)
        self.ui.pBtClearLogin.clicked.connect(self.on_clear_login)
        self.ui.pBtRefreshOA.clicked.connect(self.on_refresh_oa_clicked)
        self.ui.pBtClose.clicked.connect(self.close)

        # 状态
        self.dragging = False
        self.drag_pos = QPoint()
        self.m_showing_saved_uid = False
        self.scan_thread = None
        self.scanning = False          # 扫码阶段标志: 登录按钮在此阶段=返回登录界面
        self._retired_threads = []     # 已停旧的扫描线程: 持引用防GC竞态
        self.pending_account = ""
        self.pending_password = ""
        self.geetest_data = None

        # 加载配置显示
        self.load_account_ui()

        # Flask 服务器
        self.flask_app = create_flask_app()
        self.flask_thread = Thread(
            target=self.flask_app.run,
            daemon=True,
            kwargs={'host': FLASK_HOST, 'port': FLASK_PORT, 'threaded': True}
        )
        self.flask_thread.start()

    def toggle_pwd_visibility(self):
        self.pwd_visible = not self.pwd_visible
        self.ui.lineEditPwd.setEchoMode(
            QLineEdit.Normal if self.pwd_visible else QLineEdit.Password
        )
        self.pwd_toggle_action.setIcon(
            mainWindow.EyeIconHelper.make_eye_icon(self.pwd_visible)
        )

    def _set_pwd_field(self, text: str, visible: bool):
        """统一设置密码框内容、回显模式、占位符"""
        self.ui.lineEditPwd.blockSignals(True)
        self.ui.lineEditPwd.setText(text)
        self.ui.lineEditPwd.setEchoMode(QLineEdit.Normal if visible else QLineEdit.Password)
        self.ui.lineEditPwd.setPlaceholderText("请输入密码")
        self.ui.lineEditPwd.blockSignals(False)

    def load_account_ui(self):
        """加载已保存账号到 UI"""
        self.m_showing_saved_uid = False
        if config.get('last_login_succ') and config.get('uid'):
            self.ui.lineEditAccount.setText(config.get('uname', ''))
            self.ui.lineEditAccount.setPlaceholderText("请输入账号")
            self._set_pwd_field(str(config.get('uid', '')), True)  # 有保存账号时，密码框可见显示 uid 数字
            self.ui.checkBoxSavePwd.setChecked(True)
            self.ui.checkBoxAutoScreen.setChecked(bool(config.get('auto_clip', True)))
            self.ui.checkBoxClipCheck.setChecked(bool(config.get('clip_check', True)))
            self.ui.checkBoxAutoExit.setChecked(bool(config.get('auto_close', True)))
            self.m_showing_saved_uid = True
            self.set_status("已有记录账号，可点击登录直接开始监视")
        else:
            self.ui.lineEditAccount.clear()
            self.ui.lineEditAccount.setPlaceholderText("请输入账号")
            self._set_pwd_field("", False)  # 无保存账号时，密码框空、隐藏
            self.ui.checkBoxSavePwd.setChecked(False)
            self.ui.checkBoxAutoScreen.setChecked(bool(config.get('auto_clip', True)))
            self.ui.checkBoxClipCheck.setChecked(bool(config.get('clip_check', True)))
            self.ui.checkBoxAutoExit.setChecked(bool(config.get('auto_close', True)))
            self.set_status("请输入账号密码登录")

    def save_account(self, name, access_key, uid, persist):
        config['uid'] = uid
        config['access_key'] = access_key
        config['last_login_succ'] = True
        config['uname'] = name
        config['account_login'] = True
        config['auto_clip'] = bool(self.ui.checkBoxAutoScreen.isChecked())
        config['clip_check'] = bool(self.ui.checkBoxClipCheck.isChecked())
        config['auto_close'] = bool(self.ui.checkBoxAutoExit.isChecked())
        write_conf(config)
        if persist:
            self.m_showing_saved_uid = True
            self.ui.lineEditAccount.setText(name)
            self.ui.lineEditAccount.setPlaceholderText("请输入账号")
            self._set_pwd_field(str(uid), True)  # 有保存账号时，密码框可见显示 uid 数字
            self.set_status("登录成功（已保存），正在开始监视屏幕…")
        else:
            self.m_showing_saved_uid = False
            self.ui.lineEditAccount.setText(name)
            self.ui.lineEditAccount.setPlaceholderText("请输入账号")
            self._set_pwd_field(str(uid), True)  # 登录成功后密码框也显示 uid 数字
            self.set_status("登录成功（本次），正在开始监视屏幕…")

    def on_login_clicked(self):
        # 扫码阶段: 登录按钮 = 返回登录界面
        if self.scanning:
            self.return_to_input()
            return
        account = self.ui.lineEditAccount.text().strip()
        password = self.ui.lineEditPwd.text()
        saved_ready = bool(config.get('last_login_succ') and config.get('access_key'))
        uid_str = str(config.get('uid', '') or '')
        uname = str(config.get('uname', '') or '')
        # 保存展示态且两框均未被改动 → 一键扫码(v1.1 体验)
        # 只要已有有效凭证，且输入框内容与保存的一致（或为空），即可直接扫码
        if saved_ready and \
                (self.m_showing_saved_uid or not account and not password) and \
                account in ('', uname) and password in ('', uid_str):
            self.start_screen_scan()
            return
        # 两框全空且存在已保存凭证 → 不重输直接扫码(返回后的快捷路径)
        if saved_ready and not account and not password:
            self.start_screen_scan()
            return
        if not account or not password:
            self.set_status("请输入账号和密码")
            return
        self.ui.pBtLogin.setEnabled(False)
        self.set_status("正在登录…")
        self.pending_account = account
        self.pending_password = password
        self.login_thread = LoginThread(account, password, cap)
        self.login_thread.update_log.connect(self.append_log)
        self.login_thread.login_result.connect(self.on_login_result)
        self.login_thread.captcha_needed.connect(self.on_captcha_needed)
        self.login_thread.start()

    def return_to_input(self):
        """扫码阶段 → 返回输入界面: 停监视/显输入框/恢复保存凭证/保留按钮位置"""
        global cap
        self.scanning = False
        if self.scan_thread is not None:
            self.scan_thread.stop()
            self._retired_threads.append(self.scan_thread)  # 持引用防GC竞态
            self.scan_thread = None
        cap = None  # 作废旧验证码票据, 防止下次登录误用
        self.ui.scan_frame.setVisible(False)  # 隐藏扫码动画覆盖层
        self.ui.scan_frame._in_scan = False   # 重置扫码标志
        self._set_login_controls_visible(True)   # 触发Show分支复位动画
        self.ui.lineEditAccount.setEnabled(True)  # 恢复输入框可交互
        self.ui.lineEditPwd.setEnabled(True)
        self.ui.pBtLogin.setText('登录')  # 返回登录态，按钮文本恢复为"登录"
        self.load_account_ui()  # 重新显示保存的账号和uid，不清空输入框
        self.set_status('已返回登录界面，可重新输入，或直接点“登录”继续使用已保存账号')

    def _set_login_controls_visible(self, visible: bool):
        """统一切换登录控件可见性（账号框/密码框/4个复选框）"""
        self.ui.lineEditAccount.setVisible(visible)
        self.ui.lineEditPwd.setVisible(visible)
        self.ui.checkBoxSavePwd.setVisible(visible)
        self.ui.checkBoxAutoScreen.setVisible(visible)
        self.ui.checkBoxClipCheck.setVisible(visible)
        self.ui.checkBoxAutoExit.setVisible(visible)

    def on_login_result(self, result):
        success, data = result
        self.ui.pBtLogin.setEnabled(True)
        if success:
            # 登录成功
            self.save_account(
                data['uname'], data['access_key'], data['uid'],
                self.ui.checkBoxSavePwd.isChecked()
            )
            self.start_screen_scan(data['uid'], data['access_key'], data['uname'], data['bh_info'])
        else:
            self.set_status(f"登录失败：{data}")
            self.pending_account = ""
            self.pending_password = ""

    def on_captcha_needed(self, geetest_data):
        self.geetest_data = geetest_data
        self.set_status("需要验证码，请完成验证…")
        self.ui.pBtLogin.setEnabled(True)
        webbrowser.open_new(geetest_data['cap_url'])

    def on_captcha_done(self, cap_result):
        """验证码完成回调"""
        if self.geetest_data and 'validate' in cap_result:
            validate = cap_result['validate']
            gd = dict(self.geetest_data)
            # 对齐 v1.1 已验证数据源: 优先采用极验JS回传的 challenge/userid
            if cap_result.get('challenge'):
                gd['challenge'] = cap_result['challenge']
            if cap_result.get('userid'):
                gd['session_id'] = cap_result['userid']
            self.ui.pBtLogin.setEnabled(False)
            self.set_status("验证完成，正在登录…")
            self.captcha_thread = CaptchaLoginThread(
                self.pending_account, self.pending_password, gd, validate
            )
            self.captcha_thread.update_log.connect(self.append_log)
            self.captcha_thread.login_result.connect(self.on_login_result)
            self.captcha_thread.start()

    def on_scan_finished(self, success: bool):
        """扫码完成回调：更新状态栏，扫码成功时自动退出由 mihoyosdk 处理"""
        if success:
            self.set_status("扫码成功！")
        else:
            self.set_status("扫码失败或二维码过期")
            self.return_to_input()

    def on_clear_login(self):
        global cap
        if self.scanning:
            self.return_to_input()  # 扫码态先停监视回输入态
        cap = None  # 作废旧验证码票据
        config['last_login_succ'] = False
        config['uid'] = 0
        config['access_key'] = ""
        config['uname'] = ""
        config['account_login'] = False
        write_conf(config)
        self.load_account_ui()
        self.set_status("登录信息已清除")

    def on_refresh_oa_clicked(self):
        """刷新 OA 串按钮点击"""
        self.ui.pBtRefreshOA.setEnabled(False)
        self.ui.pBtRefreshOA.setText("刷新中...")
        self.set_status("正在从第三方 API 获取 OA 串...")

        def _cb(ok, msg):
            QMetaObject.invokeMethod(self, "_on_oa_refresh_done", Qt.QueuedConnection,
                                     Q_ARG(bool, ok), Q_ARG(str, msg))

        _OAProvider().refresh_async(_cb)

    @pyqtSlot(bool, str)
    def _on_oa_refresh_done(self, ok, msg):
        self.ui.pBtRefreshOA.setEnabled(True)
        self.ui.pBtRefreshOA.setText("刷新验证")
        if ok:
            self.set_status(f"OA 刷新成功：{msg}")
        else:
            self.set_status(f"OA 刷新失败：{msg}")
            QMessageBox.warning(self, "刷新失败", msg)

    def start_screen_scan(self, uid=None, access_key=None, uname=None, bh_info=None):
        if self.scanning:  # 防重复启动
            return
        self._retired_threads = [t for t in self._retired_threads if t.isRunning()]
        if uid is None:
            uid = config.get('uid')
            access_key = config.get('access_key')
            uname = config.get('uname')
            bh_info = globals().get('bh_info', {})
        # 扫码态：输入框和可选按钮保持可见（保持布局不变，按钮位置固定，无抖动）
        # ScanFrame 作为覆盖层遮挡输入区域，宽度等于窗口内容宽度，确保方框居中
        self.ui.scan_frame.setGeometry(
            0,
            self.ui.lineEditAccount.y(),
            self.ui.centralWidget.width(),
            self.ui.lineEditPwd.y() + self.ui.lineEditPwd.height() - self.ui.lineEditAccount.y(),
        )
        self.ui.scan_frame._in_scan = True
        self.ui.scan_frame._enter_scan_ui()
        self.ui.scan_frame.raise_()  # 确保在最上层
        self.scanning = True
        self.scan_thread = ScanThread(uid, access_key, uname, bh_info)
        self.scan_thread.update_log.connect(self.append_log)
        self.scan_thread.scan_finished.connect(self.on_scan_finished)
        self.scan_thread.start()

    def set_status(self, text):
        self.ui.labelStatus.setText(text)

    def append_log(self, msg):
        pass

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.dragging and (event.buttons() & Qt.LeftButton):
            self.move(event.globalPos() - self.drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.dragging = False

    def closeEvent(self, event):
        if self.scan_thread is not None:
            self.scan_thread.stop()
            self.scan_thread.wait(6000)
        for t in self._retired_threads:
            if t is not None and t.isRunning():
                t.wait(6000)
        QApplication.quit()
        event.accept()


def setup_app_icon(app):
    """设置应用程序图标"""
    global app_icon
    ico_path = "MHY_Scanner.ico"
    if not os.path.isfile(ico_path):
        ico_path = os.path.join(getattr(sys, '_MEIPASS', '.'), 'MHY_Scanner.ico')
    app_icon = QIcon(ico_path)
    app.setWindowIcon(app_icon)
    if app_icon.isNull():
        print("警告: 图标文件 MHY_Scanner.ico 加载失败")
    return app_icon


if __name__ == '__main__':
    # 非管理员权限下重定向 TEMP 目录到用户可写位置，避免第三方库无法创建临时目录
    import tempfile
    user_temp = os.path.join(os.path.expanduser("~"), "AppData", "Local", "Temp", "MHY_Scanner_BH3bilibili_lite")
    try:
        os.makedirs(user_temp, exist_ok=True)
        os.environ["TEMP"] = user_temp
        os.environ["TMP"] = user_temp
        tempfile.tempdir = user_temp
    except Exception:
        pass

    # 单实例检查
    if check_single_instance():
        if activate_existing_window():
            sys.exit(0)
        sys.exit(-1)

    # 崩溃处理
    setup_crash_handler()

    # 初始化配置
    init_conf()

    # 创建应用
    # 高 DPI 缩放支持：适配 Windows 缩放百分比（100%/125%/150%/200% 等）
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setFont(QFont("微软雅黑", 9))
    setup_app_icon(app)

    # 创建主窗口
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
