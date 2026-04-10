"""
Metric analysis tools for the War Room system.
Provides aggregation, anomaly detection, and trend comparison.
"""

import statistics


def aggregate_metrics(metrics_data: list[dict], metric_name: str) -> dict:
    """Compute summary statistics for a given metric across the time series."""
    values = [row[metric_name] for row in metrics_data if metric_name in row]
    if not values:
        return {"error": f"Metric '{metric_name}' not found"}

    dates = [row["date"] for row in metrics_data if metric_name in row]
    return {
        "metric": metric_name,
        "days": len(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "min": round(min(values), 2),
        "max": round(max(values), 2),
        "std_dev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
        "latest_value": values[-1],
        "latest_date": dates[-1],
        "first_value": values[0],
        "first_date": dates[0],
        "absolute_change": round(values[-1] - values[0], 2),
        "percent_change": round(((values[-1] - values[0]) / values[0]) * 100, 2) if values[0] != 0 else 0,
    }


def detect_anomalies(metrics_data: list[dict], metric_name: str, threshold_std: float = 2.0) -> dict:
    """Flag dates where metric values exceed ±threshold standard deviations from the mean."""
    values = [row[metric_name] for row in metrics_data if metric_name in row]
    dates = [row["date"] for row in metrics_data if metric_name in row]
    if not values or len(values) < 3:
        return {"metric": metric_name, "anomalies": [], "message": "Not enough data"}

    mean = statistics.mean(values)
    std = statistics.stdev(values)
    if std == 0:
        return {"metric": metric_name, "anomalies": [], "message": "No variance in data"}

    anomalies = []
    for i, (date, val) in enumerate(zip(dates, values)):
        z_score = (val - mean) / std
        if abs(z_score) >= threshold_std:
            direction = "above" if z_score > 0 else "below"
            anomalies.append({
                "date": date,
                "value": val,
                "z_score": round(z_score, 2),
                "direction": direction,
                "deviation": f"{abs(round(z_score, 1))}σ {direction} mean",
            })

    return {
        "metric": metric_name,
        "mean": round(mean, 2),
        "std_dev": round(std, 2),
        "threshold": f"±{threshold_std}σ",
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
    }


def compare_trends(metrics_data: list[dict], metric_name: str, split_day: int = 7) -> dict:
    """Compare first-half vs. second-half of the time series to identify trend direction."""
    values = [row[metric_name] for row in metrics_data if metric_name in row]
    dates = [row["date"] for row in metrics_data if metric_name in row]
    if not values:
        return {"error": f"Metric '{metric_name}' not found"}

    first_half = values[:split_day]
    second_half = values[split_day:]
    if not first_half or not second_half:
        return {"error": "Not enough data to split"}

    first_avg = statistics.mean(first_half)
    second_avg = statistics.mean(second_half)
    change = second_avg - first_avg
    pct_change = (change / first_avg) * 100 if first_avg != 0 else 0

    if abs(pct_change) < 1:
        direction = "stable"
    elif pct_change > 0:
        direction = "increasing"
    else:
        direction = "decreasing"

    return {
        "metric": metric_name,
        "period_1": {"dates": f"{dates[0]} to {dates[split_day-1]}", "average": round(first_avg, 2)},
        "period_2": {"dates": f"{dates[split_day]} to {dates[-1]}", "average": round(second_avg, 2)},
        "change": round(change, 2),
        "percent_change": round(pct_change, 2),
        "direction": direction,
    }
