from fastapi import FastAPI

from app.routers import notes_router, patients_router

app = FastAPI(
    title="Healthcare API",
    description="API for managing patient medical records",
    version="1.0.0",
)

app.include_router(patients_router)
app.include_router(notes_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
