#!/usr/bin/env python3
"""
Work Hours Tracker - メインエントリポイント

Google Calendarから業務委託の実工数を自動算出・管理するツール
"""

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from calendar_parser import CalendarParser
from interval_merger import IntervalMerger
from work_hours_calculator import WorkHoursCalculator
from output_generator import OutputGenerator
from config_manager import ConfigManager


def parse_arguments():
    """コマンドライン引数をパース"""
    parser = argparse.ArgumentParser(
        description='Google Calendarから実工数を算出するツール'
    )

    parser.add_argument(
        '--from',
        dest='start_date',
        type=str,
        help='開始日 (YYYY-MM-DD形式)'
    )

    parser.add_argument(
        '--to',
        dest='end_date',
        type=str,
        help='終了日 (YYYY-MM-DD形式)'
    )

    parser.add_argument(
        '--reset',
        action='store_true',
        help='処理済み記録をリセット'
    )

    parser.add_argument(
        '--ics',
        dest='ics_file',
        type=str,
        help='.icsファイルのパス（指定しない場合は自動検出）'
    )

    return parser.parse_args()


def determine_period(
    args_start: str,
    args_end: str,
    last_processed: date,
    data_min: date,
    data_max: date
) -> tuple:
    """
    処理期間を決定

    Returns:
        (start_date, end_date) のタプル
    """
    # 手動モード（期間指定あり）
    if args_start and args_end:
        start = date.fromisoformat(args_start)
        end = date.fromisoformat(args_end)

        # データ範囲でクリップ
        start = max(start, data_min)
        end = min(end, data_max)

        return start, end

    # 自動モード
    if last_processed:
        start = last_processed + timedelta(days=1)

        # データ範囲を超える場合はエラー
        if start > data_max:
            print(f"エラー: 処理対象データがありません。")
            print(f"  前回処理日: {last_processed}")
            print(f"  データ最終日: {data_max}")
            sys.exit(1)

        end = data_max
        return start, end

    # 初回実行（処理済み記録なし）
    return data_min, data_max


def main():
    """メイン処理"""
    args = parse_arguments()

    # 設定管理の初期化
    config = ConfigManager(
        config_dir=str(project_root / "config"),
        data_dir=str(project_root / "data")
    )

    # --reset オプション
    if args.reset:
        config.reset_processing_history()
        return

    try:
        # 1. キーワード設定読み込み
        print("キーワード設定を読み込んでいます...")
        keywords = config.load_keywords()
        print(f"  対象キーワード: {', '.join(keywords)}")

        # 2. 処理済み期間読み込み
        last_processed = config.load_last_processed_date()
        if last_processed:
            print(f"  前回処理日: {last_processed}")
        else:
            print("  前回処理日: なし（初回実行）")

        # 3. .icsファイルの読み込み
        if args.ics_file:
            ics_file = args.ics_file
        else:
            ics_file = config.get_latest_ics_file()

        if not ics_file:
            print("エラー: .icsファイルが見つかりません。")
            print("  Google Calendarからエクスポートしたzipファイルを data/ に配置してください。")
            sys.exit(1)

        print(f"\n.icsファイルを読み込んでいます: {ics_file}")

        # 4. カレンダーパース
        parser = CalendarParser(keywords)
        all_events = parser.parse_ics_file(ics_file)
        print(f"  総イベント数: {len(all_events)}")

        # 5. キーワードフィルタリング
        filtered_events = parser.filter_by_keywords(all_events)
        print(f"  対象イベント数: {len(filtered_events)}")

        if not filtered_events:
            print("エラー: 対象イベントが見つかりません。")
            print(f"  キーワード「{', '.join(keywords)}」で始まるイベントが存在しません。")
            sys.exit(1)

        # 6. データの日付範囲取得
        data_min, data_max = parser.get_date_range(filtered_events)
        print(f"  データ範囲: {data_min} ～ {data_max}")

        # 7. 処理期間決定
        start_date, end_date = determine_period(
            args.start_date,
            args.end_date,
            last_processed,
            data_min,
            data_max
        )
        print(f"\n処理期間: {start_date} ～ {end_date}")

        # 8. 期間フィルタリング
        period_events = parser.filter_by_period(
            filtered_events, start_date, end_date
        )
        print(f"  期間内イベント数: {len(period_events)}")

        if not period_events:
            print("エラー: 処理対象イベントがありません。")
            sys.exit(1)

        # 9. 時間区間のマージ
        print("\n時間区間を処理しています...")
        merged_intervals = IntervalMerger.process_and_merge(
            period_events, start_date, end_date
        )
        total_days = len(merged_intervals)
        print(f"  処理日数: {total_days}日")

        # 10. 工数計算
        print("\n工数を計算しています...")
        calculator = WorkHoursCalculator()
        daily_hours = calculator.calculate_daily_hours(merged_intervals)
        total_minutes = calculator.calculate_total_hours(daily_hours)

        total_hours = total_minutes / 60.0
        hours = total_minutes // 60
        minutes = total_minutes % 60

        print(f"  総工数: {hours}時間{minutes}分 ({total_hours:.2f}時間)")

        # 11. 出力ファイル生成
        print("\n出力ファイルを生成しています...")
        output = OutputGenerator(output_dir=str(project_root / "data"))
        files = output.generate_all(
            merged_intervals,
            daily_hours,
            total_minutes,
            start_date,
            end_date
        )

        print("  生成されたファイル:")
        for key, filepath in files.items():
            print(f"    - {filepath}")

        # 12. 処理済み記録更新
        config.save_last_processed_date(end_date)
        print(f"\n処理済み記録を更新しました: {end_date}")

        print("\n✓ 処理が完了しました！")

    except FileNotFoundError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"エラー: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"予期しないエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
