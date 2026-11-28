# -*- coding: utf-8 -*-
# v1.3 UI: 无边框窗口、粉色主题、居中输入、眼睛切换、拖拽、验证码支持
# v1.3 变更: 清除钮恢复原生两态不变 / 返回功能移交登录按钮(扫码态文本"返回登录界面")
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt, QPoint, QPointF, QSize
from PyQt5.QtGui import QIcon, QFont, QPixmap, QPainter, QPen, QColor, QCursor
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QCheckBox,
                             QSpacerItem, QSizePolicy, QAction)

# ==== pack9 注入: ScanFrame 粉色动画 + 阶段联动 ====
from PyQt5.QtCore import Qt as _SQt, QTimer as _SQTimer, QEvent as _SQEvent
from PyQt5.QtGui import (QPainter as _SQPainter, QColor as _SQColor, QPen as _SQPen,
                         QLinearGradient as _SQGrad, QBrush as _SQBrush)
from PyQt5.QtWidgets import QWidget as _SQWidget, QSizePolicy as _SQPolicy

_PINK = (251, 114, 153)  # B站粉, 与登录按钮同款


class ScanFrame(_SQWidget):
    """扫码动画: 四角取景括号+往返扫描线; 联动登录按钮分相(输入态=登录 / 扫码态=返回登录界面)"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(_SQPolicy.Expanding, _SQPolicy.Fixed)
        self.setFixedHeight(178)
        self._pos, self._dir = 0.0, 1.0
        self._in_scan = False
        self._timer = _SQTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)

    def _win(self):
        return self.window()

    def _tick(self):
        self._pos += 0.011 * self._dir
        if self._pos >= 1.0:
            self._pos, self._dir = 1.0, -1.0
        elif self._pos <= 0.0:
            self._pos, self._dir = 0.0, 1.0
        self.update()

    def _btn(self, text, enabled):
        ui = getattr(self._win(), 'ui', None)
        if ui is not None:
            ui.pBtLogin.setText(text)
            ui.pBtLogin.setEnabled(enabled)
            ui.pBtLogin.setVisible(True)  # 扫码阶段保持可见: 按钮作"返回登录界面"

    def eventFilter(self, obj, event):
        t = event.type()
        if t == _SQEvent.Hide and not self._in_scan:
            self._in_scan = True  # 账号框隐藏 = 进入扫码阶段
            _SQTimer.singleShot(0, self._enter_scan_ui)  # 等 start_screen_scan 收尾
        elif t == _SQEvent.Show and self._in_scan:
            self._in_scan = False  # 账号框恢复 = 返回输入界面
            self.setVisible(False)
            self._timer.stop()
            self._btn('登录', True)
        return super().eventFilter(obj, event)

    def _enter_scan_ui(self):
        if not self._in_scan:
            return
        self.setVisible(True)
        self._timer.start(16)
        self._btn('返回登录界面', True)  # 扫码态: 登录按钮 = 返回登录界面
        self._win().set_status('正在监视屏幕，等待扫码...')

    def paintEvent(self, _):
        p = _SQPainter(self)
        p.setRenderHint(_SQPainter.Antialiasing)
        w, h = self.width(), self.height()
        bw, L = 170, 30  # bw=框边长
        x0, x1 = (w - bw) // 2, (w + bw) // 2
        y0, y1 = (h - bw) // 2, (h + bw) // 2
        pen = _SQPen(_SQColor(*_PINK), 4)
        pen.setCapStyle(_SQt.RoundCap)
        p.setPen(pen)
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1),
                               (x0, y1, 1, -1), (x1, y1, -1, -1)):
            p.drawLine(cx, cy, cx + sx * L, cy)
            p.drawLine(cx, cy, cx, cy + sy * L)
        pad = 14
        ly = y0 + pad + int(self._pos * (bw - 2 * pad))
        grad = _SQGrad(x0 + L, ly, x1 - L, ly)
        for t, a in ((0.0, 0), (0.2, 160), (0.5, 255), (0.8, 160), (1.0, 0)):
            grad.setColorAt(t, _SQColor(*_PINK, a))
        p.setPen(_SQPen(_SQBrush(grad), 3))
        p.drawLine(x0 + L, ly, x1 - L, ly)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("WindowMain")
        MainWindow.resize(320, 480)
        MainWindow.setMinimumSize(QSize(320, 480))
        MainWindow.setMaximumSize(QSize(320, 480))
        MainWindow.setWindowTitle("崩坏3bilibili渠道服登录程序")

        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName("centralWidget")
        self.verticalLayout = QVBoxLayout(self.centralWidget)
        self.verticalLayout.setSpacing(14)
        self.verticalLayout.setContentsMargins(24, 4, 24, 14)
        self.verticalLayout.setObjectName("verticalLayout")

        # 顶部关闭按钮
        self.horizontalLayoutTop = QHBoxLayout()
        self.horizontalLayoutTop.setSpacing(0)
        self.horizontalLayoutTop.setObjectName("horizontalLayoutTop")
        self.horizontalSpacerTop = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.horizontalLayoutTop.addItem(self.horizontalSpacerTop)
        self.pBtClose = QPushButton(self.centralWidget)
        self.pBtClose.setMinimumSize(QSize(22, 22))
        self.pBtClose.setMaximumSize(QSize(22, 22))
        self.pBtClose.setText("×")
        self.pBtClose.setFlat(True)
        self.pBtClose.setStyleSheet("font-size: 16px;")
        self.pBtClose.setObjectName("pBtClose")
        self.pBtClose.setCursor(QCursor(Qt.PointingHandCursor))
        self.horizontalLayoutTop.addWidget(self.pBtClose)
        self.verticalLayout.addLayout(self.horizontalLayoutTop)

        self.verticalSpacerTop = QSpacerItem(20, 18, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacerTop)

        # 标题
        self.labelTitle = QLabel(self.centralWidget)
        self.labelTitle.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.labelTitle.setText("崩坏3 bilibili渠道服登录")
        self.labelTitle.setAlignment(Qt.AlignCenter)
        self.labelTitle.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.labelTitle.setObjectName("labelTitle")
        self.verticalLayout.addWidget(self.labelTitle)

        # 扫码动画 (登录阶段隐藏, 扫码阶段自动显示)
        self.scan_frame = ScanFrame(self.centralWidget)
        self.scan_frame.setVisible(False)
        self.verticalLayout.addWidget(self.scan_frame)

        self.verticalSpacer1 = QSpacerItem(20, 18, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacer1)

        # 账号输入框
        self.lineEditAccount = QLineEdit(self.centralWidget)
        self.lineEditAccount.setMinimumSize(QSize(0, 40))
        self.lineEditAccount.setAlignment(Qt.AlignCenter)
        self.lineEditAccount.setPlaceholderText("请输入账号")
        self.lineEditAccount.setClearButtonEnabled(True)
        self.lineEditAccount.setObjectName("lineEditAccount")
        self.verticalLayout.addWidget(self.lineEditAccount)
        self.lineEditAccount.installEventFilter(self.scan_frame)  # 动画阶段检测

        self.verticalSpacer2 = QSpacerItem(20, 12, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacer2)

        # 密码输入框
        self.lineEditPwd = QLineEdit(self.centralWidget)
        self.lineEditPwd.setMinimumSize(QSize(0, 40))
        self.lineEditPwd.setEchoMode(QLineEdit.Password)
        self.lineEditPwd.setAlignment(Qt.AlignCenter)
        self.lineEditPwd.setPlaceholderText("请输入密码")
        self.lineEditPwd.setClearButtonEnabled(False)  # 我们用自定义眼睛图标
        self.lineEditPwd.setObjectName("lineEditPwd")
        self.verticalLayout.addWidget(self.lineEditPwd)

        self.verticalSpacer3 = QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacer3)

        # 保存密码复选框
        self.horizontalLayoutOptions = QHBoxLayout()
        self.horizontalLayoutOptions.setObjectName("horizontalLayoutOptions")
        self.checkBoxSavePwd = QCheckBox(self.centralWidget)
        self.checkBoxSavePwd.setText("保存密码")
        self.checkBoxSavePwd.setObjectName("checkBoxSavePwd")
        self.checkBoxSavePwd.setCursor(QCursor(Qt.PointingHandCursor))
        self.horizontalLayoutOptions.addWidget(self.checkBoxSavePwd)
        self.horizontalSpacerOptions = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.horizontalLayoutOptions.addItem(self.horizontalSpacerOptions)
        self.verticalLayout.addLayout(self.horizontalLayoutOptions)

        self.verticalSpacer4 = QSpacerItem(20, 12, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacer4)

        # 登录按钮 - 粉色主题
        self.pBtLogin = QPushButton(self.centralWidget)
        self.pBtLogin.setMinimumSize(QSize(0, 42))
        self.pBtLogin.setText("登录")
        self.pBtLogin.setStyleSheet("""
            QPushButton {
                background-color: #FB7299;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #fc8bab; }
            QPushButton:pressed { background-color: #e45c84; }
            QPushButton:disabled { background-color: #f5b5c8; color: #ffffff; }
        """)
        self.pBtLogin.setCursor(QCursor(Qt.PointingHandCursor))
        self.pBtLogin.setObjectName("pBtLogin")
        self.verticalLayout.addWidget(self.pBtLogin)

        self.verticalSpacer5 = QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacer5)

        # 清除登录信息按钮 (v1.3: 恢复原生, 两态功能文本均不变)
        self.pBtClearLogin = QPushButton(self.centralWidget)
        self.pBtClearLogin.setMinimumSize(QSize(0, 34))
        self.pBtClearLogin.setText("清除当前登录信息")
        self.pBtClearLogin.setCursor(QCursor(Qt.PointingHandCursor))
        self.pBtClearLogin.setObjectName("pBtClearLogin")
        self.verticalLayout.addWidget(self.pBtClearLogin)

        self.verticalSpacerBottom = QSpacerItem(20, 18, QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.verticalLayout.addItem(self.verticalSpacerBottom)

        # 状态标签
        self.labelStatus = QLabel(self.centralWidget)
        self.labelStatus.setText("请输入账号密码登录")
        self.labelStatus.setAlignment(Qt.AlignCenter)
        self.labelStatus.setWordWrap(True)
        self.labelStatus.setObjectName("labelStatus")
        self.verticalLayout.addWidget(self.labelStatus)

        MainWindow.setCentralWidget(self.centralWidget)

        # 连接信号
        self.pBtClose.clicked.connect(MainWindow.close)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("WindowMain", "崩坏3bilibili渠道服登录程序"))
        self.pBtClose.setText(_translate("WindowMain", "×"))
        self.labelTitle.setText(_translate("WindowMain", "崩坏3 bilibili渠道服登录"))
        self.lineEditAccount.setPlaceholderText(_translate("WindowMain", "请输入账号"))
        self.lineEditPwd.setPlaceholderText(_translate("WindowMain", "请输入密码"))
        self.checkBoxSavePwd.setText(_translate("WindowMain", "保存密码"))
        self.pBtLogin.setText(_translate("WindowMain", "登录"))
        self.pBtClearLogin.setText(_translate("WindowMain", "清除当前登录信息"))
        self.labelStatus.setText(_translate("WindowMain", "请输入账号密码登录"))


class EyeIconHelper:
    """眼睛图标生成器（移植自 v1.1 C++ 版）"""

    @staticmethod
    def make_eye_icon(open_eye: bool) -> QIcon:
        pm = QPixmap(20, 20)
        pm.fill(Qt.transparent)
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing, True)
        color = QColor(90, 90, 90)
        pen = QPen(color, 1.6)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        # 眼睛轮廓
        painter.drawEllipse(QPointF(10, 10), 8.0, 4.8)
        painter.setBrush(color)
        painter.drawEllipse(QPointF(10, 10), 2.2, 2.2)
        if not open_eye:
            # 划线表示关闭
            pen = QPen(color, 1.8)
            painter.setPen(pen)
            painter.drawLine(QPointF(3.5, 16.5), QPointF(16.5, 3.5))
        painter.end()
        return QIcon(pm)
