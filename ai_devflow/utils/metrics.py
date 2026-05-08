"""Token 使用统计"""

import time
from typing import Dict
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class TokenMetrics:
    """Token 使用统计"""

    # 每日统计
    daily_usage: Dict[str, int] = field(default_factory=lambda: {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "requests_count": 0,
    })

    # 历史记录
    history: list = field(default_factory=list)

    def record(self, prompt_tokens: int, completion_tokens: int):
        """记录一次 Token 使用"""
        total = prompt_tokens + completion_tokens

        self.daily_usage["prompt_tokens"] += prompt_tokens
        self.daily_usage["completion_tokens"] += completion_tokens
        self.daily_usage["total_tokens"] += total
        self.daily_usage["requests_count"] += 1

        self.history.append({
            "timestamp": time.time(),
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total,
        })

    @property
    def today_tokens(self) -> int:
        """今日 Token 消耗"""
        return self.daily_usage["total_tokens"]

    @property
    def requests_count(self) -> int:
        """请求次数"""
        return self.daily_usage["requests_count"]

    @property
    def avg_tokens_per_request(self) -> float:
        """平均每次请求的 Token 数"""
        if self.daily_usage["requests_count"] == 0:
            return 0
        return self.daily_usage["total_tokens"] / self.daily_usage["requests_count"]

    def get_summary(self) -> Dict:
        """获取统计摘要"""
        return {
            "today_tokens": self.today_tokens,
            "requests_count": self.requests_count,
            "avg_tokens_per_request": round(self.avg_tokens_per_request, 2),
            "prompt_tokens": self.daily_usage["prompt_tokens"],
            "completion_tokens": self.daily_usage["completion_tokens"],
        }

    def reset(self):
        """重置统计"""
        self.daily_usage = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "requests_count": 0,
        }
        self.history = []