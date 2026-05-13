from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from backend.routers import locations, measurements, analysis

app = FastAPI(
    title="Air Quality Monitor",
    description="Data science portfolio: OpenAQ pipeline → analysis → visualisation",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(locations.router, prefix="/api")
app.include_router(measurements.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")

FRONTEND = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    return FileResponse(FRONTEND / "index.html")
