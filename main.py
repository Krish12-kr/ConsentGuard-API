from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base, SessionLocal
from app.models import Purpose
from app.routes import router

DEFAULT_PURPOSES = [
    {"code": "account_verification", "description": "Identity verification and fraud prevention during onboarding.", "legal_basis": "contractual_necessity"},
    {"code": "analytics", "description": "Aggregated product usage analytics and performance monitoring.", "legal_basis": "explicit_consent"},
    {"code": "marketing", "description": "Personalized promotional emails and product announcements.", "legal_basis": "explicit_consent"},
]


def seed_purposes(db):
    for item in DEFAULT_PURPOSES:
        if not db.query(Purpose).filter(Purpose.code == item["code"]).first():
            db.add(Purpose(**item))
    db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_purposes(db)
    finally:
        db.close()
    yield


app = FastAPI(title="ConsentGuard API", description="Purpose-scoped consent lifecycle and compliance audit service.", version="1.0.0", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
