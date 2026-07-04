from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.api_router import router as api_router
from src.core.config import settings
from src.core.database import lifespan

app = FastAPI(lifespan=lifespan, title=settings.app_name)
origins = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.get("/")
async def root():
    return {"message": "Welcome to Async Email Sender API. Go to /docs for Swagger documentation."}
