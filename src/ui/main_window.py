from pathlib import Path
from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QStackedWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCloseEvent
from src.ui.styles import STYLESHEET
from src.ui.components.nav_bar import NavBar
from src.ui.timer_page import TimerPage
from src.ui.stats_page import StatsPage
from src.ui.settings_page import SettingsPage
from src.ui.tray_icon import TrayIcon
from src.data.store import DataStore
from src.utils.app_dirs import get_data_file_path, migrate_old_data

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 数据路径：优先使用用户目录，自动迁移旧数据
        old_path = Path(__file__).resolve().parent.parent.parent / "data" / "records.json"
        new_path = get_data_file_path()
        migrate_old_data(old_path, new_path)
        
        self.store = DataStore(new_path)
        self._setup_ui()
        self._setup_tray()
        self._connect_signals()

    def _setup_ui(self):
        self.setWindowTitle("TomatoClock")
        self.setFixedSize(400, 650)
        self.setStyleSheet(STYLESHEET)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.timer_page = TimerPage(self.store)
        self.stats_page = StatsPage(self.store)
        self.settings_page = SettingsPage(self.store)

        self.stack.addWidget(self.timer_page)
        self.stack.addWidget(self.stats_page)
        self.stack.addWidget(self.settings_page)

        layout.addWidget(self.stack)

        self.nav = NavBar()
        layout.addWidget(self.nav)

    def _setup_tray(self):
        """设置系统托盘"""
        self.tray = TrayIcon(self)
        self.tray.show_main_window.connect(self._restore_from_tray)
        self.tray.quit_app.connect(self._quit_app)
        self.tray.show()

    def _restore_from_tray(self):
        """从托盘恢复主窗口"""
        self.stats_page.refresh()
        self.settings_page.refresh_achievements()
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _quit_app(self):
        """退出应用"""
        self.tray.hide()
        self.close()

    def closeEvent(self, event: QCloseEvent):
        """关闭事件：最小化到托盘而不是退出"""
        event.ignore()
        self.hide()
        self.tray.show_message("TomatoClock", "番茄时钟正在后台运行")

    def _connect_signals(self):
        self.nav.page_changed.connect(self.stack.setCurrentIndex)
        self.nav.page_changed.connect(self._on_page_changed)
        self.settings_page.settings_changed.connect(self.timer_page.on_settings_changed)

    def _on_page_changed(self, index: int):
        """页面切换时刷新数据"""
        if index == 1:  # 统计页索引
            self.stats_page.refresh()
        elif index == 2:  # 设置页索引
            self.settings_page.refresh_achievements()
