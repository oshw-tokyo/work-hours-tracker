"""
シンプルな .ics パーサー（標準ライブラリのみ使用）

icalendar ライブラリの代替として、標準ライブラリのみで
.icsファイルをパースします。
"""

import re
from datetime import datetime, date
from typing import Dict, List, Optional


class IcsEvent:
    """パースされたiCalendarイベント"""

    def __init__(self):
        self.summary: Optional[str] = None
        self.dtstart: Optional[str] = None
        self.dtend: Optional[str] = None
        self.dtstart_type: str = "datetime"  # "datetime" or "date"


class SimpleIcsParser:
    """シンプルな.icsパーサー"""

    def __init__(self):
        self.events: List[IcsEvent] = []

    def parse_file(self, filepath: str) -> List[IcsEvent]:
        """
        .icsファイルをパース

        Args:
            filepath: .icsファイルのパス

        Returns:
            IcsEventのリスト
        """
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        return self.parse_content(content)

    def parse_content(self, content: str) -> List[IcsEvent]:
        """
        .icsファイルの内容をパース

        Args:
            content: .icsファイルの内容

        Returns:
            IcsEventのリスト
        """
        events = []
        current_event = None
        in_event = False
        current_field = None
        current_value = ""

        for line in content.split('\n'):
            line = line.rstrip('\r')

            # 継続行の処理（先頭が空白またはタブ）
            if line and (line[0] == ' ' or line[0] == '\t'):
                current_value += line[1:]
                continue

            # 前の行の処理を完了
            if current_field and current_event:
                self._set_field(current_event, current_field, current_value)

            current_field = None
            current_value = ""

            # イベントの開始
            if line == 'BEGIN:VEVENT':
                current_event = IcsEvent()
                in_event = True
                continue

            # イベントの終了
            if line == 'END:VEVENT':
                if current_event:
                    events.append(current_event)
                current_event = None
                in_event = False
                continue

            # イベント内のフィールド
            if in_event and current_event:
                if ':' in line:
                    parts = line.split(':', 1)
                    current_field = parts[0]
                    current_value = parts[1] if len(parts) > 1 else ""

        return events

    def _set_field(self, event: IcsEvent, field: str, value: str):
        """イベントにフィールドをセット"""
        if field.startswith('SUMMARY'):
            event.summary = value

        elif field.startswith('DTSTART'):
            event.dtstart = value
            # VALUE=DATE の判定
            if 'VALUE=DATE' in field:
                event.dtstart_type = "date"
            else:
                event.dtstart_type = "datetime"

        elif field.startswith('DTEND'):
            event.dtend = value

    def parse_datetime(self, dt_str: str, dt_type: str = "datetime") -> Optional[datetime]:
        """
        iCalendar形式の日時文字列をdatetimeに変換

        Args:
            dt_str: 日時文字列
            dt_type: "datetime" or "date"

        Returns:
            datetimeオブジェクト、またはNone
        """
        if not dt_str:
            return None

        try:
            if dt_type == "date":
                # DATE形式: YYYYMMDD
                return datetime.strptime(dt_str, '%Y%m%d')

            # DATETIME形式
            # TZID付きの場合を処理（例: TZID=Asia/Tokyo:20250711T095500）
            if 'TZID=' in dt_str:
                # TZIDを除去
                dt_str = dt_str.split(':')[-1]

            # UTC形式（末尾にZ）: YYYYMMDDTHHMMSSz
            if dt_str.endswith('Z'):
                return datetime.strptime(dt_str, '%Y%m%dT%H%M%SZ')

            # ローカル形式: YYYYMMDDTHHMMSS
            return datetime.strptime(dt_str, '%Y%m%dT%H%M%S')

        except Exception as e:
            print(f"警告: 日時のパースに失敗: {dt_str} ({e})")
            return None
