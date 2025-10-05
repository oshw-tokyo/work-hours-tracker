#!/usr/bin/env python3
"""
月別稼働時間集計ツール

解析済みのdaily_hours CSVファイルから月ごとの稼働時間を抽出して集計します。
"""

import csv
import os
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Tuple
import glob


class MonthlySummary:
    """月別稼働時間集計クラス"""

    def __init__(self, data_dir: str = "data"):
        """
        Args:
            data_dir: データディレクトリのパス
        """
        self.data_dir = data_dir

    def find_daily_hours_files(self) -> List[str]:
        """
        data/analysis/ 配下のdaily_hours_*.csvファイルをすべて検索

        Returns:
            daily_hoursファイルのパスリスト
        """
        analysis_dir = os.path.join(self.data_dir, "analysis")
        pattern = os.path.join(analysis_dir, "**", "daily_hours_*.csv")
        files = glob.glob(pattern, recursive=True)
        return sorted(files)

    def read_daily_hours_csv(self, filepath: str) -> List[Tuple[date, float, int]]:
        """
        daily_hours CSVファイルを読み込み

        Args:
            filepath: CSVファイルのパス

        Returns:
            (日付, 時間, 分) のタプルのリスト
        """
        daily_data = []

        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                day = date.fromisoformat(row['日付'])
                hours = float(row['時間'])
                minutes = int(row['分'])
                daily_data.append((day, hours, minutes))

        return daily_data

    def aggregate_by_month(
        self,
        all_daily_data: List[Tuple[date, float, int]]
    ) -> Dict[str, Dict[str, any]]:
        """
        日別データを月ごとに集計

        Args:
            all_daily_data: すべての日別データ

        Returns:
            月別集計データ {
                'YYYY-MM': {
                    'year_month': 'YYYY-MM',
                    'total_minutes': int,
                    'total_hours': float,
                    'days_worked': int,
                    'daily_details': [(date, minutes), ...]
                }
            }
        """
        monthly_data = defaultdict(lambda: {
            'total_minutes': 0,
            'days_worked': 0,
            'daily_details': []
        })

        for day, hours, minutes in all_daily_data:
            year_month = day.strftime('%Y-%m')
            monthly_data[year_month]['total_minutes'] += minutes
            monthly_data[year_month]['days_worked'] += 1
            monthly_data[year_month]['daily_details'].append((day, minutes))

        # 各月の合計時間を計算
        for year_month, data in monthly_data.items():
            data['year_month'] = year_month
            data['total_hours'] = data['total_minutes'] / 60.0
            # 日付順にソート
            data['daily_details'].sort(key=lambda x: x[0])

        return dict(monthly_data)

    def generate_monthly_summary_csv(
        self,
        monthly_data: Dict[str, Dict[str, any]],
        output_filepath: str = None
    ) -> str:
        """
        月別集計結果をCSVファイルに出力

        Args:
            monthly_data: 月別集計データ
            output_filepath: 出力ファイルパス（指定なしの場合は自動生成）

        Returns:
            出力ファイルのパス
        """
        if output_filepath is None:
            reports_dir = os.path.join(self.data_dir, "reports")
            os.makedirs(reports_dir, exist_ok=True)
            output_filepath = os.path.join(
                reports_dir,
                "monthly_summary.csv"
            )

        # 年月順にソート
        sorted_months = sorted(monthly_data.keys())

        with open(output_filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['年月', '稼働日数', '合計時間', '合計分'])

            for year_month in sorted_months:
                data = monthly_data[year_month]
                writer.writerow([
                    year_month,
                    data['days_worked'],
                    f"{data['total_hours']:.2f}",
                    data['total_minutes']
                ])

        return output_filepath

    def generate_monthly_detail_csv(
        self,
        monthly_data: Dict[str, Dict[str, any]],
        output_dir: str = None
    ) -> Dict[str, str]:
        """
        各月の詳細（日別データ）を月ごとのCSVファイルに出力

        Args:
            monthly_data: 月別集計データ
            output_dir: 出力ディレクトリ（指定なしの場合はreports/）

        Returns:
            {year_month: filepath} の辞書
        """
        if output_dir is None:
            output_dir = os.path.join(self.data_dir, "reports")

        os.makedirs(output_dir, exist_ok=True)

        output_files = {}

        for year_month, data in monthly_data.items():
            filepath = os.path.join(
                output_dir,
                f"monthly_detail_{year_month.replace('-', '')}.csv"
            )

            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['日付', '時間', '分'])

                for day, minutes in data['daily_details']:
                    hours = minutes / 60.0
                    writer.writerow([
                        day.isoformat(),
                        f"{hours:.2f}",
                        minutes
                    ])

            output_files[year_month] = filepath

        return output_files

    def run(self, generate_details: bool = True) -> Tuple[str, Dict[str, str]]:
        """
        月別集計処理を実行

        Args:
            generate_details: 月別詳細ファイルを生成するかどうか

        Returns:
            (summary_filepath, detail_filepaths) のタプル
        """
        print("月別集計処理を開始します...")

        # 1. daily_hoursファイルを検索
        daily_files = self.find_daily_hours_files()
        print(f"  検出したdaily_hoursファイル数: {len(daily_files)}")

        if not daily_files:
            print("エラー: daily_hours_*.csvファイルが見つかりません。")
            return None, {}

        # 2. すべての日別データを読み込み
        all_daily_data = []
        unique_dates = set()

        for filepath in daily_files:
            daily_data = self.read_daily_hours_csv(filepath)
            for day, hours, minutes in daily_data:
                # 重複チェック: 同じ日付が複数のファイルに含まれる場合は最新のもののみ使用
                if day not in unique_dates:
                    all_daily_data.append((day, hours, minutes))
                    unique_dates.add(day)

        print(f"  読み込んだ日別データ数: {len(all_daily_data)}日分")

        # 3. 月別集計
        monthly_data = self.aggregate_by_month(all_daily_data)
        print(f"  集計された月数: {len(monthly_data)}ヶ月")

        # 4. サマリーCSV生成
        summary_filepath = self.generate_monthly_summary_csv(monthly_data)
        print(f"\n月別サマリーを生成しました: {summary_filepath}")

        # 5. 詳細CSV生成（オプション）
        detail_filepaths = {}
        if generate_details:
            detail_filepaths = self.generate_monthly_detail_csv(monthly_data)
            print(f"\n月別詳細ファイルを生成しました:")
            for year_month, filepath in sorted(detail_filepaths.items()):
                total_hours = monthly_data[year_month]['total_hours']
                days = monthly_data[year_month]['days_worked']
                print(f"  {year_month}: {filepath}")
                print(f"    → {days}日稼働, 合計{total_hours:.2f}時間")

        return summary_filepath, detail_filepaths


def main():
    """メイン処理"""
    import argparse

    parser = argparse.ArgumentParser(
        description='月別稼働時間集計ツール'
    )
    parser.add_argument(
        '--data-dir',
        type=str,
        default='data',
        help='データディレクトリのパス（デフォルト: data）'
    )
    parser.add_argument(
        '--no-details',
        action='store_true',
        help='月別詳細ファイルを生成しない'
    )

    args = parser.parse_args()

    # 月別集計実行
    summary = MonthlySummary(data_dir=args.data_dir)
    summary_file, detail_files = summary.run(
        generate_details=not args.no_details
    )

    if summary_file:
        print("\n✓ 月別集計が完了しました！")
    else:
        print("\n✗ 月別集計に失敗しました。")


if __name__ == "__main__":
    main()
