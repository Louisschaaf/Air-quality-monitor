from pydantic import BaseModel
from typing import Optional


class Coordinates(BaseModel):
    latitude: float
    longitude: float


class LocationSummary(BaseModel):
    id: int
    name: str
    locality: Optional[str] = None
    country: Optional[str] = None
    coordinates: Optional[Coordinates] = None
    sensors_count: int = 0


class Measurement(BaseModel):
    datetime: str
    value: float
    unit: str
    parameter: str


class SensorInfo(BaseModel):
    id: int
    name: str
    parameter: str
    unit: str


class PipelineStats(BaseModel):
    total_records: int
    cleaned_records: int
    dropped_records: int
    parameters: list[str]
    date_range: dict[str, str]
    mean: dict[str, float]
    std: dict[str, float]
    min: dict[str, float]
    max: dict[str, float]
    percentiles: dict[str, dict[str, float]]
