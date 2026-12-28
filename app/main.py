from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.api.routes import router
from app.core.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0",
              description="Gold and FX financial intelligence terminal")
app.include_router(router, prefix=settings.api_prefix)
STATIC = Path(__file__).parent / "static"
app.mount("/assets", StaticFiles(directory=STATIC), name="assets")

@app.get("/health", tags=["system"])
async def health():
    return {"status":"ok","service":settings.app_name,"version":"0.1.0"}

@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(STATIC / "index.html")

@app.get("/sw.js", include_in_schema=False)
async def service_worker():
    return FileResponse(STATIC / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})
