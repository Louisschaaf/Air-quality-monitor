import httpx
from backend.config import settings

_HEADERS = {"X-API-Key": settings.openaq_api_key, "Accept": "application/json"}


async def _get(path: str, params: dict | None = None) -> dict:
    url = f"{settings.openaq_base_url}{path}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=_HEADERS, params=params)
        response.raise_for_status()
        return response.json()


async def fetch_locations(country_id: int | None, limit: int, page: int) -> dict:
    params: dict = {"limit": limit, "page": page}
    if country_id is not None:
        params["countries_id"] = country_id
    return await _get("/locations", params)


async def fetch_location(location_id: int) -> dict:
    return await _get(f"/locations/{location_id}")


async def fetch_sensors(location_id: int) -> dict:
    return await _get(f"/locations/{location_id}/sensors")


async def fetch_measurements(sensor_id: int, date_from: str, date_to: str, limit: int) -> dict:
    params = {
        "date_from": date_from,
        "date_to": date_to,
        "limit": limit,
    }
    return await _get(f"/sensors/{sensor_id}/measurements", params)


async def fetch_countries() -> dict:
    return await _get("/countries", {"limit": 200})
