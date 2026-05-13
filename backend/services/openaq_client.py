import httpx
from backend.config import settings

_HEADERS = {"X-API-Key": settings.openaq_api_key, "Accept": "application/json"}
_MAX_LIMIT = 1000  # OpenAQ v3 hard cap on all paginated endpoints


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


def _format_date(date_str: str) -> str:
    """Extract date portion (YYYY-MM-DD) from datetime string."""
    return date_str.split("T")[0] if "T" in date_str else date_str


async def fetch_measurements(sensor_id: int, date_from: str, date_to: str, limit: int) -> dict:
    params = {
        "date_from": _format_date(date_from),
        "date_to": _format_date(date_to),
        "limit": min(limit, _MAX_LIMIT),
    }
    return await _get(f"/sensors/{sensor_id}/measurements", params)


async def fetch_hours(sensor_id: int, date_from: str, date_to: str, limit: int) -> dict:
    params = {
        "date_from": _format_date(date_from),
        "date_to": _format_date(date_to),
        "limit": min(limit, _MAX_LIMIT),
    }
    return await _get(f"/sensors/{sensor_id}/hours", params)


async def fetch_days(sensor_id: int, date_from: str, date_to: str, limit: int) -> dict:
    params = {
        "date_from": _format_date(date_from),
        "date_to": _format_date(date_to),
        "limit": min(limit, _MAX_LIMIT),
    }
    return await _get(f"/sensors/{sensor_id}/days", params)


async def fetch_hours_dayofweek(sensor_id: int, date_from: str, date_to: str) -> dict:
    params = {
        "date_from": _format_date(date_from),
        "date_to": _format_date(date_to),
    }
    return await _get(f"/sensors/{sensor_id}/hours/dayofweek", params)


async def fetch_hours_hourofday(sensor_id: int, date_from: str, date_to: str) -> dict:
    params = {
        "date_from": _format_date(date_from),
        "date_to": _format_date(date_to),
    }
    return await _get(f"/sensors/{sensor_id}/hours/hourofday", params)


async def fetch_countries() -> dict:
    return await _get("/countries", {"limit": 200})
