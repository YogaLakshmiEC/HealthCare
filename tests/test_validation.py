from app.schemas.health_check import HealthCheckCreate
from app.schemas.patient import PatientCreate


def test_future_dob_validation():
    try:
        PatientCreate(
            full_name="Test User",
            date_of_birth="2999-01-01",
            email="test@example.com",
            glucose=100,
            haemoglobin=12,
            cholesterol=180,
        )
        assert False, "Expected validation error"
    except Exception as exc:
        assert "date_of_birth cannot be in the future" in str(exc)


def test_health_check_validation():
    try:
        HealthCheckCreate(glucose=10, haemoglobin=1, cholesterol=1)
        assert False, "Expected validation error"
    except Exception as exc:
        assert "glucose" in str(exc).lower()

