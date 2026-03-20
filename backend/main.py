from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.build import router as build_router
from .api.logs import router as logs_router

app = FastAPI(title="PySOBuilder", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(build_router)
app.include_router(logs_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
