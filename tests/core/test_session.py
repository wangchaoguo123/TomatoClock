import pytest
from src.core.session import SessionManager

@pytest.fixture
def manager():
    return SessionManager()

def test_initial_state(manager):
    assert manager.current_phase == "focus"
    assert manager.cycle_count == 0
    assert manager.total_cycles == 4

def test_focus_to_short_break(manager):
    manager.complete_phase()
    assert manager.current_phase == "short_break"
    assert manager.cycle_count == 1

def test_cycle_completes_to_long_break(manager):
    # 完成 4 个番茄
    for i in range(4):
        manager.complete_phase()  # 完成 focus，进入休息
        if i < 3:  # 前 3 个是 short break
            manager.complete_phase()  # 完成 short break，回到 focus
    # 4 个番茄完成后应该进入长休息
    assert manager.current_phase == "long_break"

def test_after_long_break_resets(manager):
    # 完成 4 个番茄进入 long break
    for i in range(4):
        manager.complete_phase()
        if i < 3:
            manager.complete_phase()
    # 完成 long break
    manager.complete_phase()
    assert manager.current_phase == "focus"
    assert manager.cycle_count == 0

def test_custom_cycles(manager):
    manager = SessionManager(cycles_before_long_break=2)
    # 完成 2 个番茄
    manager.complete_phase()
    manager.complete_phase()  # short break
    manager.complete_phase()
    # 现在应该进入 long break
    assert manager.current_phase == "long_break"

def test_skip_phase(manager):
    manager.skip_phase()
    assert manager.current_phase == "short_break"

def test_reset(manager):
    manager.complete_phase()
    manager.reset()
    assert manager.current_phase == "focus"
    assert manager.cycle_count == 0