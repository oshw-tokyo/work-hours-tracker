# アーキテクチャ設計書

## 1. システム全体構成

```
┌─────────────────────────────────────────────────────────────┐
│                     Google Calendar                          │
│                  (全期間のイベントデータ)                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ 手動エクスポート (.ics zip)
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    data/ ディレクトリ                         │
│                  (ダウンロードした.icsファイル)                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   工数算出プログラム                          │
│                                                               │
│  1. .icsファイルの読み込み                                     │
│  2. キーワードフィルタリング                                   │
│  3. 時間区間の論理和計算                                       │
│  4. 日跨ぎ処理                                                │
│  5. 工数集計                                                  │
│  6. 結果出力                                                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                       出力ファイル                            │
│                                                               │
│  • merged_intervals_*.csv (検証用中間データ)                  │
│  • daily_hours_*.csv (日別工数)                              │
│  • total_hours_*.csv (期間合計工数・請求用)                   │
└─────────────────────────────────────────────────────────────┘
```

## 2. モジュール構成

### 2.1 ディレクトリ構造

```
work-hours-tracker/
├── src/                          # ソースコード
│   ├── main.py                   # エントリポイント
│   ├── calendar_parser.py        # iCalendarパーサー
│   ├── interval_merger.py        # 時間区間の論理和計算
│   ├── work_hours_calculator.py  # 工数計算ロジック
│   ├── output_generator.py       # 出力ファイル生成
│   └── config_manager.py         # 設定管理
│
├── data/                         # データ保存先（.gitignore）
│   ├── *.ics                     # カレンダーデータ
│   ├── last_processed.json       # 処理済み期間記録
│   ├── merged_intervals_*.csv    # 中間データ出力
│   ├── daily_hours_*.csv         # 日別工数出力
│   └── total_hours_*.csv         # 期間合計出力
│
├── config/                       # 設定ファイル
│   ├── keywords.txt              # キーワード設定（.gitignore）
│   └── keywords.txt.sample       # サンプル
│
├── docs/                         # ドキュメント
│   ├── requirements.md           # 要件定義書
│   ├── architecture.md           # アーキテクチャ設計書（本文書）
│   └── implementation-plan.md    # 実装計画
│
├── tests/                        # テストコード
│   ├── test_interval_merger.py
│   ├── test_calculator.py
│   └── sample_calendar.ics       # テストデータ
│
├── .gitignore
├── requirements.txt
└── README.md
```

### 2.2 各モジュールの責務

#### 2.2.1 main.py
- コマンドライン引数のパース
- 処理フローの制御
- エラーハンドリング

#### 2.2.2 calendar_parser.py
- .icsファイルの読み込み
- iCalendar形式のパース
- キーワードフィルタリング
- タイムゾーン変換（UTC → JST）
- 全日イベントの除外

#### 2.2.3 interval_merger.py
- 時間区間の論理和計算アルゴリズム
- 日跨ぎイベントの分割処理
- ソート・マージ処理

#### 2.2.4 work_hours_calculator.py
- 日別工数の集計
- 期間合計工数の算出
- 5分単位での丸め処理

#### 2.2.5 output_generator.py
- CSV出力（中間データ、日別、合計）
- .ics出力（オプション）
- ファイル命名規則の適用

#### 2.2.6 config_manager.py
- キーワード設定の読み込み
- 処理済み期間の記録・読み取り
- データ巻き戻し機能

## 3. データフロー

### 3.1 処理フロー全体像

```
START
  │
  ├─ コマンドライン引数解析
  │   ├─ --from, --to: 期間指定モード
  │   ├─ --reset: 処理済み記録リセット
  │   └─ 引数なし: 自動期間検出モード
  │
  ├─ 設定ファイル読み込み
  │   ├─ keywords.txt (キーワード設定)
  │   └─ last_processed.json (処理済み記録)
  │
  ├─ .icsファイル検索・読み込み
  │   └─ data/ ディレクトリ内の最新.ics
  │
  ├─ 処理期間の決定
  │   ├─ 自動モード: 前回最終日+1 ～ データ最終日
  │   └─ 手動モード: 指定期間（データ範囲でクリップ）
  │
  ├─ イベントフィルタリング
  │   ├─ キーワードマッチング
  │   ├─ 全日イベント除外
  │   └─ 期間フィルタリング
  │
  ├─ タイムゾーン正規化
  │   └─ UTC → JST変換
  │
  ├─ 日跨ぎイベント分割
  │   └─ 日付境界で分割
  │
  ├─ 日別時間区間の論理和計算
  │   ├─ 日ごとにグループ化
  │   ├─ 区間ソート
  │   └─ マージ処理
  │
  ├─ 工数集計
  │   ├─ 日別工数計算
  │   └─ 期間合計計算
  │
  ├─ 出力ファイル生成
  │   ├─ merged_intervals_YYYYMMDD_YYYYMMDD.csv
  │   ├─ daily_hours_YYYYMMDD_YYYYMMDD.csv
  │   └─ total_hours_YYYYMMDD_YYYYMMDD.csv
  │
  ├─ 処理済み記録更新
  │   └─ last_processed.json に最終日を保存
  │
END
```

