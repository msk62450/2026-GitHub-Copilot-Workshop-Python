"""
タイマーロジックのユニットテスト

core.timer.PomodoroTimer クラスのテストスイートです。
外部依存がないため、シンプルで高速なユニットテストが可能です。
"""
import pytest
from core.timer import PomodoroTimer, SessionType


class TestPomodoroTimerInitialization:
    """タイマーの初期化に関するテスト"""
    
    def test_initial_state(self):
        """初期状態の確認"""
        timer = PomodoroTimer(work_minutes=25)
        
        status = timer.get_status()
        assert status["remaining_seconds"] == 25 * 60
        assert status["session_type"] == "work"
        assert status["completed_sessions"] == 0
        assert status["is_running"] is False
        assert status["elapsed_seconds"] == 0
    
    def test_custom_durations(self):
        """カスタム時間での初期化"""
        timer = PomodoroTimer(
            work_minutes=30,
            short_break_minutes=10,
            long_break_minutes=20
        )
        
        status = timer.get_status()
        assert status["total_seconds"] == 30 * 60
        assert status["remaining_seconds"] == 30 * 60
    
    def test_remaining_seconds_calculation(self):
        """残り秒数の初期値確認"""
        timer = PomodoroTimer(work_minutes=1)
        assert timer.get_remaining_seconds() == 60


class TestPomodoroTimerTick:
    """タイマーのティック（時間進行）に関するテスト"""
    
    def test_tick_without_running(self):
        """実行中でない場合のティック"""
        timer = PomodoroTimer(work_minutes=1)
        remaining = timer.tick()
        
        # 実行中でなければ、残り時間は変わらない
        assert remaining == 60
    
    def test_tick_with_running(self):
        """実行中のティック"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        remaining = timer.tick()
        assert remaining == 59
    
    def test_multiple_ticks(self):
        """複数回のティック"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        for _ in range(30):
            timer.tick()
        
        remaining = timer.get_remaining_seconds()
        assert remaining == 30
    
    def test_tick_completes_session(self):
        """セッション完了時のティック"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        # 60回ティック（60秒）でセッション完了
        for _ in range(60):
            remaining = timer.tick()
        
        # セッション完了時は0を返す
        assert remaining == 0
        
        # 次のセッションは休憩
        status = timer.get_status()
        assert status["session_type"] == "short_break"
        assert status["completed_sessions"] == 1


class TestPomodoroTimerReset:
    """タイマーのリセットに関するテスト"""
    
    def test_reset_clears_elapsed(self):
        """リセットが経過時間をクリア"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        timer.tick()
        timer.tick()
        
        assert timer.get_remaining_seconds() == 58
        
        timer.reset()
        assert timer.get_remaining_seconds() == 60
    
    def test_reset_clears_all_state(self):
        """リセットがすべての状態をクリア"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        # 複数セッション進める
        for _ in range(60):
            timer.tick()
        
        # この時点で short_break セッション になる
        assert timer.get_status()["session_type"] == "short_break"
        
        timer.reset()
        status = timer.get_status()
        
        assert status["session_type"] == "work"
        assert status["completed_sessions"] == 0
        assert status["is_running"] is False
        assert status["elapsed_seconds"] == 0


class TestPomodoroTimerSessionTransition:
    """セッション遷移に関するテスト"""
    
    def test_work_to_short_break_transition(self):
        """作業セッションから短休憩への遷移"""
        timer = PomodoroTimer(work_minutes=1, short_break_minutes=1)
        timer.start()
        
        # 作業セッション完了
        for _ in range(60):
            timer.tick()
        
        status = timer.get_status()
        assert status["session_type"] == "short_break"
        assert status["completed_sessions"] == 1
    
    def test_short_break_to_work_transition(self):
        """短休憩から作業セッションへの遷移"""
        timer = PomodoroTimer(work_minutes=1, short_break_minutes=1)
        timer.start()
        
        # 作業セッション完了 → 短休憩へ
        for _ in range(60):
            timer.tick()
        
        assert timer.get_status()["session_type"] == "short_break"
        
        # 短休憩完了 → 作業セッションへ
        for _ in range(60):
            timer.tick()
        
        status = timer.get_status()
        assert status["session_type"] == "work"
        assert status["completed_sessions"] == 1  # まだ2個目の作業セッション完了していない
    
    def test_long_break_after_four_sessions(self):
        """4セッション後の長休憩"""
        timer = PomodoroTimer(
            work_minutes=1,
            short_break_minutes=1,
            long_break_minutes=1,
            sessions_until_long_break=4
        )
        timer.start()
        
        # 7セッション進める: work → break → work → break → work → break → work → long_break開始
        for _ in range(7):
            for _ in range(60):
                timer.tick()
        
        status = timer.get_status()
        # 4回目の作業セッション完了時に長休憩へ遷移
        assert status["session_type"] == "long_break"
        assert status["completed_sessions"] == 4
        assert status["remaining_seconds"] == 60


class TestPomodoroTimerStartPauseResume:
    """開始/一時停止/再開に関するテスト"""
    
    def test_start(self):
        """開始"""
        timer = PomodoroTimer(work_minutes=1)
        status = timer.start()
        
        assert status["is_running"] is True
    
    def test_pause(self):
        """一時停止"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        status = timer.pause()
        
        assert status["is_running"] is False
    
    def test_resume(self):
        """再開"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        timer.pause()
        status = timer.resume()
        
        assert status["is_running"] is True
    
    def test_pause_preserves_elapsed(self):
        """一時停止時に経過時間が保持される"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        for _ in range(10):
            timer.tick()
        
        timer.pause()
        remaining_before = timer.get_remaining_seconds()
        
        # 一時停止中はティックしても変わらない
        timer.tick()
        remaining_after = timer.get_remaining_seconds()
        
        assert remaining_before == remaining_after


