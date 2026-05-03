import pytest
import json
import tempfile
import os
from src.data.models import SessionRecord, Settings, Achievement
from src.data.store import DataStore


@pytest.fixture
def temp_store():
    """创建临时数据文件用于测试"""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    # 确保文件不存在，让 DataStore 创建一个新的
    if os.path.exists(path):
        os.unlink(path)
    store = DataStore(path)
    yield store
    if os.path.exists(path):
        os.unlink(path)
    bak_path = path + ".bak"
    if os.path.exists(bak_path):
        os.unlink(bak_path)


@pytest.fixture
def temp_store_with_corrupt_data():
    """创建损坏的数据文件"""
    fd, path = tempfile.mkstemp(suffix='.json')
    with os.fdopen(fd, 'w') as f:
        f.write("not valid json{{{")
    yield path
    if os.path.exists(path):
        os.unlink(path)


def test_session_record_creation():
    record = SessionRecord(
        id="test-uuid",
        type="focus",
        duration_minutes=25
    )
    assert record.type == "focus"
    assert record.duration_minutes == 25
    assert record.completed is False
    assert record.task_name == ""


def test_settings_defaults():
    settings = Settings()
    assert settings.focus_duration == 25
    assert settings.short_break_duration == 5
    assert settings.long_break_duration == 15
    assert settings.cycles_before_long_break == 4


def test_store_load_default_data(temp_store):
    data = temp_store.load()
    assert "sessions" in data
    assert "settings" in data
    assert "achievements" in data


def test_store_save_and_load(temp_store):
    data = temp_store.load()
    data["settings"]["focus_duration"] = 30
    temp_store.save(data)
    
    loaded = temp_store.load()
    assert loaded["settings"]["focus_duration"] == 30


def test_store_add_session(temp_store):
    temp_store.add_session("focus", 25, "Test Task")
    data = temp_store.load()
    assert len(data["sessions"]) == 1
    assert data["sessions"][0]["type"] == "focus"
    assert data["sessions"][0]["task_name"] == "Test Task"


def test_store_get_sessions_by_type(temp_store):
    temp_store.add_session("focus", 25)
    temp_store.add_session("short_break", 5)
    
    focus_sessions = temp_store.get_sessions(type_filter="focus")
    assert len(focus_sessions) == 1


def test_store_corrupt_file_recovery(temp_store_with_corrupt_data):
    store = DataStore(temp_store_with_corrupt_data)
    data = store.load()
    assert "sessions" in data
    assert "settings" in data
    bak_path = temp_store_with_corrupt_data + ".bak"
    assert os.path.exists(bak_path)


def test_store_update_settings(temp_store):
    temp_store.update_settings("focus_duration", 30)
    data = temp_store.load()
    assert data["settings"]["focus_duration"] == 30