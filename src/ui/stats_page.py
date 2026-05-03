# 标准库导入
from datetime import datetime, timedelta

# 第三方库导入
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QFont
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTableWidget, QTableWidgetItem, QTabWidget, 
                             QHeaderView)

# 本地模块导入
from src.data.store import DataStore
from src.ui.styles import COLORS

class BarChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self.setMinimumHeight(150)
        self.setStyleSheet(f"background-color: {COLORS['card_bg']}; border-radius: 8px;")

    def set_data(self, data: list):
        self._data = data
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if not self._data:
            painter.setPen(QColor(COLORS['text_secondary']))
            painter.drawText(self.rect(), Qt.AlignCenter, "暂无数据")
            return
        
        rect = self.rect().adjusted(20, 10, -20, -30)
        max_val = max(self._data) if self._data else 1
        bar_width = rect.width() / len(self._data) if self._data else 0
        gap = 4
        
        for i, val in enumerate(self._data):
            bar_height = int((val / max_val) * (rect.height() - 20) if max_val > 0 else 0)
            x = int(rect.x() + i * bar_width + gap)
            y = int(rect.bottom() - bar_height)
            w = int(bar_width - gap * 2)
            if w < 2 or bar_height < 2:
                continue
            painter.setBrush(QColor(COLORS['primary']))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(x, y, w, bar_height, 4, 4)
            
            # 日期标签
            painter.setPen(QColor(COLORS['text_secondary']))
            font = QFont("Arial", 8)
            painter.setFont(font)
            painter.drawText(x, int(rect.bottom() + 15), w, 15, Qt.AlignCenter, str(i+1))


class StatsPage(QWidget):
    # 会话类型映射
    TYPE_MAP = {"focus": "专注", "short_break": "短休息", "long_break": "长休息"}
    
    def __init__(self, store: DataStore, parent=None):
        super().__init__(parent)
        self.store = store
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        tabs = QTabWidget()
        tabs.addTab(self._create_stats_tab(), "今日")
        tabs.addTab(self._create_history_tab(), "历史记录")
        layout.addWidget(tabs)

    def _create_stats_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)

        cards_layout = QHBoxLayout()
        self.today_count_label = self._create_card("番茄数", "0")
        self.today_duration_label = self._create_card("专注时长", "0min")
        cards_layout.addWidget(self.today_count_label)
        cards_layout.addWidget(self.today_duration_label)
        layout.addLayout(cards_layout)

        self.chart_widget = BarChartWidget()
        layout.addWidget(self.chart_widget)

        return widget

    def _create_history_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["类型", "时长", "时间", "状态"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        return widget

    def _create_card(self, title: str, value: str) -> QLabel:
        label = QLabel(f"<h1>{value}</h1><p>{title}</p>")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"""
            QLabel {{
                background-color: {COLORS['card_bg']};
                border-radius: 12px;
                padding: 20px;
            }}
        """)
        return label

    def refresh(self):
        sessions = self.store.get_sessions()
        today = datetime.now().date()
        today_sessions = [s for s in sessions if s.get("completed_at") and datetime.fromisoformat(s["completed_at"]).date() == today]
        
        focus_count = len([s for s in today_sessions if s["type"] == "focus"])
        total_min = sum(s.get("duration_minutes", 25) for s in today_sessions if s["type"] == "focus")
        hours = total_min // 60
        mins = total_min % 60

        self.today_count_label.setText(f"<h1>{focus_count}</h1><p>番茄数</p>")
        self.today_duration_label.setText(f"<h1>{hours}h{mins}m</h1><p>专注时长</p>")

        self.table.setRowCount(len(sessions))
        for i, s in enumerate(reversed(sessions)):
            self.table.setItem(i, 0, QTableWidgetItem(self.TYPE_MAP.get(s["type"], s["type"])))
            self.table.setItem(i, 1, QTableWidgetItem(f"{s.get('duration_minutes', 25)}min"))
            self.table.setItem(i, 2, QTableWidgetItem(s.get("completed_at", "")[:16]))
            self.table.setItem(i, 3, QTableWidgetItem("已完成" if s.get("completed") else "中断"))

        # 更新柱状图 - 最近 7 天每日番茄数
        daily_counts = []
        today = datetime.now().date()
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            count = len([s for s in sessions if s.get("completed_at") and datetime.fromisoformat(s["completed_at"]).date() == day and s["type"] == "focus"])
            daily_counts.append(count)
        self.chart_widget.set_data(daily_counts)
