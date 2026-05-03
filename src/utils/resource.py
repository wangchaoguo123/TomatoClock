import sys
from pathlib import Path


def resource_path(relative_path: str) -> str:
    """获取资源文件的绝对路径，支持开发环境和 PyInstaller 打包后环境"""
    if getattr(sys, 'frozen', False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent.parent
    return str(base_path / relative_path)
