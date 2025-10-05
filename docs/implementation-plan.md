# 実装計画

## 1. 実装フェーズ

### フェーズ1: 基盤構築（優先度: 高）
1. プロジェクト構成の確定
2. 依存ライブラリのインストール
3. 設定ファイルの作成

### フェーズ2: コア機能実装（優先度: 高）
4. iCalendarパーサーの実装
5. 時間区間論理和アルゴリズムの実装
6. 日跨ぎ処理の実装
7. 工数計算ロジックの実装

### フェーズ3: I/O処理（優先度: 高）
8. 設定管理の実装
9. 出力ファイル生成の実装
10. メインエントリポイントの実装

### フェーズ4: テストと検証（優先度: 中）
11. 単体テストの作成
12. サンプルデータでの動作確認
13. 実データでの検証

### フェーズ5: ドキュメント整備（優先度: 中）
14. README作成
15. 使用方法の記載
16. トラブルシューティングガイド

### フェーズ6: 仕上げ（優先度: 低）
17. エラーハンドリングの強化
18. .gitignore設定
19. GitHub公開準備

## 2. 詳細タスクリスト

### ✅ フェーズ1: 基盤構築

#### タスク1.1: プロジェクト構成の確定
- [x] ディレクトリ構造作成
- [x] 要件定義書作成
- [x] アーキテクチャ設計書作成
- [ ] requirements.txt作成

#### タスク1.2: 設定ファイル準備
- [ ] `config/keywords.txt.sample` 作成
- [ ] `data/.gitkeep` 作成（空ディレクトリ保持用）
- [ ] `.gitignore` 作成

### ⬜ フェーズ2: コア機能実装

#### タスク2.1: calendar_parser.py
**目的**: .icsファイルの読み込みとパース

**機能**:
- [ ] .icsファイルの読み込み
- [ ] iCalendar形式のパース（icalendarライブラリ使用）
- [ ] キーワードフィルタリング
- [ ] タイムゾーン正規化（UTC → JST）
- [ ] 全日イベントの除外
- [ ] 期間フィルタリング

**クラス設計**:
```python
class CalendarParser:
    def __init__(self, keywords: List[str]):
        self.keywords = keywords

    def parse_ics_file(self, file_path: str) -> List[Event]:
        """icsファイルをパースしてイベントリストを返す"""
        pass

    def filter_by_keywords(self, events: List[Event]) -> List[Event]:
        """キーワードでフィルタリング"""
        pass

    def filter_by_period(self, events: List[Event], start: date, end: date) -> List[Event]:
        """期間でフィルタリング"""
        pass

    def normalize_timezone(self, dt: datetime, tzinfo: str) -> datetime:
        """タイムゾーン正規化"""
        pass
```

#### タスク2.2: interval_merger.py
**目的**: 時間区間の論理和計算

**機能**:
- [ ] 日跨ぎイベントの分割
- [ ] 時間区間のソート
- [ ] Sweep Lineアルゴリズムによるマージ
- [ ] 境界日処理

**クラス設計**:
```python
class IntervalMerger:
    @staticmethod
    def split_cross_day_event(event: Event) -> List[Interval]:
        """日跨ぎイベントを日ごとに分割"""
        pass

    @staticmethod
    def merge_intervals(intervals: List[Interval]) -> List[MergedInterval]:
        """時間区間の論理和を計算"""
        pass

    @staticmethod
    def process_boundary_events(events: List[Event], end_date: date) -> List[Interval]:
        """境界日の処理"""
        pass
```

#### タスク2.3: work_hours_calculator.py
**目的**: 工数の集計と計算

**機能**:
- [ ] 日別工数の計算
- [ ] 期間合計工数の計算
- [ ] 5分単位での丸め処理

