"""
config.py
全局配置文件
"""
from pathlib import Path
from dataclasses import dataclass

# Project Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "output"
LOG_DIR = PROJECT_ROOT / "logs"
AUTH_STATE_PATH = PROJECT_ROOT / "playwright" / ".auth" / "state.json"

# Ensure directories exist
OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
AUTH_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)

# Task Settings
TARGET_TOPIC = ["张扣扣", "张扣扣案", "扣扣"]  # 关键词列表
TARGET_COUNT = 50                      # 目标采集数量
MIN_INTERACTION_THRESHOLD = 50         # 互动数阈值（点赞/转发等）
output_file_name = "data.jsonl"
OUTPUT_FILE = OUTPUT_DIR / output_file_name

# Target URL (已替换为你提供的URL)
# 注意：该URL看起来是登录跳转页。如果是搜索页，通常结构不同。
# 这里作为 Base URL 启动。
BASE_URL = "https://s.weibo.com/weibo?q=%E5%BC%A0%E6%89%A3%E6%89%A3" # 直接使用微博搜索链接示例，因为原链接是登录页

# Playwright Settings
HEADLESS = False       # 调试模式设为 False 可以看到浏览器动作
DEFAULT_TIMEOUT = 30000

@dataclass
class Selectors:
    """
    DOM 选择器配置。
    需根据实际页面结构填写。以下为通用/示例占位符，
    实际运行前需在浏览器 F12 查看并替换。
    """
    # 列表页中每一条内容的容器
    card_container: str = "div.card-wrap"

    # 在容器内查找具体字段
    content_text: str = "p.txt"
    publish_time: str = "div.from a[target='_blank']" # 通常是时间链接
    user_name: str = "div.info a.name"

    # 互动数据（通常在卡片底部）
    # 注意：不同站点结构差异很大，可能需要 xpath 或 css
    interaction_area: str = "div.card-act"

    # 翻页按钮
    next_page: str = "a.next"

# 实例化选择器
current_selectors = Selectors()
