from PyQt5.QtCore import QObject, QTimer, pyqtSignal

DEFAULT_FOCUS_DURATION = 25 * 60  # 25分钟专注时长


class Timer(QObject):
    """番茄钟计时器核心类。
    
    管理计时状态、发出信号通知UI更新。
    """
    tick = pyqtSignal(int)
    completed = pyqtSignal(str)
    state_changed = pyqtSignal(str)

    def __init__(self, duration_seconds: int = DEFAULT_FOCUS_DURATION, 
                 session_type: str = "focus", parent=None):
        """初始化计时器。
        
        Args:
            duration_seconds: 倒计时总时长（秒）
            session_type: 会话类型（focus/short_break/long_break）
            parent: 父QObject
        """
        super().__init__(parent)
        self._duration = duration_seconds
        self._remaining = duration_seconds
        self._state = "IDLE"
        self._session_type = session_type
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timeout)

    @property
    def state(self) -> str:
        """获取当前计时器状态。"""
        return self._state

    @property
    def remaining_seconds(self) -> int:
        """获取剩余秒数。"""
        return self._remaining

    def start(self):
        """开始或恢复计时。"""
        if self._state == "IDLE":
            self._remaining = self._duration
        self._state = "RUNNING"
        self._timer.start(1000)
        self.state_changed.emit(self._state)

    def pause(self):
        """暂停计时。"""
        if self._state == "RUNNING":
            self._timer.stop()
            self._state = "PAUSED"
            self.state_changed.emit(self._state)

    def resume(self):
        """从暂停状态恢复计时。"""
        if self._state == "PAUSED":
            self._state = "RUNNING"
            self._timer.start(1000)
            self.state_changed.emit(self._state)

    def reset(self):
        """重置计时器到初始状态。"""
        self._timer.stop()
        self._remaining = self._duration
        self._state = "IDLE"
        self.state_changed.emit(self._state)

    def update_duration(self, seconds: int):
        """更新计时总时长。
        
        Args:
            seconds: 新的总时长（秒）
        """
        was_running = self._state == "RUNNING"
        self._timer.stop()
        self._duration = seconds
        self._remaining = seconds
        self._state = "IDLE"
        if was_running:
            self.start()

    @property
    def duration_seconds(self) -> int:
        """获取计时总时长。"""
        return self._duration

    def _on_timeout(self):
        """定时器超时回调（内部方法）。"""
        self._remaining -= 1
        self.tick.emit(self._remaining)
        if self._remaining <= 0:
            self._timer.stop()
            self._state = "COMPLETED"
            self.completed.emit(self._session_type)
            self.state_changed.emit(self._state)

    def set_session_type(self, session_type: str):
        """设置会话类型。
        
        Args:
            session_type: 会话类型（focus/short_break/long_break）
        """
        self._session_type = session_type
