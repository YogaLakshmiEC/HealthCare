# Implementation Plan

## Goal
Build a single FastAPI backend, a MySQL database, and a Streamlit frontend for a patient health-records app with CRUD operations and a system-generated AI risk remark.

This will be a monolith by design:
- one backend service
- one database
- one frontend app

That keeps the code easy to explain in a demo and matches the scope of the assessment.

## File Structure

```text
/app
  /models
    patient.py
  /schemas
    patient.py
  /ml
    train_model.py
    predict.py
    model.pkl
  /routers
    patients.py
  database.py
  main.py
/frontend
  Home.py
  pages/
    1_Add_Patient.py
    2_View_Records.py
    3_Edit_Record.py
    4_Delete_Record.py
/tests
  test_patients_api.py
  test_validation.py
  test_ml.py
docker-compose.yml
.env.example
.gitignore
README.md
requirements.txt
```

## MySQL Schema

### Table: `patients`

| Column | Type | Constraints |
| --- | --- | --- |
| `id` | BIGINT | Primary key, auto increment |
| `full_name` | VARCHAR(255) | Not null |
| `date_of_birth` | DATE | Not null |
| `email` | VARCHAR(255) | Not null, unique |
| `glucose` | FLOAT | Not null |
| `haemoglobin` | FLOAT | Not null |
| `cholesterol` | FLOAT | Not null |
| `risk_category` | VARCHAR(20) | Not null |
| `remarks` | TEXT | Not null |
| `created_at` | DATETIME | Defaults to current timestamp |
| `updated_at` | DATETIME | Auto-updated on change |

Notes:
- `remarks` is system-generated only and never accepted from user input.
- The API will store both the model's category and a short human-readable explanation.

## ML Model I/O Shape

### Training input

Each row uses:
- `glucose` as float
- `haemoglobin` as float
- `cholesterol` as float

### Training target

`risk_category` with three labels:
- `Low`
- `Moderate`
- `High`

### Prediction function

Input:
```python
{
  "glucose": float,
  "haemoglobin": float,
  "cholesterol": float
}
```

Output:
```python
{
  "risk_category": "Low | Moderate | High",
  "remarks": "Short plain-English explanation"
}
```

## Build Order

1. Create the database layer, SQLAlchemy model, and Pydantic schemas.
2. Add the ML training script and in-process prediction module.
3. Implement the FastAPI CRUD routes and validation.
4. Verify the API with terminal calls before touching the frontend.
5. Build the Streamlit frontend with add, view/search, edit, and delete pages.
6. Add pytest coverage for API, validation, and ML prediction logic.
7. Write README, `.env.example`, `.gitignore`, and Docker Compose wiring.

## Key Design Decisions

- MySQL: fixed-schema patient records fit relational storage well.
- In-process ML: simpler to explain, easier to test, and avoids an extra deployable service.
- Streamlit: fastest way to build a clear demo UI with minimal framework overhead.
- Single backend service: reduces moving parts and keeps the assessment submission easy to reason about.


## API Endpoints

Base path: `/patients`

| Method | Path            | Description                                      | Request Body        | Response            |
|--------|-----------------|---------------------------------------------------|----------------------|----------------------|
| POST   | `/patients`     | Create a patient record, triggers ML prediction    | PatientCreate schema | PatientOut schema    |
| GET    | `/patients`     | List all patients (supports `?search=` and `?sort_by=`) | —              | List[PatientOut]     |
| GET    | `/patients/{id}`| Get a single patient by ID                         | —                    | PatientOut schema    |
| PUT    | `/patients/{id}`| Update a patient; re-runs ML prediction if any blood value changed | PatientUpdate schema | PatientOut schema |
| DELETE | `/patients/{id}`| Delete a patient record                            | —                    | 204 No Content       |

Notes:
- `PatientCreate` / `PatientUpdate` schemas accept `full_name`, `date_of_birth`, `email`, `glucose`, `haemoglobin`, `cholesterol` — never `remarks` or `risk_category` (system-generated only).
- `PatientOut` schema includes all fields plus `id`, `risk_category`, `remarks`, `created_at`, `updated_at`.
- Swagger UI auto-available at `/docs` for manual API testing.