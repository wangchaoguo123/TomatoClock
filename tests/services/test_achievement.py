import pytest
from src.services.achievement import AchievementService

@pytest.fixture
def service():
    return AchievementService()

def test_first_tomato_unlock(service):
    sessions = [{"type": "focus", "completed": True}]
    new = service.check_achievements(sessions, {})
    assert "first_tomato" in new
    assert "unlocked_at" in new["first_tomato"]

def test_five_in_a_day(service):
    sessions = [
        {"type": "focus", "completed": True, "completed_at": "2026-05-01T10:00:00"}
        for _ in range(5)
    ]
    new = service.check_achievements(sessions, {})
    assert "five_in_a_day" in new

def test_ten_total(service):
    sessions = [
        {"type": "focus", "completed": True, "completed_at": "2026-05-01T10:00:00"}
        for _ in range(10)
    ]
    new = service.check_achievements(sessions, {})
    assert "ten_total" in new

def test_marathon(service):
    sessions = [
        {"type": "focus", "completed": True, "duration_minutes": 60, "completed_at": "2026-05-01T10:00:00"}
        for _ in range(10)
    ]
    new = service.check_achievements(sessions, {})
    assert "marathon" in new

def test_no_duplicate_unlock(service):
    sessions = [{"type": "focus", "completed": True}]
    existing = {"first_tomato": {"unlocked_at": "2026-04-01T10:00:00"}}
    new = service.check_achievements(sessions, existing)
    assert "first_tomato" not in new

def test_streak_3(service):
    sessions = [
        {"type": "focus", "completed": True, "completed_at": f"2026-05-0{i}T10:00:00"}
        for i in range(1, 4)
    ]
    new = service.check_achievements(sessions, {})
    assert "streak_3" in new
