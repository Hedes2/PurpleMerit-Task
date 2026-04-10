"""
Feedback analysis tools for the War Room system.
Provides sentiment distribution and top-issue extraction.
"""

import re
from collections import Counter


def analyze_sentiment(feedback_data: list[dict]) -> dict:
    """Compute sentiment distribution and extract representative quotes per category."""
    sentiments = [fb["sentiment"] for fb in feedback_data]
    counts = Counter(sentiments)
    total = len(feedback_data)

    result = {
        "total_feedback": total,
        "distribution": {},
        "by_sentiment": {},
    }

    for sentiment in ["positive", "neutral", "negative"]:
        count = counts.get(sentiment, 0)
        entries = [fb for fb in feedback_data if fb["sentiment"] == sentiment]
        result["distribution"][sentiment] = {
            "count": count,
            "percentage": round((count / total) * 100, 1) if total > 0 else 0,
        }
        result["by_sentiment"][sentiment] = {
            "sample_quotes": [fb["text"] for fb in entries[:3]],
            "sources": dict(Counter(fb["source"] for fb in entries)),
        }

    # Trend: compare sentiment in first half vs second half
    mid = total // 2
    first_half = feedback_data[:mid]
    second_half = feedback_data[mid:]
    first_neg = sum(1 for fb in first_half if fb["sentiment"] == "negative")
    second_neg = sum(1 for fb in second_half if fb["sentiment"] == "negative")
    result["sentiment_trend"] = {
        "first_half_negative_pct": round((first_neg / len(first_half)) * 100, 1) if first_half else 0,
        "second_half_negative_pct": round((second_neg / len(second_half)) * 100, 1) if second_half else 0,
        "trend": "improving" if second_neg < first_neg else ("worsening" if second_neg > first_neg else "stable"),
    }

    return result


def extract_top_issues(feedback_data: list[dict], top_n: int = 5) -> dict:
    """Extract top recurring issues from negative and neutral feedback using keyword grouping."""
    # Define issue categories and their keyword patterns
    issue_patterns = {
        "crashes": r"\bcrash(es|ed|ing)?\b",
        "slow_performance": r"\b(slow|lag|loading|spinner|latency|timeout|unusable)\b",
        "data_loss": r"\b(lost|loss|reset|missing)\b.*(data|settings|collection)",
        "confusing_ui": r"\b(confus|unclear|what|how do i|can.t find)\b",
        "api_errors": r"\b(error|500|fail|api|timeout)\b",
        "sync_issues": r"\b(sync|cross.device|devices)\b",
        "payment_issues": r"\b(payment|upgrade|billing|PM-402)\b",
    }

    issues = {}
    negative_neutral = [fb for fb in feedback_data if fb["sentiment"] in ("negative", "neutral")]

    for issue_name, pattern in issue_patterns.items():
        matching = [fb for fb in negative_neutral if re.search(pattern, fb["text"], re.IGNORECASE)]
        if matching:
            issues[issue_name] = {
                "count": len(matching),
                "sample_quotes": [fb["text"] for fb in matching[:2]],
                "affected_sources": list(set(fb["source"] for fb in matching)),
            }

    # Sort by count descending and take top_n
    sorted_issues = sorted(issues.items(), key=lambda x: x[1]["count"], reverse=True)[:top_n]

    return {
        "total_negative_neutral": len(negative_neutral),
        "top_issues": [{"issue": name, **data} for name, data in sorted_issues],
    }
