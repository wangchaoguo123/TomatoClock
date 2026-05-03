import pytest
from PyQt5.QtCore import QTimer
from pytestqt.qtbot import QtBot
from src.core.timer import Timer


@pytest.fixture
def timer(qtbot: QtBot):
    t = Timer(duration_seconds=5)
    return t


def test_initial_state(timer):
    assert timer.state == "IDLE"
    assert timer.remaining_seconds == 5


def test_start_running(timer, qtbot):
    with qtbot.waitSignal(timer.state_changed, timeout=1000) as blocker:
        timer.start()
    assert blocker.args[0] == "RUNNING"


def test_tick_emits_signal(timer, qtbot):
    timer.start()
    with qtbot.waitSignal(timer.tick, timeout=2000) as blocker:
        pass
    assert blocker.args[0] < 5


def test_pause(timer, qtbot):
    timer.start()
    qtbot.waitSignal(timer.state_changed, timeout=1000)
    with qtbot.waitSignal(timer.state_changed, timeout=1000) as blocker:
        timer.pause()
    assert blocker.args[0] == "PAUSED"


def test_resume(timer, qtbot):
    timer.start()
    qtbot.waitSignal(timer.state_changed, timeout=1000)
    timer.pause()
    qtbot.waitSignal(timer.state_changed, timeout=1000)
    with qtbot.waitSignal(timer.state_changed, timeout=1000) as blocker:
        timer.resume()
    assert blocker.args[0] == "RUNNING"


def test_reset(timer, qtbot):
    timer.start()
    qtbot.waitSignal(timer.state_changed, timeout=1000)
    timer.reset()
    assert timer.state == "IDLE"
    assert timer.remaining_seconds == 5


def test_update_duration(timer):
    timer.update_duration(10)
    assert timer.remaining_seconds == 10


def test_completed_emits_signal(timer, qtbot):
    timer = Timer(duration_seconds=1)
    with qtbot.waitSignal(timer.completed, timeout=3000):
        timer.start()
