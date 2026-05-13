from fastapi import APIRouter, Query
from backend.services import openaq_client, pipeline, analysis

router = APIRouter(prefix="/analysis", tags=["analysis"])


async def _build_df(sensor_id: int, date_from: str, date_to: str, limit: int):
    data = await openaq_client.fetch_measurements(sensor_id, date_from, date_to, limit)
    results = data.get("results", [])
    parameter, unit = "unknown", ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass
    df, _ = pipeline.run_pipeline(results, parameter, unit)
    return df


async def _build_df_from_hours(sensor_id: int, date_from: str, date_to: str, limit: int):
    data = await openaq_client.fetch_hours(sensor_id, date_from, date_to, limit)
    results = data.get("results", [])
    parameter, unit = "unknown", ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass
    df, _ = pipeline.run_pipeline(results, parameter, unit)
    return df


async def _build_df_from_days(sensor_id: int, date_from: str, date_to: str, limit: int):
    data = await openaq_client.fetch_days(sensor_id, date_from, date_to, limit)
    results = data.get("results", [])
    parameter, unit = "unknown", ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass
    df, _ = pipeline.run_pipeline(results, parameter, unit)
    return df


async def _build_df_from_hours_dayofweek(sensor_id: int, date_from: str, date_to: str):
    data = await openaq_client.fetch_hours_dayofweek(sensor_id, date_from, date_to)
    results = data.get("results", [])
    parameter, unit = "unknown", ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass
    df, _ = pipeline.run_pipeline(results, parameter, unit)
    return df


async def _build_df_from_hours_hourofday(sensor_id: int, date_from: str, date_to: str):
    data = await openaq_client.fetch_hours_hourofday(sensor_id, date_from, date_to)
    results = data.get("results", [])
    parameter, unit = "unknown", ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass
    df, _ = pipeline.run_pipeline(results, parameter, unit)
    return df


@router.get("/{sensor_id}/hourly")
async def hourly_profile(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    limit: int = Query(1000, ge=1, le=5000),
):
    df = await _build_df_from_hours_hourofday(sensor_id, date_from, date_to)
    return analysis.hourly_profile(df)


@router.get("/{sensor_id}/daily")
async def daily_trend(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    limit: int = Query(1000, ge=1, le=5000),
):
    df = await _build_df_from_days(sensor_id, date_from, date_to, limit)
    return analysis.daily_trend(df)


@router.get("/{sensor_id}/anomalies")
async def anomalies(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    z_threshold: float = Query(2.5, ge=1.0, le=5.0),
    limit: int = Query(1000, ge=1, le=5000),
):
    df = await _build_df_from_days(sensor_id, date_from, date_to, limit)
    return analysis.anomaly_detection(df, z_threshold)


@router.get("/{sensor_id}/weekday")
async def weekday_breakdown(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    limit: int = Query(1000, ge=1, le=5000),
):
    df = await _build_df_from_hours_dayofweek(sensor_id, date_from, date_to)
    return analysis.weekday_breakdown(df)


@router.get("/{sensor_id}/correlation")
async def correlation(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    limit: int = Query(1000, ge=1, le=5000),
):
    df = await _build_df_from_days(sensor_id, date_from, date_to, limit)
    return analysis.correlation_matrix(df)
