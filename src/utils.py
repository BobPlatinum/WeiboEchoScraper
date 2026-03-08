"""
utils.py
工具函数：日志、休眠、数据处理
"""
import logging
import random
import time
from pathlib import Path

def setup_logging(log_dir: Path, name: str = "spider"):
    log_file = log_dir / f"{name}.log"

    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Clear existing handlers
    if logger.hasHandlers():
        logger.handlers.clear()

    # File Handler
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    # Console Handler
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    return logger

def random_sleep(min_seconds=1, max_seconds=3):
    """随机等待一段时间，模拟人类操作"""
    time.sleep(random.uniform(min_seconds, max_seconds))

def clean_text(text: str) -> str:
    """清洗文本：去空格、换行"""
    if not text:
        return ""
    return text.strip().replace('\n', ' ').replace('\r', '')

def parse_int(text: str) -> int:
    """尝试解析数字，失败返回0"""
    if not text:
        return 0
    import re
    # 提取数字，例如 "转发 102" -> 102
    nums = re.findall(r'\d+', text)
    if nums:
        return int(nums[0])
    return 0

