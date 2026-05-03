import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import List, Optional, Dict, Any, Union
from src.data.models import SessionRecord


DEFAULT_DATA = {
    "sessions": [],
    "settings": {
        "focus_duration": 25,
        "short_break_duration": 5,
        "long_break_duration": 15,
        "cycles_before_long_break": 4,
        "auto_start_break": False,
        "auto_start_focus": False,
        "notification_sound": True
    },
    "achievements": {}
}


class DataStore:
    """数据存储类。
    
    负责管理番茄钟数据的持久化存储和读取。
    """
    def __init__(self, filepath: Union[str, Path]):
        """初始化数据存储。
        
        Args:
            filepath: 数据文件的完整路径
        """
        self.filepath = Path(filepath)
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """确保数据文件存在，不存在则创建默认数据。"""
        if not self.filepath.exists():
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            self._write_json(DEFAULT_DATA.copy())

    def load(self) -> Dict[str, Any]:
        """加载数据。
        
        Returns:
            完整的数据字典
            
        Raises:
            KeyError: 数据缺少必要键，会自动恢复
            json.JSONDecodeError: JSON解析错误，会自动恢复
        """
        try:
            data = self._read_json()
            self._validate_data(data)
            return data
        except (json.JSONDecodeError, KeyError):
            self._recover_from_corruption()
            return DEFAULT_DATA.copy()

    def save(self, data: Dict[str, Any]):
        """保存数据。
        
        Args:
            data: 要保存的完整数据字典
        """
        self._write_json(data)

    def add_session(self, session_type: str, duration: int, task_name: str = "", completed: bool = False) -> "SessionRecord":
        """添加会话记录。
        
        Args:
            session_type: 会话类型（focus/short_break/long_break）
            duration: 持续时长（分钟）
            task_name: 任务名称（可选）
            completed: 是否已完成（默认 False）
            
        Returns:
            SessionRecord 对象
        """
        # 验证 session_type
        valid_types = {"focus", "short_break", "long_break"}
        if session_type not in valid_types:
            session_type = "focus"  # 默认回退到 focus
        
        # 验证 duration
        duration = max(1, min(120, duration))
        
        session = SessionRecord(
            type=session_type,
            duration_minutes=duration,
            task_name=task_name
        )
        if completed:
            session.mark_complete()
        data = self.load()
        data["sessions"].append(session.to_dict())
        self.save(data)
        return session

    def get_sessions(self, type_filter: Optional[str] = None) -> List[Dict]:
        """获取会话记录。
        
        Args:
            type_filter: 可选，按类型筛选（focus/short_break/long_break）
            
        Returns:
            会话记录列表
        """
        data = self.load()
        sessions = data["sessions"]
        if type_filter:
            sessions = [s for s in sessions if s["type"] == type_filter]
        return sessions

    def update_settings(self, key: str, value: Any):
        """更新配置项。
        
        Args:
            key: 配置键
            value: 配置值
        """
        data = self.load()
        if key in data["settings"]:
            data["settings"][key] = value
            self.save(data)

    def _read_json(self) -> Dict[str, Any]:
        """从文件读取JSON数据。"""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _write_json(self, data: Dict[str, Any]):
        """写入JSON数据到文件，使用原子操作确保数据安全。"""
        temp_path = None
        try:
            # 使用临时文件写入，然后原子重命名
            temp_dir = self.filepath.parent
            fd, temp_path = tempfile.mkstemp(
                suffix='.json',
                prefix='tomato_',
                dir=temp_dir,
                text=False
            )
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
            # 设置文件权限（仅当前用户可读写）
            try:
                os.chmod(temp_path, 0o600)
            except:
                pass  # 如果权限设置失败，继续
            
            # 原子重命名
            os.replace(temp_path, str(self.filepath))
            
        except Exception:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except:
                    pass
            raise

    def _validate_data(self, data: Dict[str, Any]):
        """验证数据完整性和类型。
        
        Args:
            data: 要验证的数据字典
            
        Raises:
            KeyError: 缺少必要键
            TypeError: 数据类型不正确
        """
        required_keys = ["sessions", "settings", "achievements"]
        for key in required_keys:
            if key not in data:
                raise KeyError(f"Missing required key: {key}")
        
        # 验证数据类型
        if not isinstance(data["sessions"], list):
            raise TypeError("sessions 必须是列表")
        if not isinstance(data["settings"], dict):
            raise TypeError("settings 必须是字典")
        if not isinstance(data["achievements"], dict):
            raise TypeError("achievements 必须是字典")
        
        # 验证每个 session 的结构
        for i, session in enumerate(data["sessions"]):
            if not isinstance(session, dict):
                raise TypeError(f"session[{i}] 必须是字典")
            required_session_keys = ["id", "type", "duration_minutes", "started_at", "completed_at", "completed", "task_name"]
            for key in required_session_keys:
                if key not in session:
                    raise KeyError(f"session[{i}] missing key: {key}")

    def _recover_from_corruption(self):
        """从数据损坏中恢复。"""
        bak_path = str(self.filepath) + ".bak"
        if self.filepath.exists():
            shutil.copy2(str(self.filepath), bak_path)
        self._write_json(DEFAULT_DATA.copy())
        try:
            # 只在非测试环境中显示消息框
            import sys
            if 'pytest' not in sys.modules:
                from PyQt5.QtWidgets import QMessageBox
                QMessageBox.warning(None, "数据恢复", "数据文件已损坏，已自动恢复默认数据。")
        except (ImportError, RuntimeError):
            # 忽略 Qt 不可用的情况
            pass