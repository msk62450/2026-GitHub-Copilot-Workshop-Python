"""
Pytest設定ファイル

テストフィクスチャと設定をここで定義します。
"""
import pytest
from config import TestConfig


@pytest.fixture
def app_config():
    """テスト用の設定を返すフィクスチャ"""
    return TestConfig