### 3.2 詳細データフロー

#### 3.2.1 イベントデータ構造

```python
# 生イベントデータ（.icsから抽出）
RawEvent = {
    'summary': str,           # 例: "PROJECT: Daily Meeting"
    'dtstart': datetime,      # 開始日時（JST変換済み）
    'dtend': datetime,        # 終了日時（JST変換済み）
    'is_all_day': bool        # 全日イベントフラグ
}

# 時間区間データ（日跨ぎ分割後）
Interval = {
    'date': date,             # 日付
    'start_time': time,       # 開始時刻
    'end_time': time,         # 終了時刻
    'summary': str            # イベント名（デバッグ用）
}

# マージ済み区間
MergedInterval = {
    'date': date,             # 日付
    'start_time': time,       # 開始時刻
    'end_time': time,         # 終了時刻
    'duration_minutes': int   # 時間（分）
}

# 日別工数
DailyHours = {
    'date': date,             # 日付
    'total_hours': float,     # 合計時間
    'total_minutes': int      # 合計分
}
```

## 4. 核心アルゴリズム

### 4.1 時間区間の論理和（Interval Merge）

**アルゴリズム**: Sweep Line（走査線法）

```python
def merge_intervals(intervals: List[Interval]) -> List[MergedInterval]:
    """
    時間区間の論理和を計算

    計算量: O(n log n)  # ソートのコスト
    """
    if not intervals:
        return []

    # 1. 開始時刻でソート
    sorted_intervals = sorted(intervals, key=lambda x: x['start_time'])

    merged = []
    current_start = sorted_intervals[0]['start_time']
    current_end = sorted_intervals[0]['end_time']

    for interval in sorted_intervals[1:]:
        if interval['start_time'] <= current_end:
            # 重複あり: 終了時刻を更新
            current_end = max(current_end, interval['end_time'])
        else:
            # 重複なし: 現在の区間を確定し、新しい区間を開始
            merged.append({
                'start_time': current_start,
                'end_time': current_end,
                'duration_minutes': (current_end - current_start).total_seconds() / 60
            })
            current_start = interval['start_time']
            current_end = interval['end_time']

    # 最後の区間を追加
    merged.append({
        'start_time': current_start,
        'end_time': current_end,
        'duration_minutes': (current_end - current_start).total_seconds() / 60
    })

    return merged
```

**処理例**:
```
入力:
  [10:15-18:30], [10:00-10:30], [15:00-16:00], [22:00-23:00]

ソート後:
  [10:00-10:30], [10:15-18:30], [15:00-16:00], [22:00-23:00]

マージ処理:
  1. [10:00-10:30] → current: 10:00-10:30
  2. [10:15-18:30] → 重複あり → current: 10:00-18:30
  3. [15:00-16:00] → 重複あり → current: 10:00-18:30 (変化なし)
  4. [22:00-23:00] → 重複なし → 確定: [10:00-18:30], current: 22:00-23:00

出力:
  [10:00-18:30] (8時間30分), [22:00-23:00] (1時間)
  合計: 9時間30分
```

### 4.2 日跨ぎイベントの分割

```python
def split_cross_day_event(event: RawEvent) -> List[Interval]:
    """
    日をまたぐイベントを日ごとに分割

    例: 2025-03-31 23:00 ～ 2025-04-01 01:00
    → [
        {date: 2025-03-31, start: 23:00, end: 24:00},
        {date: 2025-04-01, start: 00:00, end: 01:00}
      ]
    """
    intervals = []
    current_date = event['dtstart'].date()
    end_date = event['dtend'].date()

    # 開始日
    intervals.append({
        'date': current_date,
        'start_time': event['dtstart'].time(),
        'end_time': time(23, 59, 59) if current_date < end_date else event['dtend'].time(),
        'summary': event['summary']
    })

    # 中間日（複数日跨ぐ場合）
    current_date += timedelta(days=1)
    while current_date < end_date:
        intervals.append({
            'date': current_date,
            'start_time': time(0, 0),
            'end_time': time(23, 59, 59),
            'summary': event['summary']
        })
        current_date += timedelta(days=1)

    # 終了日（開始日と異なる場合）
    if event['dtstart'].date() < end_date:
        intervals.append({
            'date': end_date,
            'start_time': time(0, 0),
            'end_time': event['dtend'].time(),
            'summary': event['summary']
        })

    return intervals
```

### 4.3 境界日の処理（重要）

**課題**: 処理期間の境界日で日跨ぎイベントが発生した場合の整合性確保

**解決策**: 境界日の処理ロジック

```python
def process_boundary_events(events: List[RawEvent], end_date: date) -> List[Interval]:
    """
    境界日の日跨ぎイベントを適切に処理

    例: 2025-03-31までの処理時
      - 2025-03-31 23:00 ～ 2025-04-01 01:00のイベント
      → 3/31分のみ処理、4/1分は次回処理に委ねる
    """
    intervals = []

    for event in events:
        if event['dtstart'].date() > end_date:
            # 開始日が境界日を超える → スキップ
            continue

        if event['dtend'].date() <= end_date:
            # 終了日が境界日以内 → 通常処理
            intervals.extend(split_cross_day_event(event))
        else:
            # 終了日が境界日を超える → 境界日までを処理
            truncated_event = event.copy()
            truncated_event['dtend'] = datetime.combine(
                end_date,
                time(23, 59, 59)
            )
            intervals.extend(split_cross_day_event(truncated_event))

    return intervals
```

