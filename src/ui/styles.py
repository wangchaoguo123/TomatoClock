COLORS = {
    "primary": "#FF6B6B",
    "primary_dark": "#E55555",
    "background": "#F5F5F7",
    "card_bg": "#FFFFFF",
    "text_primary": "#1D1D1F",
    "text_secondary": "#86868B",
    "success": "#34C759",
    "warning": "#FF9500",
    "focus_color": "#FF6B6B",
    "short_break_color": "#34C759",
    "long_break_color": "#5AC8FA",
}

STYLESHEET = f"""
QMainWindow {{
    background-color: {COLORS['background']};
}}

QPushButton {{
    background-color: {COLORS['primary']};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 14px;
    font-weight: bold;
}}

QPushButton:hover {{
    background-color: {COLORS['primary_dark']};
}}

QPushButton:disabled {{
    background-color: {COLORS['text_secondary']};
}}

QLabel {{
    color: {COLORS['text_primary']};
}}

QTableWidget {{
    background-color: {COLORS['card_bg']};
    border: none;
    border-radius: 8px;
    gridline-color: #E5E5EA;
}}

QHeaderView::section {{
    background-color: {COLORS['background']};
    border: none;
    padding: 8px;
    font-weight: bold;
}}

QScrollBar:vertical {{
    border: none;
    background: {COLORS['background']};
    width: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background: {COLORS['text_secondary']};
    border-radius: 4px;
}}
"""
