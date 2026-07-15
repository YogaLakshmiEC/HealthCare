# Medical Intelligence Healthcare Dashboard

A modern, professional healthcare application for managing patient health records with AI/ML-powered risk assessment and health predictions.

## 🎯 Features

### Health Check Management
- **New Patient Registration**: Comprehensive form with:
  - Patient demographics (name, DOB, email, gender, blood group)
  - Health parameters (glucose, hemoglobin, cholesterol)
  - Automatic risk category calculation
  - AI-generated health remarks

- **Existing Patient Follow-up**: 
  - Quick health check-in for existing patients
  - Previous vs. current health comparison dashboard
  - Trend analysis with visual indicators
  - AI-generated summary of health changes

### Patient History Management
- **Searchable Patient Table** with:
  - Real-time search by name/email
  - Pagination (10 patients per page)
  - Sort and filter capabilities
  - Color-coded health status badges

- **CRUD Operations**:
  - Edit patient information
  - Delete patient with confirmation (requires name verification)
  - Automatic cascading deletion of health records

### User Interface
- **Modern Design**:
  - Glassmorphic UI with frosted glass effect
  - Soft Blue, Emerald Green, White color palette
  - Smooth animations with Framer Motion
  - Fully responsive (Desktop/Tablet/Mobile)

- **User Experience**:
  - Real-time form validation
  - Loading states and spinners
  - Toast notifications for all actions
  - Error messages with helpful guidance
  - Empty states with clear CTAs

## 🏗️ Architecture

```
├── Backend (FastAPI)
│   ├── /api/patients - Patient CRUD endpoints
│   ├── /api/health-checks - Health check endpoints
│   └── ML prediction service
│
├── Frontend (React 19 + TypeScript)
│   ├── Health Check page (New/Existing patient toggle)
│   ├── Patient History page (CRUD + Search)
│   └── Modern UI components with animations
│
├── Database (MySQL)
│   ├── patients table
│   └── health_checks table (with cascade delete)
│
└── ML Service (FastAPI + scikit-learn)
    └── Risk prediction model
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- MySQL 8.0+

### Option 1: Docker (Recommended)
```bash
docker-compose up --build
# Access:
# Frontend: http://localhost:5173
# Backend: http://localhost:8000/docs
# ML Service: http://localhost:8001/docs
```

### Option 2: Manual Setup

**1. Backend Setup**
```bash
# Install dependencies
pip install -r requirements.txt

# Terminal 1: ML Service
python -m uvicorn ml_service.main:app --host 0.0.0.0 --port 8001

# Terminal 2: Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**2. Frontend Setup**
```bash
cd frontend
npm install
npm run dev

# Opens at http://localhost:5173
```

## 📋 API Endpoints

### Patients
- `GET /api/patients` - List all patients (search, sort, filter)
- `GET /api/patients/{id}` - Get single patient with latest health data
- `POST /api/patients` - Create new patient with initial health check
- `PUT /api/patients/{id}` - Update patient info & create new health check
- `DELETE /api/patients/{id}` - Delete patient (cascades to health checks)
- `GET /api/patients/by-email/{email}` - Get patient by email

### Health Checks
- `GET /api/health-checks` - List all health checks (searchable)
- `PUT /api/health-checks/{id}` - Update health check
- `DELETE /api/health-checks/{id}` - Delete health check
- `POST /api/patients/{email}/health-checks` - Add follow-up health check

## 📊 Database Schema

### `patients`
```sql
- id: INTEGER (Primary Key, Auto-increment)
- full_name: VARCHAR(255)
- date_of_birth: DATE
- email: VARCHAR(255) (Unique, Indexed)
- created_at: DATETIME
```

### `health_checks`
```sql
- id: INTEGER (Primary Key, Auto-increment)
- patient_id: INTEGER (FK → patients.id, CASCADE DELETE)
- glucose: FLOAT
- haemoglobin: FLOAT
- cholesterol: FLOAT
- risk_category: VARCHAR(20)
- remarks: TEXT (AI-generated)
- checked_at: DATETIME
```

## 🎨 Technology Stack

**Backend**
- FastAPI (async Python framework)
- SQLAlchemy (ORM)
- MySQL (Database)
- scikit-learn (ML model)
- Pydantic (Validation)
- CORS middleware

**Frontend**
- React 19 (UI library)
- TypeScript (Type safety)
- Vite (Build tool)
- Tailwind CSS (Styling)
- Framer Motion (Animations)
- Lucide React (Icons)
- Axios (HTTP client)

## 🔒 Data Validation

- **Email**: Valid format, unique per patient
- **Date of Birth**: Cannot be future date
- **Health Parameters**: 
  - Glucose: 50-400 mg/dL
  - Hemoglobin: 3-20 g/dL
  - Cholesterol: 100-400 mg/dL
- **Required Fields**: All fields must be filled before submission

## ⚙️ Configuration

Create `.env` file:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=root
DB_NAME=healthcare_db
ML_API_URL=http://localhost:8001
```

For Docker, use default values in `docker-compose.yml`.

## 📦 Project Structure

```
healthcare/
├── app/
│   ├── models/
│   │   ├── patient.py
│   │   └── health_check.py
│   ├── schemas/
│   │   ├── patient.py
│   │   └── health_check.py
│   ├── routers/
│   │   ├── patients.py
│   │   └── health_checks.py
│   ├── ml/
│   │   ├── train_model.py
│   │   └── predict.py
│   ├── database.py
│   ├── main.py
│   └── services.py
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── HealthCheckPage.jsx
│   │   │   └── HistoryPage.jsx
│   │   ├── api.js
│   │   ├── App.jsx
│   │   └── styles.css
│   ├── vite.config.js
│   └── package.json
│
├── ml_service/
│   ├── main.py
│   └── model.pkl
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🧪 Testing

```bash
pytest tests/
```

## 📝 Notes

- Patient deletion is permanent and cascades to all health records
- Health scores are calculated based on latest health check parameters
- ML model predictions are cached during the request lifecycle
- CORS is enabled for frontend development on localhost:5173

## 🎓 Key Learning Outcomes

This project demonstrates:
- Full-stack web application development
- REST API design and implementation
- React modern patterns (hooks, state management)
- Database design with relationships and constraints
- ML model integration in production systems
- Responsive UI/UX design
- Error handling and validation
- Docker containerization
- Type safety with TypeScript

---

**Built for**: Junior AI/ML Developer Position Assessment
**Status**: Production Ready
**Last Updated**: 2026-07-11