**境界日の注意点**:
- 前回処理: 3/31までのデータを処理 → 3/31 23:00-24:00を計上
- 今回処理: 4/1以降のデータを処理 → 4/1 00:00-01:00を計上
- データの重複・抜け落ちなし

### 4.4 期間決定アルゴリズム

```python
def determine_processing_period(
    args_from: Optional[date],
    args_to: Optional[date],
    last_processed: Optional[date],
    data_min_date: date,
    data_max_date: date
) -> Tuple[date, date]:
    """
    処理期間を決定

    優先順位:
    1. コマンドライン引数による期間指定
    2. 前回処理日からの自動検出
    3. データ全体
    """
    # 手動モード
    if args_from and args_to:
        # データ範囲でクリップ
        start = max(args_from, data_min_date)
        end = min(args_to, data_max_date)
        return start, end

    # 自動モード
    if last_processed:
        start = last_processed + timedelta(days=1)
        # データ範囲を超える場合はエラー
        if start > data_max_date:
            raise ValueError(f"No new data to process. Last processed: {last_processed}")
        end = data_max_date
        return start, end

    # 初回実行（処理済み記録なし）
    return data_min_date, data_max_date
```

## 5. タイムゾーン処理

### 5.1 Google Calendarのタイムゾーン仕様

.icsファイルには2種類の時刻表記が混在：

1. **UTC形式**: `DTSTART:20250613T050000Z`
2. **タイムゾーン指定**: `DTSTART;TZID=Asia/Tokyo:20250711T095500`

### 5.2 正規化処理

```python
def normalize_datetime(dt: datetime, tzinfo_str: Optional[str]) -> datetime:
    """
    すべての日時をJST（Asia/Tokyo）に正規化
    """
    import pytz

    jst = pytz.timezone('Asia/Tokyo')

    if dt.tzinfo is None:
        # タイムゾーン情報なし
        if tzinfo_str == 'Asia/Tokyo':
            return jst.localize(dt)
        else:
            # デフォルトはUTCと仮定
            utc_dt = pytz.utc.localize(dt)
            return utc_dt.astimezone(jst)
    elif dt.tzinfo == pytz.utc:
        # UTC → JST変換
        return dt.astimezone(jst)
    else:
        # すでに別のタイムゾーン → JST変換
        return dt.astimezone(jst)
```

## 6. 出力仕様

### 6.1 中間データ（merged_intervals_*.csv）

検証用に、論理和計算後の時間区間を出力。

**列構成**:
```csv
日付,開始時刻,終了時刻,時間（分）
2025-03-01,10:00,18:30,510
2025-03-01,22:00,23:00,60
2025-03-02,09:00,17:00,480
```

### 6.2 日別工数（daily_hours_*.csv）

**列構成**:
```csv
日付,時間,分
2025-03-01,9.5,570
2025-03-02,8.0,480
```

### 6.3 期間合計（total_hours_*.csv）

freee請求書への転載用。

**列構成**:
```csv
開始日,終了日,合計時間,合計分
2025-03-01,2025-03-31,120.5,7230
```

## 7. エラーハンドリング

### 7.1 想定されるエラー

1. **ファイル不在**: .icsファイルが見つからない
2. **パースエラー**: 不正な.ics形式
3. **期間エラー**: 処理対象データなし
4. **設定エラー**: keywords.txt不在

### 7.2 エラー処理方針

```python
# エラーメッセージは明確に
try:
    calendar_data = parse_ics_file(ics_path)
except FileNotFoundError:
    print(f"エラー: .icsファイルが見つかりません: {ics_path}")
    print("Google Calendarからエクスポートしたzipファイルを data/ に配置してください。")
    sys.exit(1)
except ValueError as e:
    print(f"エラー: {e}")
    sys.exit(1)
```

## 8. テスト戦略

### 8.1 単体テスト

- `test_interval_merger.py`: 論理和計算の正確性
  - 基本的なマージ
  - 重複パターン（完全重複、部分重複、隣接）
  - エッジケース（0分、24時間跨ぎ）

- `test_calculator.py`: 工数計算
  - 5分単位の丸め
  - 日跨ぎ分割
  - 境界日処理

### 8.2 統合テスト

- サンプル.icsファイルを用いたエンドツーエンド検証
- 出力ファイルの整合性チェック

### 8.3 手動検証

- 中間データをGoogleカレンダーにインポートして目視確認

## 9. パフォーマンス考慮事項

- イベント数: 数千件規模を想定
- 処理時間: 1秒以内（目標）
- メモリ使用量: 最小化（ストリーミング処理は不要）

**最適化ポイント**:
- ソート: O(n log n)
- マージ: O(n)
- 全体: O(n log n) で十分高速
