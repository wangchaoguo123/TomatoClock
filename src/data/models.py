import uuid
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class SessionRecord:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: str = "focus"
    duration_minutes: int = 25
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: str = ""
    completed: bool = False
    task_name: str = ""

    def mark_complete(self):
        self.completed = True
        self.completed_at = datetime.now().isoformat()

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)


@dataclass
class Settings:
    focus_duration: int = 25
    short_break_duration: int = 5
    long_break_duration: int = 15
    cycles_before_long_break: int = 4
    auto_start_break: bool = False
    auto_start_focus: bool = False
    notification_sound: bool = True

    def to_dict(self):
        return asdict(self)


@dataclass
class Achievement:
    unlocked_at: str = ""

    def unlock(self):
        self.unlocked_at = datetime.now().isoformat()

    @property
    def is_unlocked(self):
        return bool(self.unlocked_at)