"""
時間区間の論理和計算

重複した時間区間をマージして、重複なく・抜けなく実工数を算出します。
"""

from datetime import datetime, date, time, timedelta
from typing import List, Dict
from calendar_parser import Event


class Interval:
    """時間区間を表すクラス"""

    def __init__(
        self,
        date: date,
        start_time: time,
        end_time: time,
        summary: str = ""
    ):
        self.date = date
        self.start_time = start_time
        self.end_time = end_time
        self.summary = summary

    def __repr__(self):
        return f"Interval({self.date}, {self.start_time}-{self.end_time})"

    def duration_minutes(self) -> int:
        """時間区間の長さ（分）を返す"""
        start_dt = datetime.combine(self.date, self.start_time)
        end_dt = datetime.combine(self.date, self.end_time)
        delta = end_dt - start_dt
        return int(delta.total_seconds() / 60)


class MergedInterval:
    """マージ済み時間区間を表すクラス"""

    def __init__(
        self,
        date: date,
        start_time: time,
        end_time: time
    ):
        self.date = date
        self.start_time = start_time
        self.end_time = end_time

    def __repr__(self):
        return f"MergedInterval({self.date}, {self.start_time}-{self.end_time}, {self.duration_minutes()}min)"

    def duration_minutes(self) -> int:
        """時間区間の長さ（分）を返す"""
        start_dt = datetime.combine(self.date, self.start_time)
        end_dt = datetime.combine(self.date, self.end_time)
        delta = end_dt - start_dt
        return int(delta.total_seconds() / 60)


class IntervalMerger:
    """時間区間の論理和を計算するクラス"""

    @staticmethod
    def split_cross_day_event(event: Event) -> List[Interval]:
        """
        日跨ぎイベントを日ごとに分割

        Args:
            event: イベント

        Returns:
            分割された時間区間のリスト
        """
        intervals = []
        current_dt = event.dtstart
        end_dt = event.dtend

        # 開始日と終了日が同じ場合
        if current_dt.date() == end_dt.date():
            intervals.append(Interval(
                date=current_dt.date(),
                start_time=current_dt.time(),
                end_time=end_dt.time(),
                summary=event.summary
            ))
            return intervals

        # 日をまたぐ場合
        # 開始日
        intervals.append(Interval(
            date=current_dt.date(),
            start_time=current_dt.time(),
            end_time=time(23, 59, 59),
            summary=event.summary
        ))

        # 中間日（複数日跨ぐ場合）
        current_date = current_dt.date() + timedelta(days=1)
        while current_date < end_dt.date():
            intervals.append(Interval(
                date=current_date,
                start_time=time(0, 0, 0),
                end_time=time(23, 59, 59),
                summary=event.summary
            ))
            current_date += timedelta(days=1)

        # 終了日
        if end_dt.time() != time(0, 0, 0):  # 00:00:00でない場合のみ追加
            intervals.append(Interval(
                date=end_dt.date(),
                start_time=time(0, 0, 0),
                end_time=end_dt.time(),
                summary=event.summary
            ))

        return intervals

    @staticmethod
    def merge_intervals_by_day(intervals: List[Interval]) -> Dict[date, List[MergedInterval]]:
        """
        日別に時間区間をグループ化してマージ

        Args:
            intervals: 時間区間のリスト

        Returns:
            日付をキーとした、マージ済み時間区間の辞書
        """
        # 日別にグループ化
        by_date: Dict[date, List[Interval]] = {}
        for interval in intervals:
            if interval.date not in by_date:
                by_date[interval.date] = []
            by_date[interval.date].append(interval)

        # 日ごとにマージ
        merged_by_date: Dict[date, List[MergedInterval]] = {}
        for date, day_intervals in by_date.items():
            merged_by_date[date] = IntervalMerger._merge_intervals(day_intervals)

        return merged_by_date

    @staticmethod
    def _merge_intervals(intervals: List[Interval]) -> List[MergedInterval]:
        """
        同一日の時間区間の論理和を計算（Sweep Lineアルゴリズム）

        Args:
            intervals: 同一日の時間区間のリスト

        Returns:
            マージ済み時間区間のリスト
        """
        if not intervals:
            return []

        # 開始時刻でソート
        sorted_intervals = sorted(intervals, key=lambda x: x.start_time)

        merged = []
        current_start = sorted_intervals[0].start_time
        current_end = sorted_intervals[0].end_time
        current_date = sorted_intervals[0].date

        for interval in sorted_intervals[1:]:
            if interval.start_time <= current_end:
                # 重複あり: 終了時刻を更新
                current_end = max(current_end, interval.end_time)
            else:
                # 重複なし: 現在の区間を確定し、新しい区間を開始
                merged.append(MergedInterval(
                    date=current_date,
                    start_time=current_start,
                    end_time=current_end
                ))
                current_start = interval.start_time
                current_end = interval.end_time

        # 最後の区間を追加
        merged.append(MergedInterval(
            date=current_date,
            start_time=current_start,
            end_time=current_end
        ))

        return merged

    @staticmethod
    def process_events_with_boundary(
        events: List[Event],
        start_date: date,
        end_date: date
    ) -> List[Interval]:
        """
        境界日を考慮してイベントを処理

        境界日を超えるイベントは、境界日までで切り詰める

        Args:
            events: イベントのリスト
            start_date: 処理開始日
            end_date: 処理終了日

        Returns:
            時間区間のリスト
        """
        intervals = []

        for event in events:
            event_start_date = event.dtstart.date()
            event_end_date = event.dtend.date()

            # イベント開始日が期間外ならスキップ
            if event_start_date > end_date:
                continue

            # イベント終了日が期間外なら切り詰め
            if event_end_date > end_date:
                # 境界日の23:59:59で切り詰める
                truncated_event = Event(
                    summary=event.summary,
                    dtstart=event.dtstart,
                    dtend=datetime.combine(end_date, time(23, 59, 59)).replace(tzinfo=event.dtend.tzinfo),
                    is_all_day=False
                )
                intervals.extend(IntervalMerger.split_cross_day_event(truncated_event))
            else:
                # 通常処理
                intervals.extend(IntervalMerger.split_cross_day_event(event))

        return intervals

    @staticmethod
    def process_and_merge(
        events: List[Event],
        start_date: date,
        end_date: date
    ) -> Dict[date, List[MergedInterval]]:
        """
        イベントを処理してマージ（境界日考慮）

        Args:
            events: イベントのリスト
            start_date: 処理開始日
            end_date: 処理終了日

        Returns:
            日付をキーとした、マージ済み時間区間の辞書
        """
        # 境界日を考慮して時間区間に分割
        intervals = IntervalMerger.process_events_with_boundary(
            events, start_date, end_date
        )

        # 日別にマージ
        merged = IntervalMerger.merge_intervals_by_day(intervals)

        return merged
