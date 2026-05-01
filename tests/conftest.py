import pytest
import sys
import os

# 确保 src 目录在 Python 路径中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

@pytest.fixture
def anyio_backend():
    return "asyncio"