**クラス設計**:
```python
class WorkHoursCalculator:
    @staticmethod
    def calculate_daily_hours(merged_intervals: List[MergedInterval]) -> Dict[date, float]:
        """日別工数を計算"""
        pass

    @staticmethod
    def calculate_total_hours(daily_hours: Dict[date, float]) -> float:
        """期間合計工数を計算"""
        pass

    @staticmethod
    def round_to_5min(minutes: int) -> int:
        """5分単位に丸め"""
        pass
```

### ⬜ フェーズ3: I/O処理

#### タスク3.1: config_manager.py
**目的**: 設定ファイルの管理

**機能**:
- [ ] キーワード設定の読み込み
- [ ] 処理済み期間の読み込み・保存
- [ ] データ巻き戻し機能

**クラス設計**:
```python
class ConfigManager:
    def __init__(self, config_dir: str = "config", data_dir: str = "data"):
        self.config_dir = config_dir
        self.data_dir = data_dir

    def load_keywords(self) -> List[str]:
        """キーワード設定を読み込み"""
        pass

    def load_last_processed_date(self) -> Optional[date]:
        """最後に処理した日付を読み込み"""
        pass

    def save_last_processed_date(self, date: date):
        """最後に処理した日付を保存"""
        pass

    def reset_processing_history(self):
        """処理済み記録をリセット"""
        pass
```

#### タスク3.2: output_generator.py
**目的**: 出力ファイルの生成

**機能**:
- [ ] 中間データCSV出力
- [ ] 日別工数CSV出力
- [ ] 期間合計CSV出力
- [ ] ファイル名生成（日付付き）

**クラス設計**:
```python
class OutputGenerator:
    def __init__(self, output_dir: str = "data"):
        self.output_dir = output_dir

    def generate_merged_intervals_csv(
        self,
        intervals: List[MergedInterval],
        start_date: date,
        end_date: date
    ):
        """中間データCSVを生成"""
        pass

    def generate_daily_hours_csv(
        self,
        daily_hours: Dict[date, float],
        start_date: date,
        end_date: date
    ):
        """日別工数CSVを生成"""
        pass

    def generate_total_hours_csv(
        self,
        total_hours: float,
        start_date: date,
        end_date: date
    ):
        """期間合計CSVを生成"""
        pass
```

#### タスク3.3: main.py
**目的**: エントリポイント

**機能**:
- [ ] コマンドライン引数のパース
- [ ] 処理フローの制御
- [ ] エラーハンドリング

**処理フロー**:
```python
def main():
    # 1. 引数解析
    args = parse_arguments()

    # 2. 設定読み込み
    config = ConfigManager()
    keywords = config.load_keywords()
    last_processed = config.load_last_processed_date()

    # 3. .icsファイル読み込み
    parser = CalendarParser(keywords)
    events = parser.parse_ics_file(args.ics_file)

    # 4. 処理期間決定
    start_date, end_date = determine_period(args, last_processed, events)

    # 5. フィルタリング
    filtered_events = parser.filter_by_period(events, start_date, end_date)

    # 6. 時間区間マージ
    merger = IntervalMerger()
    intervals = merger.split_and_merge(filtered_events, end_date)

    # 7. 工数計算
    calculator = WorkHoursCalculator()
    daily_hours = calculator.calculate_daily_hours(intervals)
    total_hours = calculator.calculate_total_hours(daily_hours)

    # 8. 出力生成
    output = OutputGenerator()
    output.generate_all(intervals, daily_hours, total_hours, start_date, end_date)

    # 9. 処理済み記録更新
    config.save_last_processed_date(end_date)

    print(f"処理完了: {start_date} ～ {end_date}")
    print(f"総工数: {total_hours}時間")
```

### ⬜ フェーズ4: テストと検証

#### タスク4.1: 単体テスト作成
- [ ] `tests/test_interval_merger.py`
  - 基本的なマージ
  - 重複パターン
  - エッジケース
- [ ] `tests/test_calculator.py`
  - 工数計算
  - 5分単位丸め
- [ ] `tests/test_calendar_parser.py`
  - .icsパース
  - フィルタリング