class TestPomodoroTimerAdvanceSession:
    """セッションスキップテスト"""
    
    def test_advance_session_skips_to_next(self):
        """セッションをスキップして次へ進む"""
        timer = PomodoroTimer(work_minutes=25)
        
        status = timer.advance_session()
        
        assert status["session_type"] == "short_break"
        assert status["remaining_seconds"] == 5 * 60
        assert status["elapsed_seconds"] == 0
    
    def test_advance_session_multiple_times(self):
        """複数回のセッションスキップ"""
        timer = PomodoroTimer(work_minutes=1, short_break_minutes=1)
        
        # 作業 → 短休 → 作業
        timer.advance_session()
        assert timer.get_status()["session_type"] == "short_break"
        
        timer.advance_session()
        assert timer.get_status()["session_type"] == "work"


class TestPomodoroTimerGetStatus:
    """ステータス取得に関するテスト"""
    
    def test_status_contains_all_fields(self):
        """ステータスに必要なすべてのフィールドが含まれている"""
        timer = PomodoroTimer()
        status = timer.get_status()
        
        required_fields = [
            "remaining_seconds",
            "session_type",
            "completed_sessions",
            "is_running",
            "elapsed_seconds",
            "total_seconds",
        ]
        
        for field in required_fields:
            assert field in status
    
    def test_status_values_are_correct_type(self):
        """ステータス値の型が正しい"""
        timer = PomodoroTimer()
        status = timer.get_status()
        
        assert isinstance(status["remaining_seconds"], int)
        assert isinstance(status["session_type"], str)
        assert isinstance(status["completed_sessions"], int)
        assert isinstance(status["is_running"], bool)
        assert isinstance(status["elapsed_seconds"], int)
        assert isinstance(status["total_seconds"], int)


class TestPomodoroTimerEdgeCases:
    """エッジケースのテスト"""
    
    def test_very_short_session(self):
        """非常に短いセッション"""
        timer = PomodoroTimer(work_minutes=0.1)  # 6秒
        timer.start()
        
        for _ in range(6):
            timer.tick()
        
        # 6секunto後には短休憩へ
        assert timer.get_status()["session_type"] == "short_break"
    
    def test_get_remaining_seconds_never_negative(self):
        """残り秒数が負にならない"""
        timer = PomodoroTimer(work_minutes=1)
        timer.start()
        
        # 60回以上ティック
        for _ in range(100):
            timer.tick()
        
        assert timer.get_remaining_seconds() >= 0
    
    def test_completed_sessions_count(self):
        """完了セッション数の正確な計数"""
        timer = PomodoroTimer(work_minutes=1, short_break_minutes=1)
        timer.start()
        
        # 3サイクル（作業+休憩×3）
        for _ in range(6):
            for _ in range(60):
                timer.tick()
        
        status = timer.get_status()
        assert status["completed_sessions"] == 3
