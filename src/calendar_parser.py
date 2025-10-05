"""
iCalendarファイルのパーサー

Google Calendarからエクスポートされた.icsファイルを読み込み、
指定されたキーワードで始まるイベントをフィルタリングします。
"""

from datetime import datetime, date
from typing import List, Optional
import pytz
from ics_parser import SimpleIcsParser


class Event:
    """カレンダーイベントを表すクラス"""

    def __init__(
        self,
        summary: str,
        dtstart: datetime,
        dtend: datetime,
        is_all_day: bool = False
    ):
        self.summary = summary
        self.dtstart = dtstart
        self.dtend = dtend
        self.is_all_day = is_all_day

    def __repr__(self):
        return f"Event({self.summary}, {self.dtstart} - {self.dtend})"


class CalendarParser:
    """iCalendarファイルのパーサー"""

    def __init__(self, keywords: List[str]):
        """
        Args:
            keywords: フィルタリングに使用するキーワードのリスト
        """
        self.keywords = keywords
        self.jst = pytz.timezone('Asia/Tokyo')
        self.utc = pytz.UTC

    def parse_ics_file(self, file_path: str) -> List[Event]:
        """
        .icsファイルをパースしてイベントリストを返す

        Args:
            file_path: .icsファイルのパス

        Returns:
            イベントのリスト

        Raises:
            FileNotFoundError: ファイルが見つからない場合
            ValueError: パースに失敗した場合
        """
        try:
            parser = SimpleIcsParser()
            ics_events = parser.parse_file(file_path)
        except FileNotFoundError:
            raise FileNotFoundError(f".icsファイルが見つかりません: {file_path}")
        except Exception as e:
            raise ValueError(f".icsファイルのパースに失敗しました: {e}")

        events = []
        for ics_event in ics_events:
            event = self._convert_event(ics_event, parser)
            if event:
                events.append(event)

        return events

    def _convert_event(self, ics_event, parser: SimpleIcsParser) -> Optional[Event]:
        """
        IcsEventをEventオブジェクトに変換

        Args:
            ics_event: IcsEvent オブジェクト
            parser: SimpleIcsParser オブジェクト

        Returns:
            Event オブジェクト、またはNone（パース失敗時）
        """
        try:
            if not ics_event.summary or not ics_event.dtstart or not ics_event.dtend:
                return None

            # 全日イベントは除外
            if ics_event.dtstart_type == "date":
                return None

            # 日時をパース
            dtstart_dt = parser.parse_datetime(ics_event.dtstart, ics_event.dtstart_type)
            dtend_dt = parser.parse_datetime(ics_event.dtend, ics_event.dtstart_type)

            if not dtstart_dt or not dtend_dt:
                return None

            # タイムゾーンを正規化
            dtstart_dt = self.normalize_timezone(dtstart_dt)
            dtend_dt = self.normalize_timezone(dtend_dt)

            return Event(
                summary=ics_event.summary,
                dtstart=dtstart_dt,
                dtend=dtend_dt,
                is_all_day=False
            )

        except Exception as e:
            # パースに失敗したイベントはスキップ
            return None

    def normalize_timezone(self, dt: datetime) -> datetime:
        """
        タイムゾーンをJST（Asia/Tokyo）に正規化

        Args:
            dt: datetime オブジェクト

        Returns:
            JSTに変換されたdatetime
        """
        if dt.tzinfo is None:
            # タイムゾーン情報なし → JSTとして扱う
            return self.jst.localize(dt)
        else:
            # すでにタイムゾーン情報あり → JST変換
            return dt.astimezone(self.jst)

    def filter_by_keywords(self, events: List[Event]) -> List[Event]:
        """
        キーワードでイベントをフィルタリング

        Args:
            events: イベントのリスト

        Returns:
            フィルタリングされたイベントのリスト
        """
        filtered = []
        for event in events:
            for keyword in self.keywords:
                if event.summary.startswith(keyword):
                    filtered.append(event)
                    break  # 1つでもマッチしたら追加

        return filtered

    def filter_by_period(
        self,
        events: List[Event],
        start_date: date,
        end_date: date
    ) -> List[Event]:
        """
        期間でイベントをフィルタリング

        イベントの開始日が期間内に含まれるものを返す

        Args:
            events: イベントのリスト
            start_date: 開始日
            end_date: 終了日（含む）

        Returns:
            フィルタリングされたイベントのリスト
        """
        filtered = []
        for event in events:
            event_date = event.dtstart.date()
            if start_date <= event_date <= end_date:
                filtered.append(event)

        return filtered

    def get_date_range(self, events: List[Event]) -> tuple:
        """
        イベントリストから日付範囲を取得

        Args:
            events: イベントのリスト

        Returns:
            (最小日付, 最大日付) のタプル

        Raises:
            ValueError: イベントが空の場合
        """
        if not events:
            raise ValueError("イベントが空です")

        dates = [event.dtstart.date() for event in events]
        dates.extend([event.dtend.date() for event in events])

        return min(dates), max(dates)
