"""
Statistical analysis on a cleaned DataFrame produced by pipeline.py.
"""

import pandas as pd
import numpy as np
from scipy import stats as scipy_stats


def hourly_profile(df: pd.DataFrame) -> list[dict]:
    """Mean value by hour-of-day, useful for diurnal pattern charts."""
    if df.empty:
        return []
    grouped = df.groupby(["parameter", "hour"])["value"].mean().reset_index()
    grouped["value"] = grouped["value"].round(4)
    return grouped.rename(columns={"value": "mean"}).to_dict(orient="records")


def daily_trend(df: pd.DataFrame) -> list[dict]:
    """Daily mean + rolling 7-day mean per parameter."""
    if df.empty:
        return []
    result = []
    for param, group in df.groupby("parameter"):
        daily = group.groupby("date")["value"].mean().reset_index()
        daily = daily.sort_values("date")
        daily["rolling_7d"] = daily["value"].rolling(7, min_periods=1).mean()
        daily["parameter"] = param
        daily["value"] = daily["value"].round(4)
        daily["rolling_7d"] = daily["rolling_7d"].round(4)
        result.extend(daily.to_dict(orient="records"))
    return result


def correlation_matrix(df: pd.DataFrame) -> dict:
    """Pearson correlation between all numeric parameters (aligned by hour)."""
    if df.empty or df["parameter"].nunique() < 2:
        return {}
    pivot = (
        df.groupby(["date", "hour", "parameter"])["value"]
        .mean()
        .unstack("parameter")
        .reset_index(drop=True)
    )
    corr = pivot.corr().round(4)
    return corr.where(pd.notna(corr), other=None).to_dict()


def anomaly_detection(df: pd.DataFrame, z_threshold: float = 2.5) -> list[dict]:
    """Flag readings where |z-score| > threshold as anomalies."""
    if df.empty:
        return []
    result = []
    for param, group in df.groupby("parameter"):
        z = np.abs(scipy_stats.zscore(group["value"].values))
        anomalies = group[z > z_threshold].copy()
        anomalies["z_score"] = z[z > z_threshold].round(4)
        anomalies["parameter"] = param
        result.extend(
            anomalies[["datetime", "value", "unit", "parameter", "z_score"]]
            .assign(datetime=lambda x: x["datetime"].astype(str))
            .to_dict(orient="records")
        )
    return result


def weekday_breakdown(df: pd.DataFrame) -> list[dict]:
    """Mean value by parameter and day-of-week (Mon–Sun order)."""
    if df.empty:
        return []
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    grouped = df.groupby(["parameter", "day_of_week"])["value"].mean().reset_index()
    grouped["day_of_week"] = pd.Categorical(grouped["day_of_week"], categories=order, ordered=True)
    grouped = grouped.sort_values(["parameter", "day_of_week"])
    grouped["value"] = grouped["value"].round(4)
    return grouped.rename(columns={"value": "mean"}).to_dict(orient="records")
