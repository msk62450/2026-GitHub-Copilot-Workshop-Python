"""
設定ファイル - 環境別の設定管理
"""
import os


class Config:
    """本番環境用設定"""
    SQLALCHEMY_DATABASE_URI = 'sqlite:///data/sessions.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
    
    # タイマーのデフォルト設定（分単位）
    WORK_MINUTES = 25
    SHORT_BREAK_MINUTES = 5
    LONG_BREAK_MINUTES = 15


class DevelopmentConfig(Config):
    """開発環境用設定"""
    DEBUG = True


class TestConfig(Config):
    """テスト環境用設定"""
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    TESTING = True
    WORK_MINUTES = 1  # テスト時は短い時間で実行


class ProductionConfig(Config):
    """本番環境用設定"""
    DEBUG = False


def get_config():
    """環境変数に基づいて適切な設定を返す"""
    env = os.getenv('FLASK_ENV', 'development')
    
    if env == 'testing':
        return TestConfig
    elif env == 'production':
        return ProductionConfig
    else:
        return DevelopmentConfig
