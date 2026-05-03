from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QSlider, QCheckBox, QSpinBox, QHBoxLayout, QGridLayout
from PyQt5.QtCore import Qt, pyqtSignal
from src.data.store import DataStore
from src.ui.styles import COLORS
from src.ui.components.achievement_badge import AchievementBadge
from src.services.achievement import AchievementService


class SettingsPage(QWidget):
    settings_changed = pyqtSignal()

    def __init__(self, store: DataStore, parent=None):
        super().__init__(parent)
        self.store = store
        self.achievement_svc = AchievementService()
        self._setup_ui()
        self._load_settings()
        self._connect_signals()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # 时长设置
        duration_group = QLabel("时长设置")
        duration_group.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(duration_group)

        grid = QGridLayout()
        grid.setSpacing(15)

        self.focus_slider, focus_widget = self._create_slider("专注时长", 5, 60)
        self.short_slider, short_widget = self._create_slider("短休息", 1, 30)
        self.long_slider, long_widget = self._create_slider("长休息", 5, 60)
        self.cycle_spin = QSpinBox()
        self.cycle_spin.setRange(1, 10)
        self.cycle_spin.setValue(4)

        grid.addWidget(QLabel("专注时长（分钟）"), 0, 0)
        grid.addWidget(focus_widget, 0, 1)
        grid.addWidget(QLabel("短休息（分钟）"), 1, 0)
        grid.addWidget(short_widget, 1, 1)
        grid.addWidget(QLabel("长休息（分钟）"), 2, 0)
        grid.addWidget(long_widget, 2, 1)
        grid.addWidget(QLabel(f"长休息间隔周期"), 3, 0)
        grid.addWidget(self.cycle_spin, 3, 1)
        layout.addLayout(grid)

        # 开关设置
        options_group = QLabel("选项")
        options_group.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(options_group)

        self.auto_break_cb = QCheckBox("自动开始休息")
        self.auto_focus_cb = QCheckBox("自动开始专注")
        self.sound_cb = QCheckBox("通知音效")
        layout.addWidget(self.auto_break_cb)
        layout.addWidget(self.auto_focus_cb)
        layout.addWidget(self.sound_cb)

        # 成就展示
        achievement_group = QLabel("成就")
        achievement_group.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['text_primary']};")
        layout.addWidget(achievement_group)

        self.achievement_grid = QGridLayout()
        self.achievement_grid.setSpacing(10)
        layout.addLayout(self.achievement_grid)

        self._load_achievements()

    def _create_slider(self, label: str, min_val: int, max_val: int) -> tuple:
        """创建带标签的滑块。
        
        Returns:
            (QSlider, QWidget) 滑块实例和容器
        """
        slider = QSlider(Qt.Horizontal)
        slider.setRange(min_val, max_val)
        value_label = QLabel(str(min_val))
        slider.valueChanged.connect(lambda v: value_label.setText(str(v)))
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(slider)
        layout.addWidget(value_label)
        return slider, container

    def _load_settings(self):
        data = self.store.load()
        settings = data["settings"]
        self.focus_slider.setValue(settings["focus_duration"])
        self.short_slider.setValue(settings["short_break_duration"])
        self.long_slider.setValue(settings["long_break_duration"])
        self.cycle_spin.setValue(settings["cycles_before_long_break"])
        self.auto_break_cb.setChecked(settings["auto_start_break"])
        self.auto_focus_cb.setChecked(settings["auto_start_focus"])
        self.sound_cb.setChecked(settings["notification_sound"])

    def _connect_signals(self):
        self.focus_slider.valueChanged.connect(lambda v: self._save("focus_duration", v))
        self.short_slider.valueChanged.connect(lambda v: self._save("short_break_duration", v))
        self.long_slider.valueChanged.connect(lambda v: self._save("long_break_duration", v))
        self.cycle_spin.valueChanged.connect(lambda v: self._save("cycles_before_long_break", v))
        self.auto_break_cb.stateChanged.connect(lambda s: self._save("auto_start_break", bool(s)))
        self.auto_focus_cb.stateChanged.connect(lambda s: self._save("auto_start_focus", bool(s)))
        self.sound_cb.stateChanged.connect(lambda s: self._save("notification_sound", bool(s)))

    def _save(self, key: str, value):
        """保存设置，添加值范围验证。"""
        # 值范围验证
        if key in ["focus_duration", "short_break_duration", "long_break_duration"]:
            value = max(1, min(120, value))
        elif key == "cycles_before_long_break":
            value = max(1, min(20, value))
        elif key in ["auto_start_break", "auto_start_focus", "notification_sound"]:
            value = bool(value)
        
        self.store.update_settings(key, value)
        self.settings_changed.emit()

    def _load_achievements(self):
        data = self.store.load()
        achievements = data.get("achievements", {})
        all_defs = self.achievement_svc.get_all_achievements()
        
        for i, (key, info) in enumerate(all_defs.items()):
            row = i // 3
            col = i % 3
            unlocked = key in achievements
            badge = AchievementBadge(info["name"], info["desc"], unlocked)
            self.achievement_grid.addWidget(badge, row, col)

    def refresh_achievements(self):
        """刷新成就列表显示"""
        # 清空当前成就网格
        while self.achievement_grid.count():
            child = self.achievement_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        # 重新加载并显示成就
        self._load_achievements()
