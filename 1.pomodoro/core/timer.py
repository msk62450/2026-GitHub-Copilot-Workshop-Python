"""
コア層 - ポモドーロタイマーの計算ロジック

このモジュールは外部依存のない純粋なビジネスロジックを提供します。
Flask や データベースに依存しません。
"""
from enum import Enum
from typing import Dict, Optional


class SessionType(Enum):
    """セッションタイプの定義"""
    WORK = "work"           # 作業セッション
    SHORT_BREAK = "short_break"  # 短休憩
    LONG_BREAK = "long_break"    # 長休憩


class PomodoroTimer:
    """
    ポモドーロタイマーの計算ロジック
    
    責務:
    - タイマーの時間計算（tick、reset）
    - セッションタイプの管理（作業/休憩の切り替え）
    - ステータスの追跡
    """
    
    def __init__(
        self,
        work_minutes: int = 25,
        short_break_minutes: int = 5,
        long_break_minutes: int = 15,
        sessions_until_long_break: int = 4
    ):
        """
        タイマーの初期化
        
        Args:
            work_minutes: 作業時間（分）
            short_break_minutes: 短休憩の時間（分）
            long_break_minutes: 長休憩の時間（分）
            sessions_until_long_break: 長休憩までの作業セッション数
        """
        self.work_minutes = work_minutes
        self.short_break_minutes = short_break_minutes
        self.long_break_minutes = long_break_minutes
        self.sessions_until_long_break = sessions_until_long_break
        
        # 内部状態
        self._elapsed_seconds = 0  # 経過時間（秒）
        self._current_session_type = SessionType.WORK  # 現在のセッションタイプ
        self._completed_sessions = 0  # 完了した作業セッション数
        self._is_running = False  # タイマーは実行中か
    
    def _get_total_seconds_for_session(self, session_type: SessionType) -> int:
        """セッションタイプの総秒数を取得"""
        if session_type == SessionType.WORK:
            return self.work_minutes * 60
        elif session_type == SessionType.SHORT_BREAK:
            return self.short_break_minutes * 60
        elif session_type == SessionType.LONG_BREAK:
            return self.long_break_minutes * 60
        else:
            raise ValueError(f"Unknown session type: {session_type}")
    
    def tick(self) -> int:
        """
        1秒進める。
        現在のセッションの残り秒数を返す。
        セッションが終了した場合は0を返す。
        
        Returns:
            int: 残り秒数（0以上）
        """
        if not self._is_running:
            return self.get_remaining_seconds()
        
        total_seconds = self._get_total_seconds_for_session(self._current_session_type)
        
        # 1秒進める
        self._elapsed_seconds += 1
        
        # セッション終了判定
        if self._elapsed_seconds >= total_seconds:
            self._on_session_complete()
            return 0
        
        return total_seconds - self._elapsed_seconds
    
    def _on_session_complete(self) -> None:
        """セッション終了時の処理"""
        # 作業セッション完了時のカウント
        if self._current_session_type == SessionType.WORK:
            self._completed_sessions += 1
        
        # 次のセッションタイプを決定
        if self._current_session_type == SessionType.WORK:
            # 長休憩かどうか判定
            if self._completed_sessions % self.sessions_until_long_break == 0:
                self._current_session_type = SessionType.LONG_BREAK
            else:
                self._current_session_type = SessionType.SHORT_BREAK
        else:
            # 休憩から作業へ
            self._current_session_type = SessionType.WORK
        
        # 経過時間をリセット
        self._elapsed_seconds = 0
    
    def start(self) -> Dict[str, any]:
        """
        タイマーを開始する
        
        Returns:
            dict: 開始後の状態情報
        """
        self._is_running = True
        return self.get_status()
    
    def pause(self) -> Dict[str, any]:
        """
        タイマーを一時停止する
        
        Returns:
            dict: 一時停止後の状態情報
        """
        self._is_running = False
        return self.get_status()
    
    def resume(self) -> Dict[str, any]:
        """
        タイマーを再開する
        
        Returns:
            dict: 再開後の状態情報
        """
        self._is_running = True
        return self.get_status()
    
    def reset(self) -> Dict[str, any]:
        """
        タイマーをリセットする
        
        Returns:
            dict: リセット後の状態情報
        """
        self._elapsed_seconds = 0
        self._is_running = False
        self._current_session_type = SessionType.WORK
        self._completed_sessions = 0
        return self.get_status()
    
    def get_remaining_seconds(self) -> int:
        """
        現在のセッションの残り秒数を取得
        
        Returns:
            int: 残り秒数
        """
        total_seconds = self._get_total_seconds_for_session(self._current_session_type)
        return max(0, total_seconds - self._elapsed_seconds)
    
    def get_status(self) -> Dict[str, any]:
        """
        現在のタイマー状態を取得
        
        Returns:
            dict: タイマーの状態情報
                - remaining_seconds: 残り秒数
                - session_type: 現在のセッションタイプ
                - completed_sessions: 完了した作業セッション数
                - is_running: 実行中か
                - elapsed_seconds: 経過時間（秒）
                - total_seconds: 総時間（秒）
        """
        total_seconds = self._get_total_seconds_for_session(self._current_session_type)
        
        return {
            "remaining_seconds": self.get_remaining_seconds(),
            "session_type": self._current_session_type.value,
            "completed_sessions": self._completed_sessions,
            "is_running": self._is_running,
            "elapsed_seconds": self._elapsed_seconds,
            "total_seconds": total_seconds,
        }
    
    def advance_session(self) -> Dict[str, any]:
        """
        セッションをスキップして次のセッションに進む
        テスト用途やUIリセット時に使用
        
        Returns:
            dict: 新しいセッションの状態情報
        """
        self._on_session_complete()
        self._is_running = False
        return self.get_status()