#### タスク4.2: テストデータ作成
- [ ] `tests/sample_calendar.ics` - サンプルカレンダー
- [ ] 既知の結果を持つテストケース

#### タスク4.3: 動作確認
- [ ] サンプルデータでの実行
- [ ] 実データでの検証
- [ ] 中間データのカレンダー表示確認

### ⬜ フェーズ5: ドキュメント整備

#### タスク5.1: README.md作成
- [ ] プロジェクト概要
- [ ] インストール手順
- [ ] 使用方法
- [ ] トラブルシューティング
- [ ] ライセンス情報

#### タスク5.2: 使用方法ドキュメント
- [ ] Google Calendarからのエクスポート手順
- [ ] 初回セットアップ
- [ ] 定期実行方法
- [ ] データ巻き戻し方法

### ⬜ フェーズ6: 仕上げ

#### タスク6.1: エラーハンドリング強化
- [ ] ファイル不在エラー
- [ ] パースエラー
- [ ] 期間エラー
- [ ] ユーザーフレンドリーなエラーメッセージ

#### タスク6.2: .gitignore設定
- [ ] 機密情報の除外
- [ ] サンプルファイルの配置

#### タスク6.3: GitHub公開準備
- [ ] LICENSE ファイル作成
- [ ] CONTRIBUTING.md（必要に応じて）
- [ ] GitHub Actions（CI/CD、オプション）

## 3. マイルストーン

### マイルストーン1: MVP（Minimum Viable Product）
**期限**: 実装開始から1-2日

**完了条件**:
- [ ] .icsファイルを読み込める
- [ ] キーワードフィルタリングができる
- [ ] 時間区間の論理和計算ができる
- [ ] CSVファイルを出力できる

### マイルストーン2: 完全機能実装
**期限**: 実装開始から3-4日

**完了条件**:
- [ ] 日跨ぎ処理が正しく動作
- [ ] 境界日処理が正しく動作
- [ ] 処理済み期間管理が動作
- [ ] 全出力形式に対応

### マイルストーン3: 本番運用準備完了
**期限**: 実装開始から5-7日

**完了条件**:
- [ ] テストが全て通る
- [ ] 実データで検証済み
- [ ] ドキュメント完備
- [ ] GitHub公開準備完了

## 4. リスクと対策

### リスク1: iCalendar形式の多様性
**内容**: Google Calendarのエクスポート形式に未知のパターンが含まれる可能性

**対策**:
- 実データでの早期検証
- エラーハンドリングの充実
- デバッグモードの実装

### リスク2: 境界日処理の複雑性
**内容**: 日跨ぎイベントの境界日処理にバグが混入する可能性

**対策**:
- 詳細な単体テスト
- 複数パターンのテストケース
- 中間データの目視確認機能

### リスク3: タイムゾーン処理
**内容**: UTC/JSTの変換ミス

**対策**:
- pytzライブラリの使用
- タイムゾーン正規化の徹底
- テストケースでの検証

## 5. 実装優先順位

### 高優先度（必須機能）
1. ✅ プロジェクト構成
2. ⬜ iCalendarパーサー
3. ⬜ 時間区間論理和アルゴリズム
4. ⬜ 日跨ぎ処理
5. ⬜ CSV出力
6. ⬜ 基本的なCLI

### 中優先度（重要機能）
7. ⬜ 処理済み期間管理
8. ⬜ 境界日処理の精緻化
9. ⬜ エラーハンドリング
10. ⬜ README作成

### 低優先度（追加機能）
11. ⬜ .ics形式での中間データ出力
12. ⬜ 詳細ログ出力
13. ⬜ 進捗表示
14. ⬜ GitHub Actions

## 6. 次のステップ

**immediate次のアクション**:
1. `requirements.txt` 作成
2. 設定ファイルサンプル作成
3. `.gitignore` 作成
4. `calendar_parser.py` 実装開始

**確認事項**:
- 実装開始前にユーザーに最終確認
- 不明点があれば質問
