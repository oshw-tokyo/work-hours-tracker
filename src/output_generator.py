"""
出力ファイル生成

計算結果をCSVファイルとして出力します。
"""

import csv
import os
from datetime import date
from typing import Dict, List
from interval_merger import MergedInterval
from work_hours_calculator import DailyHours


class OutputGenerator:
    """出力ファイル生成クラス"""

    def __init__(self, output_dir: str = "data", organize_by_month: bool = True):
        """
        Args:
            output_dir: 出力先ディレクトリ
            organize_by_month: 月別フォルダに整理するかどうか
        """
        self.output_dir = output_dir
        self.organize_by_month = organize_by_month

    def _ensure_output_dir(self):
        """出力ディレクトリが存在することを確認（なければ作成）"""
        os.makedirs(self.output_dir, exist_ok=True)

    def _get_month_dir(self, target_date: date) -> str:
        """
        月別ディレクトリのパスを取得

        Args:
            target_date: 対象日付

        Returns:
            月別ディレクトリのパス
        """
        year_month = target_date.strftime("%Y-%m")
        return os.path.join(self.output_dir, "analysis", year_month)

    def _get_multi_month_dir(self) -> str:
        """
        複数月にまたがるデータ用のディレクトリパスを取得

        Returns:
            multi-monthディレクトリのパス
        """
        return os.path.join(self.output_dir, "analysis", "multi-month")

    def _generate_filename(
        self,
        prefix: str,
        start_date: date,
        end_date: date,
        extension: str = "csv"
    ) -> str:
        """
        出力ファイル名を生成

        Args:
            prefix: ファイル名のプレフィックス
            start_date: 開始日
            end_date: 終了日
            extension: 拡張子

        Returns:
            ファイル名
        """
        start_str = start_date.strftime("%Y%m%d")
        end_str = end_date.strftime("%Y%m%d")
        filename = f"{prefix}_{start_str}_{end_str}.{extension}"

        # 月別フォルダに整理する場合
        if self.organize_by_month:
            # 期間が単月内に収まる場合は該当月のフォルダへ
            if start_date.year == end_date.year and start_date.month == end_date.month:
                month_dir = self._get_month_dir(start_date)
                os.makedirs(month_dir, exist_ok=True)
                return os.path.join(month_dir, filename)
            # 複数月にまたがる場合はmulti-monthディレクトリへ
            else:
                multi_month_dir = self._get_multi_month_dir()
                os.makedirs(multi_month_dir, exist_ok=True)
                return os.path.join(multi_month_dir, filename)
        else:
            return os.path.join(self.output_dir, filename)

    def generate_merged_intervals_csv(
        self,
        merged_intervals: Dict[date, List[MergedInterval]],
        start_date: date,
        end_date: date
    ) -> str:
        """
        中間データ（マージ済み時間区間）をCSV出力

        Args:
            merged_intervals: マージ済み時間区間の辞書
            start_date: 開始日
            end_date: 終了日

        Returns:
            出力したファイルのパス
        """
        self._ensure_output_dir()
        filepath = self._generate_filename(
            "merged_intervals", start_date, end_date
        )

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['日付', '開始時刻', '終了時刻', '時間（分）'])

            # 日付順にソート
            for date_key in sorted(merged_intervals.keys()):
                intervals = merged_intervals[date_key]
                for interval in intervals:
                    writer.writerow([
                        interval.date.isoformat(),
                        interval.start_time.strftime("%H:%M"),
                        interval.end_time.strftime("%H:%M"),
                        interval.duration_minutes()
                    ])

        return filepath

    def generate_daily_hours_csv(
        self,
        daily_hours: List[DailyHours],
        start_date: date,
        end_date: date
    ) -> str:
        """
        日別工数をCSV出力

        Args:
            daily_hours: 日別工数のリスト
            start_date: 開始日
            end_date: 終了日

        Returns:
            出力したファイルのパス
        """
        self._ensure_output_dir()
        filepath = self._generate_filename(
            "daily_hours", start_date, end_date
        )

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['日付', '時間', '分'])

            for dh in daily_hours:
                writer.writerow([
                    dh.date.isoformat(),
                    dh.total_hours,
                    dh.total_minutes
                ])

        return filepath

    def generate_total_hours_csv(
        self,
        total_minutes: int,
        start_date: date,
        end_date: date
    ) -> str:
        """
        期間合計工数をCSV出力

        Args:
            total_minutes: 合計分数
            start_date: 開始日
            end_date: 終了日

        Returns:
            出力したファイルのパス
        """
        self._ensure_output_dir()
        filepath = self._generate_filename(
            "total_hours", start_date, end_date
        )

        total_hours = total_minutes / 60.0

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['開始日', '終了日', '合計時間', '合計分'])
            writer.writerow([
                start_date.isoformat(),
                end_date.isoformat(),
                total_hours,
                total_minutes
            ])

        return filepath

    def generate_all(
        self,
        merged_intervals: Dict[date, List[MergedInterval]],
        daily_hours: List[DailyHours],
        total_minutes: int,
        start_date: date,
        end_date: date
    ) -> Dict[str, str]:
        """
        すべての出力ファイルを生成

        Args:
            merged_intervals: マージ済み時間区間の辞書
            daily_hours: 日別工数のリスト
            total_minutes: 合計分数
            start_date: 開始日
            end_date: 終了日

        Returns:
            生成したファイルのパスの辞書
        """
        files = {}

        files['merged_intervals'] = self.generate_merged_intervals_csv(
            merged_intervals, start_date, end_date
        )

        files['daily_hours'] = self.generate_daily_hours_csv(
            daily_hours, start_date, end_date
        )

        files['total_hours'] = self.generate_total_hours_csv(
            total_minutes, start_date, end_date
        )

        return files
