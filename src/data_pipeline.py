"""
data_pipeline.py
数据处理管道：负责接收数据、去重、验证、保存。
"""
import json
from pathlib import Path
from models import ContentRecord
from validators import ContentValidator
from config import OUTPUT_FILE, TARGET_COUNT
from utils import setup_logging

class DataPipeline:
    def __init__(self, validator: ContentValidator, logger):
        self.validator = validator
        self.logger = logger
        self.output_file = OUTPUT_FILE
        self.seen_urls = set()
        self.collected_count = 0
        self._load_seen()

    def _load_seen(self):
        """如果文件存在，加载已把保存的URL防止重复"""
        if self.output_file.exists():
            with open(self.output_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        if 'url' in data:
                            self.seen_urls.add(data['url'])
                    except:
                        pass
        self.collected_count = len(self.seen_urls)
        self.logger.info(f"Pipeline 初始化：已存在 {self.collected_count} 条记录")

    def process(self, record: ContentRecord) -> bool:
        """
        处理单条记录。
        """
        # 1. 去重
        if record.url in self.seen_urls:
            return False

        # 2. 校验（主要看互动数）
        if not self.validator.is_valid(record):
            # 更新日志：仅提示互动不足
            self.logger.info(f"⏭️  过滤: 互动 {record.interactions} (需≥{self.validator.min_interactions}) / {record.username}")
            return False

        # 3. 保存
        self._save(record)
        return True

    def _save(self, record: ContentRecord):
        with open(self.output_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record.to_dict(), ensure_ascii=False) + '\n')

        self.seen_urls.add(record.url)
        self.collected_count += 1
        self.logger.info(f"✅ 已保存第 {self.collected_count} 条：{record.username} - 互动:{record.interactions}")

    def is_target_reached(self) -> bool:
        return self.collected_count >= TARGET_COUNT
