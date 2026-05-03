from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QPushButton

from src.core.session import SessionManager
from src.core.timer import Timer
from src.data.store import DataStore
from src.services.achievement import AchievementService
from src.services.notification import NotificationService
from src.ui.components.progress_ring import ProgressRing
from src.ui.styles import COLORS

# 阶段标签映射
PHASE_LABELS = {
    "focus": "专注中...",
    "short_break": "短休息",
    "long_break": "长休息"
}


class TimerPage(QWidget):
    """计时器页面。
    
    显示计时进度环、控制按钮和当前状态标签。
    """
    settings_changed = pyqtSignal()

    def __init__(self, store: DataStore, parent=None):
        """初始化计时器页面。
        
        Args:
            store: 数据存储实例
            parent: 父QWidget
        """
        super().__init__(parent)
        self.store = store
        self.session = SessionManager()
        self.timer = Timer(duration_seconds=store.load()["settings"]["focus_duration"] * 60)
        self.notifier = NotificationService()
        self.achievement_svc = AchievementService()
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        """设置用户界面布局。"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 40, 30, 30)
        layout.setSpacing(20)

        self.ring = ProgressRing()
        layout.addWidget(self.ring, alignment=Qt.AlignCenter)

        self.status_label = QLabel(PHASE_LABELS[self.session.current_phase])
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(f"font-size: 18px; color: {COLORS['text_primary']}; font-weight: bold;")
        layout.addWidget(self.status_label)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        self.start_btn = QPushButton("开始")
        self.start_btn.setFixedHeight(45)
        self.start_btn.clicked.connect(self._toggle_start)

        self.reset_btn = QPushButton("重置")
        self.reset_btn.setFixedHeight(45)
        self.reset_btn.clicked.connect(self._reset)
        self.reset_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['card_bg']};
                color: {COLORS['text_primary']};
                border: 1px solid #E5E5EA;
                border-radius: 8px;
            }}
        """)

        self.skip_btn = QPushButton("跳过")
        self.skip_btn.setFixedHeight(45)
        self.skip_btn.clicked.connect(self._skip)
        self.skip_btn.setStyleSheet(self.reset_btn.styleSheet())

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.reset_btn)
        btn_layout.addWidget(self.skip_btn)
        layout.addLayout(btn_layout)

        self._update_display()

    def _connect_signals(self):
        """连接信号槽。"""
        self.timer.tick.connect(self._on_tick)
        self.timer.completed.connect(self._on_completed)
        self.timer.state_changed.connect(self._on_state_changed)

    def _toggle_start(self):
        """切换开始/暂停状态。"""
        if self.timer.state == "IDLE" or self.timer.state == "COMPLETED":
            self.timer.start()
        elif self.timer.state == "RUNNING":
            self.timer.pause()
        elif self.timer.state == "PAUSED":
            self.timer.resume()

    def _reset(self):
        """重置计时器和会话状态。"""
        self.timer.reset()
        self.session.reset()
        self._update_display()

    def _skip(self):
        """跳过当前阶段，进入下一阶段。"""
        self.session.skip_phase()
        self.timer.reset()
        self._update_duration()
        self._update_display()

    def _on_tick(self, remaining: int):
        """每秒更新显示。
        
        Args:
            remaining: 剩余秒数
        """
        mins = remaining // 60
        secs = remaining % 60
        self.ring.set_time_text(f"{mins:02d}:{secs:02d}")
        total = self.timer.duration_seconds
        self.ring.set_progress(remaining / total)

    def _on_completed(self, session_type: str):
        """计时完成回调。
        
        Args:
            session_type: 完成的会话类型
        """
        # 加载一次数据复用
        data = self.store.load()
        settings = data["settings"]
        
        duration = self.session.get_phase_duration(settings)
        self.store.add_session(
            session_type=self.session.current_phase,
            duration=duration,
            completed=True
        )
        
        # 重新加载数据（包含新增的 session）
        data = self.store.load()
        
        # 检查成就
        new_achievements = self.achievement_svc.check_achievements(data["sessions"], data.get("achievements", {}))
        all_achievements = self.achievement_svc.get_all_achievements()
        for key, achievement_unlock in new_achievements.items():
            data["achievements"][key] = achievement_unlock
            achievement_name = all_achievements[key]["name"]
            self.notifier.show_notification("成就解锁", f"恭喜解锁: {achievement_name}")
        self.store.save(data)
        
        self.session.complete_phase()
        self.timer.reset()
        self._update_duration()
        self._update_display()
        
        # 自动开始下一个阶段
        if self.session.current_phase in ("short_break", "long_break") and settings.get("auto_start_break"):
            self.timer.start()
        elif self.session.current_phase == "focus" and settings.get("auto_start_focus"):
            self.timer.start()

    def _on_state_changed(self, state: str):
        """状态变更时更新按钮文本。
        
        Args:
            state: 新状态
        """
        if state == "RUNNING":
            self.start_btn.setText("暂停")
        elif state == "PAUSED":
            self.start_btn.setText("继续")
        else:
            self.start_btn.setText("开始")

    def _update_display(self):
        """更新显示界面。"""
        mins = self.timer.remaining_seconds // 60
        secs = self.timer.remaining_seconds % 60
        self.ring.set_time_text(f"{mins:02d}:{secs:02d}")
        self.ring.set_progress(1.0)
        self.ring.set_cycle_text(f"{self.session.cycle_count}/{self.session.total_cycles}")
        self.ring.set_phase(self.session.current_phase)
        self.status_label.setText(PHASE_LABELS[self.session.current_phase])

    def _update_duration(self):
        """从设置更新计时器时长。"""
        settings = self.store.load()["settings"]
        duration = self.session.get_phase_duration(settings)
        self.timer.update_duration(duration * 60)

    def on_settings_changed(self):
        """设置变更时的回调。"""
        settings = self.store.load()["settings"]
        self.session = SessionManager(settings["cycles_before_long_break"])
        self.notifier.set_sound_enabled(settings["notification_sound"])
        self._update_duration()
        self._update_display()
