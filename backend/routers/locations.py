from fastapi import APIRouter, Query
from backend.services import openaq_client
from backend.schemas.models import LocationSummary, SensorInfo

router = APIRouter(prefix="/locations", tags=["locations"])


@router.get("", response_model=list[LocationSummary])
async def list_locations(
    country_id: int | None = Query(None, description="OpenAQ numeric country ID"),
    limit: int = Query(50, ge=1, le=200),
    page: int = Query(1, ge=1),
):
    data = await openaq_client.fetch_locations(country_id, limit, page)
    results = []
    for loc in data.get("results", []):
        coords = loc.get("coordinates")
        results.append(
            LocationSummary(
                id=loc["id"],
                name=loc.get("name", "Unknown"),
                locality=loc.get("locality"),
                country=loc.get("country", {}).get("code"),
                coordinates=(
                    {"latitude": coords["latitude"], "longitude": coords["longitude"]}
                    if coords
                    else None
                ),
                sensors_count=len(loc.get("sensors", [])),
            )
        )
    return results


@router.get("/{location_id}/sensors", response_model=list[SensorInfo])
async def get_sensors(location_id: int):
    data = await openaq_client.fetch_sensors(location_id)
    return [
        SensorInfo(
            id=s["id"],
            name=s.get("name", ""),
            parameter=s.get("parameter", {}).get("name", ""),
            unit=s.get("parameter", {}).get("units", ""),
        )
        for s in data.get("results", [])
    ]


@router.get("/countries")
async def list_countries():
    data = await openaq_client.fetch_countries()
    return [
        {"id": c.get("id"), "code": c.get("code"), "name": c.get("name")}
        for c in data.get("results", [])
    ]
