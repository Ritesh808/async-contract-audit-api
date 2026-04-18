from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="SAPL Audit API")

app.include_router(router, prefix="/api/v1")


@app.get("/")
def home():
    return {"message": "API Running"}