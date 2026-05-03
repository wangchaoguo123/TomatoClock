import os
from PyQt5.QtWidgets import QSystemTrayIcon, QMessageBox, QApplication
from PyQt5.QtGui import QIcon
from typing import Optional

class NotificationService:
    def __init__(self, tray_icon: Optional[QSystemTrayIcon] = None):
        self._tray = tray_icon
        self._sound_enabled = True

    def show_notification(self, title: str, message: str):
        if self._tray and self._tray.isSystemTrayAvailable():
            self._tray.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 3000)

    def show_dialog(self, title: str, message: str):
        QMessageBox.information(None, title, message)

    def set_sound_enabled(self, enabled: bool):
        self._sound_enabled = enabled

    def play_completion_sound(self):
        """播放完成提示音。"""
        if not self._sound_enabled:
            return
        try:
            from PyQt5.QtMultimedia import QSound
            from src.utils.resource import resource_path
            sound_path = resource_path("notify.wav")
            # 验证文件是否存在且大小合理（小于 10MB）
            if os.path.exists(sound_path) and os.path.getsize(sound_path) < 10 * 1024 * 1024:
                QSound.play(sound_path)
        except (ImportError, OSError):
            # 忽略音频不可用或文件找不到的情况
            pass
