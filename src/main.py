"""
main.py
程序入口
"""

from config import LOG_DIR, TARGET_TOPIC, MIN_INTERACTION_THRESHOLD
from utils import setup_logging
from validators import ContentValidator
from data_pipeline import DataPipeline
from spider import Spider

def main():
    logger = setup_logging(LOG_DIR, "topic_collector")
    logger.info("=== 采集任务启动 ===")
    logger.info(f"目标话题: {TARGET_TOPIC}")
    logger.info(f"互动阈值: > {MIN_INTERACTION_THRESHOLD}")

    # 1. 初始化校验器
    validator = ContentValidator(
        keywords=TARGET_TOPIC,
        min_interactions=MIN_INTERACTION_THRESHOLD
    )

    # 2. 初始化管道
    pipeline = DataPipeline(validator, logger)
    if pipeline.is_target_reached():
        logger.info("目标数量已达成，无需运行。")
        return

    # 3. 初始化爬虫
    spider = Spider(logger)

    # 4. 开始运行
    try:
        spider.start(pipeline)
    except KeyboardInterrupt:
        logger.info("用户停止任务")
    except Exception as e:
        logger.error(f"主程序崩溃: {e}")

    logger.info(f"任务结束。当前共收集: {pipeline.collected_count} 条")

if __name__ == "__main__":
    main()

