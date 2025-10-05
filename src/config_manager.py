"""
設定管理

キーワード設定ファイルと処理済み期間記録ファイルを管理します。
"""

import json
import os
from datetime import date
from typing import List, Optional


class ConfigManager:
    """設定管理クラス"""

    def __init__(
        self,
        config_dir: str = "config",
        data_dir: str = "data"
    ):
        """
        Args:
            config_dir: 設定ファイルのディレクトリ
            data_dir: データファイルのディレクトリ
        """
        self.config_dir = config_dir
        self.data_dir = data_dir
        self.keywords_file = os.path.join(config_dir, "keywords.txt")
        self.last_processed_file = os.path.join(data_dir, "last_processed.json")

    def load_keywords(self) -> List[str]:
        """
        キーワード設定ファイルを読み込む

        Returns:
            キーワードのリスト

        Raises:
            FileNotFoundError: ファイルが見つからない場合
        """
        if not os.path.exists(self.keywords_file):
            raise FileNotFoundError(
                f"キーワード設定ファイルが見つかりません: {self.keywords_file}\n"
                f"config/keywords.txt.sample をコピーして作成してください。"
            )

        keywords = []
        with open(self.keywords_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # コメント行と空行を無視
                if line and not line.startswith('#'):
                    keywords.append(line)

        if not keywords:
            raise ValueError(
                f"キーワードが設定されていません: {self.keywords_file}"
            )

        return keywords

    def load_last_processed_date(self) -> Optional[date]:
        """
        最後に処理した日付を読み込む

        Returns:
            最後に処理した日付、または None（記録がない場合）
        """
        if not os.path.exists(self.last_processed_file):
            return None

        try:
            with open(self.last_processed_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                date_str = data.get('last_processed_date')
                if date_str:
                    return date.fromisoformat(date_str)
                return None
        except Exception as e:
            print(f"警告: 処理済み記録の読み込みに失敗しました: {e}")
            return None

    def save_last_processed_date(self, processed_date: date):
        """
        最後に処理した日付を保存

        Args:
            processed_date: 処理した日付
        """
        # ディレクトリが存在しない場合は作成
        os.makedirs(self.data_dir, exist_ok=True)

        data = {
            'last_processed_date': processed_date.isoformat()
        }

        with open(self.last_processed_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def reset_processing_history(self):
        """
        処理済み記録をリセット（ファイルを削除）
        """
        if os.path.exists(self.last_processed_file):
            os.remove(self.last_processed_file)
            print(f"処理済み記録をリセットしました: {self.last_processed_file}")
        else:
            print("処理済み記録は存在しません。")

    def find_ics_files(self) -> List[str]:
        """
        data/source/ ディレクトリ内の.icsファイルを検索

        Returns:
            .icsファイルのパスのリスト（更新日時でソート）
        """
        source_dir = os.path.join(self.data_dir, "source")
        if not os.path.exists(source_dir):
            return []

        ics_files = []
        for filename in os.listdir(source_dir):
            if filename.endswith('.ics'):
                filepath = os.path.join(source_dir, filename)
                ics_files.append(filepath)

        # 更新日時でソート（最新が最後）
        ics_files.sort(key=lambda x: os.path.getmtime(x))

        return ics_files

    def get_latest_ics_file(self) -> Optional[str]:
        """
        最新の.icsファイルを取得

        Returns:
            最新の.icsファイルのパス、または None
        """
        ics_files = self.find_ics_files()
        if ics_files:
            return ics_files[-1]
        return None
