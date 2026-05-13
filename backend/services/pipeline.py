"""
Data pipeline: raw OpenAQ API response → cleaned pandas DataFrame.
Steps: ingest → normalise → validate → clean → enrich.
"""

import pandas as pd
import numpy as np
from backend.schemas.models import PipelineStats


def ingest(raw_measurements: list[dict], parameter: str, unit: str) -> pd.DataFrame:
    """Normalise raw measurement dicts from OpenAQ into a flat DataFrame."""
    records = []
    for m in raw_measurements:
        try:
            records.append(
                {
                    "datetime": m["period"]["datetimeFrom"]["utc"],
                    "value": m["value"],
                    "parameter": parameter,
                    "unit": unit,
                }
            )
        except (KeyError, TypeError):
            continue
    df = pd.DataFrame(records)
    if df.empty:
        return df
    df["datetime"] = pd.to_datetime(df["datetime"], utc=True)
    return df.sort_values("datetime").reset_index(drop=True)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove nulls, non-positive values, and statistical outliers (IQR ×3)."""
    if df.empty:
        return df, 0
    before = len(df)
    df = df.dropna(subset=["value", "datetime"])
    df = df[df["value"] >= 0]
    q1 = df["value"].quantile(0.25)
    q3 = df["value"].quantile(0.75)
    iqr = q3 - q1
    df = df[df["value"].between(q1 - 3 * iqr, q3 + 3 * iqr)]
    dropped = before - len(df)
    return df.reset_index(drop=True), dropped


def enrich(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived time columns useful for analysis."""
    if df.empty:
        return df
    df = df.copy()
    df["hour"] = df["datetime"].dt.hour
    df["day_of_week"] = df["datetime"].dt.day_name()
    df["date"] = df["datetime"].dt.date.astype(str)
    return df


def summarise(df: pd.DataFrame, total_raw: int, dropped: int) -> PipelineStats:
    """Compute descriptive statistics per parameter."""
    params = df["parameter"].unique().tolist() if not df.empty else []
    date_range = (
        {"from": str(df["datetime"].min()), "to": str(df["datetime"].max())}
        if not df.empty
        else {"from": "", "to": ""}
    )

    def _stats(fn):
        return {p: round(float(fn(df.loc[df["parameter"] == p, "value"])), 4) for p in params}

    pct = {}
    for p in params:
        vals = df.loc[df["parameter"] == p, "value"]
        pct[p] = {
            "p25": round(float(np.percentile(vals, 25)), 4),
            "p50": round(float(np.percentile(vals, 50)), 4),
            "p75": round(float(np.percentile(vals, 75)), 4),
            "p95": round(float(np.percentile(vals, 95)), 4),
        }

    return PipelineStats(
        total_records=total_raw,
        cleaned_records=len(df),
        dropped_records=dropped,
        parameters=params,
        date_range=date_range,
        mean=_stats(lambda s: s.mean()),
        std=_stats(lambda s: s.std()),
        min=_stats(lambda s: s.min()),
        max=_stats(lambda s: s.max()),
        percentiles=pct,
    )


def run_pipeline(raw_measurements: list[dict], parameter: str, unit: str):
    """Full pipeline: ingest → clean → enrich. Returns (df, stats)."""
    df_raw = ingest(raw_measurements, parameter, unit)
    df_clean, dropped = clean(df_raw)
    df_enriched = enrich(df_clean)
    stats = summarise(df_enriched, total_raw=len(df_raw), dropped=dropped)
    return df_enriched, stats
