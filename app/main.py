import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.database import Base, engine
from app.models.health_check import HealthCheck
from app.models.patient import Patient
from app.routers.health_checks import router as health_checks_router
from app.routers.patients import router as patients_router

app = FastAPI(title="Health Prediction API", version="2.0.0")

frontend_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _migrate_legacy_schema():
    inspector = inspect(engine)
    if not inspector.has_table("patients"):
        return

    columns = {column["name"] for column in inspector.get_columns("patients")}
    legacy_columns = {"glucose", "haemoglobin", "cholesterol", "risk_category", "remarks"}
    if not legacy_columns.intersection(columns):
        return

    with engine.begin() as conn:
        Base.metadata.create_all(bind=conn, tables=[Patient.__table__, HealthCheck.__table__])
        legacy_rows = conn.execute(
            text(
                "SELECT id, full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, risk_category, remarks "
                "FROM patients ORDER BY id"
            )
        ).mappings().all()

        for row in legacy_rows:
            exists = conn.execute(
                text("SELECT id FROM patients WHERE email = :email"),
                {"email": row["email"]},
            ).fetchone()
            if exists:
                continue

            conn.execute(
                text(
                    "INSERT INTO patients (id, full_name, date_of_birth, email, created_at) "
                    "VALUES (:id, :full_name, :date_of_birth, :email, NOW())"
                ),
                {
                    "id": row["id"],
                    "full_name": row["full_name"],
                    "date_of_birth": row["date_of_birth"],
                    "email": row["email"],
                },
            )
            conn.execute(
                text(
                    "INSERT INTO health_checks (patient_id, glucose, haemoglobin, cholesterol, risk_category, remarks, checked_at) "
                    "VALUES (:patient_id, :glucose, :haemoglobin, :cholesterol, :risk_category, :remarks, NOW())"
                ),
                {
                    "patient_id": row["id"],
                    "glucose": row["glucose"],
                    "haemoglobin": row["haemoglobin"],
                    "cholesterol": row["cholesterol"],
                    "risk_category": row["risk_category"],
                    "remarks": row["remarks"],
                },
            )

        for column in ("glucose", "haemoglobin", "cholesterol", "risk_category", "remarks", "updated_at"):
            if column in columns:
                conn.execute(text(f"ALTER TABLE patients DROP COLUMN {column}"))


@app.on_event("startup")
def startup_event():
    if os.getenv("SKIP_DB_INIT") != "1":
        Base.metadata.create_all(bind=engine)
        _migrate_legacy_schema()
        _run_custom_migrations()

def _run_custom_migrations():
    inspector = inspect(engine)
    with engine.begin() as conn:
        # Migrate patients table
        if inspector.has_table("patients"):
            patient_columns = {column["name"] for column in inspector.get_columns("patients")}
            if "gender" not in patient_columns:
                conn.execute(text("ALTER TABLE patients ADD COLUMN gender VARCHAR(50) DEFAULT 'Male'"))
            if "pregnant" not in patient_columns:
                conn.execute(text("ALTER TABLE patients ADD COLUMN pregnant VARCHAR(10) DEFAULT 'No'"))
                
        # Migrate health_checks table
        if inspector.has_table("health_checks"):
            hc_columns = {column["name"] for column in inspector.get_columns("health_checks")}
            if "pregnant" not in hc_columns:
                conn.execute(text("ALTER TABLE health_checks ADD COLUMN pregnant VARCHAR(10) DEFAULT 'No'"))
            if "glucose_type" not in hc_columns:
                conn.execute(text("ALTER TABLE health_checks ADD COLUMN glucose_type VARCHAR(50) DEFAULT 'Random'"))
            
            # Increase risk_category length to accommodate new ML labels
            conn.execute(text("ALTER TABLE health_checks MODIFY COLUMN risk_category VARCHAR(100) NOT NULL"))


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(patients_router)
app.include_router(health_checks_router)
