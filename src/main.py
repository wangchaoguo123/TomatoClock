import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from src.ui.main_window import MainWindow
from src.utils.resource import resource_path

def main():
    # 设置 Windows 任务栏 AppUserModelID（让任务栏图标正确显示）
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TomatoClock.App.1")

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 设置应用级窗口图标（所有窗口的默认图标）
    icon_path = resource_path("img/tb.ico")
    app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
