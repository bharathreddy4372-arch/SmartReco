from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api import api_router
from app.db.base import Base
from app.db.session import engine
import app.models  # noqa: F401

app = FastAPI(title="SmartReco AI")
app.include_router(api_router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
async def on_startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "SmartReco AI backend is running."}
