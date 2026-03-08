"""
validators.py
数据校验与清洗逻辑：
1. 关键词过滤（是否包含目标话题）
2. 阈值过滤（是否满足互动数要求）
"""

class ContentValidator:
    def __init__(self, keywords: list[str], min_interactions: int = 0, min_replies: int = 0):
        self.keywords = keywords
        self.min_interactions = min_interactions
        self.min_replies = min_replies

    def is_valid(self, record) -> bool:
        """
        判断记录是否符合采集要求：
        由于数据源已经是精准搜索结果，这里不再强制校验内容关键词，
        防止因为长文折叠导致关键词未被提取而误杀。
        主要依据：互动数是否达标。
        """
        # 1. 关键词检查 (可选，目前移除强制性，仅作搜索结果信任)
        # content_lower = record.content.lower()
        # has_keyword = any(k.lower() in content_lower for k in self.keywords)

        # 2. 阈值检查 (互动数 OR 回复数 达标即可)
        # 根据用户需求
        is_popular = (record.interactions >= self.min_interactions) or (record.reply_count > self.min_replies)

        return is_popular

