from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QObject, pyqtSignal
from src.utils.resource import resource_path

class TrayIcon(QObject):
    """系统托盘图标管理"""
    show_main_window = pyqtSignal()
    quit_app = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tray = None
        self._setup_tray()

    def _setup_tray(self):
        icon_path = resource_path("img/tb.ico")
        self._tray = QSystemTrayIcon(QIcon(icon_path), self)
        self._tray.setToolTip("TomatoClock")

        # 创建右键菜单
        menu = QMenu()
        show_action = QAction("显示主窗口", menu)
        show_action.triggered.connect(self.show_main_window.emit)
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self.quit_app.emit)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)

        # 双击托盘图标恢复主窗口
        self._tray.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_main_window.emit()

    def show(self):
        if self._tray:
            self._tray.show()

    def hide(self):
        if self._tray:
            self._tray.hide()

    def show_message(self, title: str, message: str, icon: int = QSystemTrayIcon.MessageIcon.Information, duration: int = 3000):
        if self._tray:
            self._tray.showMessage(title, message, icon, duration)

    def get_tray_icon(self):
        return self._tray
