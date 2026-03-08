"""
models.py
Data structure definition.
"""
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class ContentRecord:
    """
    Content record model.
    """
    username: str
    publish_time: str
    content: str
    interactions: int     # generic interaction count
    reply_count: int      # comment/reply count
    url: str
    type: str             # "post" or "comment"

    def to_dict(self):
        return asdict(self)

