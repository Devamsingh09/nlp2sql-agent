import re
from collections import Counter
from typing import Optional

class StatsStore:
    def __init__(self):
        self.total = 0
        self.keywords = Counter()
        self.slowest: Optional[dict] = None

    def add(self, question: str, sql: str, time_ms: float):
        self.total += 1
        tokens = re.findall(r"[a-zA-Z]{3,}", question.lower())
        self.keywords.update(tokens)

        if self.slowest is None or time_ms > self.slowest["time_ms"]:
            self.slowest = {"question": question, "sql": sql, "time_ms": time_ms}

    def snapshot(self):
        common = [{"keyword": k, "count": c} for k, c in self.keywords.most_common(10)]
        return {
            "total_queries": self.total,
            "common_keywords": common,
            "slowest_query": self.slowest,
        }

stats_store = StatsStore()
