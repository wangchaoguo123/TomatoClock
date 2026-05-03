from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QPainter, QPen, QColor, QFont
from src.ui.styles import COLORS

class ProgressRing(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._progress = 1.0
        self._time_text = "25:00"
        self._cycle_text = "0/4"
        self._phase_color = COLORS['focus_color']
        self.setMinimumSize(250, 250)

    def set_progress(self, value: float):
        self._progress = max(0.0, min(1.0, value))
        self.update()

    def set_time_text(self, text: str):
        self._time_text = text
        self.update()

    def set_cycle_text(self, text: str):
        self._cycle_text = text
        self.update()

    def set_phase(self, phase: str):
        color_map = {
            "focus": COLORS['focus_color'],
            "short_break": COLORS['short_break_color'],
            "long_break": COLORS['long_break_color']
        }
        self._phase_color = color_map.get(phase, COLORS['focus_color'])
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(10, 10, -10, -10)
        center = rect.center()
        radius = min(rect.width(), rect.height()) / 2

        # 背景圆环
        pen_bg = QPen(QColor("#E5E5EA"), 12, Qt.SolidLine)
        pen_bg.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_bg)
        painter.drawArc(rect, 90 * 16, -360 * 16)

        # 进度圆环
        pen = QPen(QColor(self._phase_color), 12, Qt.SolidLine)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        span = int(-360 * 16 * self._progress)
        painter.drawArc(rect, 90 * 16, span)

        # 时间文字
        font = QFont("Consolas", 36, QFont.Bold)
        painter.setFont(font)
        painter.setPen(QColor(COLORS['text_primary']))
        painter.drawText(rect, Qt.AlignCenter, self._time_text)

        # 周期文字
        small_rect = QRectF(center.x() - 30, center.y() + 30, 60, 20)
        font_small = QFont("Arial", 12)
        painter.setFont(font_small)
        painter.setPen(QColor(COLORS['text_secondary']))
        painter.drawText(small_rect, Qt.AlignCenter, self._cycle_text)
