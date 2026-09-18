from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.upload import router

app = FastAPI(
    title="ForgeVision API",
    description="Evidence-driven document authenticity and fraud-risk assessment system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "ForgeVision Document Authenticity API is running",
        "tagline": "Evidence-driven document authenticity analysis",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ForgeVision API",
        "version": "1.0.0",
    }
