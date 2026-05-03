from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from src.ui.styles import COLORS

class AchievementBadge(QWidget):
    def __init__(self, name: str, description: str, unlocked: bool = False, parent=None):
        super().__init__(parent)
        self._name = name
        self._description = description
        self._unlocked = unlocked
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setAlignment(Qt.AlignCenter)

        icon = QLabel("🔒" if not self._unlocked else "🍅")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet(f"font-size: 24px; color: {COLORS['text_secondary'] if not self._unlocked else COLORS['primary']}")
        layout.addWidget(icon)

        name_label = QLabel(self._name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {COLORS['text_primary']}")
        layout.addWidget(name_label)

        desc_label = QLabel(self._description)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setStyleSheet(f"font-size: 10px; color: {COLORS['text_secondary']}")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['card_bg']};
                border-radius: 8px;
                border: 1px solid {'#E5E5EA' if not self._unlocked else COLORS['primary']};
            }}
        """)
        if not self._unlocked:
            self.setGraphicsEffect(None)
