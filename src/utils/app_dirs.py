import platform
import shutil
from pathlib import Path
from typing import Optional, Union


def get_app_data_dir() -> Path:
    """获取应用数据目录（跨平台）"""
    system = platform.system()
    app_name = "TomatoClock"
    
    if system == "Windows":
        from os import environ
        base_path = Path(environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif system == "Darwin":  # macOS
        base_path = Path.home() / "Library" / "Application Support"
    else:  # Linux
        base_path = Path.home() / ".local" / "share"
    
    return base_path / app_name


def get_data_file_path() -> Path:
    """获取 records.json 的完整路径"""
    return get_app_data_dir() / "records.json"


def migrate_old_data(old_path: Union[str, Path], new_path: Union[str, Path]) -> bool:
    """迁移旧数据到新路径（如果旧数据存在且新数据不存在）"""
    old_path = Path(old_path)
    new_path = Path(new_path)
    
    if old_path.exists() and not new_path.exists():
        new_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old_path, new_path)
        return True
    return False
