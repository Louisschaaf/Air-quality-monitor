from fastapi import APIRouter, Query
from backend.services import openaq_client, pipeline
from backend.schemas.models import Measurement, PipelineStats

router = APIRouter(prefix="/measurements", tags=["measurements"])


@router.get("/{sensor_id}/raw", response_model=list[Measurement])
async def get_raw_measurements(
    sensor_id: int,
    date_from: str = Query(..., description="ISO-8601 datetime, e.g. 2024-01-01T00:00:00Z"),
    date_to: str = Query(..., description="ISO-8601 datetime, e.g. 2024-01-31T23:59:59Z"),
    limit: int = Query(1000, ge=1, le=5000),
):
    loc_data = await openaq_client.fetch_measurements(sensor_id, date_from, date_to, limit)
    sensor_meta = loc_data.get("meta", {})
    results = loc_data.get("results", [])
    parameter = sensor_meta.get("parameter", "unknown")
    unit = sensor_meta.get("unit", "")
    df = pipeline.ingest(results, parameter, unit)
    if df.empty:
        return []
    return [
        Measurement(
            datetime=str(row["datetime"]),
            value=row["value"],
            unit=row["unit"],
            parameter=row["parameter"],
        )
        for _, row in df.iterrows()
    ]


@router.get("/{sensor_id}/pipeline", response_model=PipelineStats)
async def get_pipeline_stats(
    sensor_id: int,
    date_from: str = Query(...),
    date_to: str = Query(...),
    limit: int = Query(1000, ge=1, le=5000),
):
    """Run the full pipeline and return data-quality + descriptive statistics."""
    data = await openaq_client.fetch_measurements(sensor_id, date_from, date_to, limit)
    results = data.get("results", [])

    sensor_info = data.get("results", [{}])
    parameter = "unknown"
    unit = ""
    if results:
        try:
            parameter = results[0]["parameter"]["name"]
            unit = results[0]["parameter"]["units"]
        except (KeyError, TypeError):
            pass

    _, stats = pipeline.run_pipeline(results, parameter, unit)
    return stats
