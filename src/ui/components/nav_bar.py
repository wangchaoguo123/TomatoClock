from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import pyqtSignal
from src.ui.styles import COLORS

class NavBar(QWidget):
    page_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._buttons = []
        self._current_index = 0
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(10)

        items = [("计时器", 0), ("统计", 1), ("设置", 2)]
        for text, index in items:
            btn = QPushButton(text)
            btn.setFixedHeight(40)
            btn.setProperty("index", index)
            btn.clicked.connect(lambda checked, idx=index: self._on_click(idx))
            self._buttons.append(btn)
            layout.addWidget(btn)

        self._update_button_styles()

    def _on_click(self, index: int):
        self._current_index = index
        self._update_button_styles()
        self.page_changed.emit(index)

    def _update_button_styles(self):
        for i, btn in enumerate(self._buttons):
            if i == self._current_index:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {COLORS['primary']};
                        color: white;
                        border: none;
                        border-radius: 8px;
                        padding: 8px 16px;
                        font-weight: bold;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {COLORS['card_bg']};
                        color: {COLORS['text_primary']};
                        border: 1px solid #E5E5EA;
                        border-radius: 8px;
                        padding: 8px 16px;
                    }}
                    QPushButton:hover {{
                        background-color: #F0F0F5;
                    }}
                """)
