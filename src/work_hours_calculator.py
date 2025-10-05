"""
工数計算ロジック

マージ済み時間区間から、日別・期間合計の工数を計算します。
"""

from datetime import date
from typing import Dict, List
from interval_merger import MergedInterval


class DailyHours:
    """日別工数を表すクラス"""

    def __init__(self, date: date, total_minutes: int):
        self.date = date
        self.total_minutes = total_minutes

    @property
    def total_hours(self) -> float:
        """合計時間（小数点形式）"""
        return self.total_minutes / 60.0

    @property
    def hours(self) -> int:
        """時間部分"""
        return self.total_minutes // 60

    @property
    def minutes(self) -> int:
        """分部分"""
        return self.total_minutes % 60

    def __repr__(self):
        return f"DailyHours({self.date}, {self.hours}h {self.minutes}m)"


class WorkHoursCalculator:
    """工数計算クラス"""

    @staticmethod
    def round_to_5min(minutes: int) -> int:
        """
        5分単位に丸める（切り捨て）

        Args:
            minutes: 分

        Returns:
            5分単位に丸められた分
        """
        return (minutes // 5) * 5

    @staticmethod
    def calculate_daily_hours(
        merged_intervals: Dict[date, List[MergedInterval]]
    ) -> List[DailyHours]:
        """
        日別工数を計算

        Args:
            merged_intervals: 日付をキーとしたマージ済み時間区間の辞書

        Returns:
            日別工数のリスト（日付でソート済み）
        """
        daily_hours_list = []

        for date, intervals in merged_intervals.items():
            # その日の全区間の合計時間を計算
            total_minutes = sum(
                interval.duration_minutes() for interval in intervals
            )

            # 5分単位に丸める
            rounded_minutes = WorkHoursCalculator.round_to_5min(total_minutes)

            daily_hours_list.append(DailyHours(date, rounded_minutes))

        # 日付でソート
        daily_hours_list.sort(key=lambda x: x.date)

        return daily_hours_list

    @staticmethod
    def calculate_total_hours(daily_hours: List[DailyHours]) -> int:
        """
        期間合計工数を計算（分）

        Args:
            daily_hours: 日別工数のリスト

        Returns:
            合計分数
        """
        return sum(dh.total_minutes for dh in daily_hours)

    @staticmethod
    def format_minutes_as_hours(minutes: int) -> str:
        """
        分を「H時間M分」形式の文字列に変換

        Args:
            minutes: 分

        Returns:
            「H時間M分」形式の文字列
        """
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}時間{mins}分"

    @staticmethod
    def minutes_to_decimal_hours(minutes: int) -> float:
        """
        分を小数点時間に変換

        Args:
            minutes: 分

        Returns:
            小数点形式の時間
        """
        return round(minutes / 60.0, 2)
