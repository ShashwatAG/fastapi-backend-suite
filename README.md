# FastAPI Backend Projects

This repo brings together the FastAPI work I had in separate files and makes it easier to run and understand. It has two small APIs:

1. A patient management API with CRUD operations and BMI calculation.
2. An insurance premium category prediction API that uses a saved scikit-learn model.

I also kept a couple of small Pydantic examples in `examples/` for nested models and serialization.

## What I used

- Python and FastAPI for the APIs
- Pydantic v2 for request validation and computed fields
- JSON file storage for patient records
- Pandas to prepare the model input
- scikit-learn for the saved prediction pipeline
- Pytest and FastAPI TestClient for API tests
- Docker for running the API in a container

## Project structure

```text
app/
  main.py                 # FastAPI application
  routers/
    patients.py           # Patient endpoints
    insurance.py          # Insurance prediction endpoint
  schemas/
    patients.py           # Patient request/response models
    insurance.py          # Prediction input and response models
  services/
    patient_store.py      # JSON file read/write operations
    insurance_model.py   # Loads the saved model
artifacts/
  insurance_premium_model.pkl
  README.md
data/
  patients.example.json  # Synthetic example records
examples/pydantic/      # Nested models, validation, and serialization
tests/
```

## Run locally

Use Python 3.11 or newer.

### 1. Clone the repo

```bash
git clone https://github.com/YOUR-USERNAME/fastapi-backend-projects.git
cd fastapi-backend-projects
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The model file was saved with scikit-learn 1.6.1, so the project pins that version to avoid a pickle version mismatch.

### 4. Set environment variables

Copy `.env.example` to `.env`. The defaults work when you run the app from the repository root. The patient API creates `data/patients.json` on first run.

If you want to start with the sample records, copy `data/patients.example.json` to `data/patients.json`. The example records are synthetic. Runtime patient data is ignored by Git so it is not accidentally committed.

### 5. Start the API

```bash
uvicorn app.main:app --reload
```

Open the interactive API docs at <http://127.0.0.1:8000/docs>.

## Patient management API

The patient API stores records in a local JSON file. It does not use a database or authentication in this version.

| Method | Endpoint | What it does |
|---|---|---|
| `GET` | `/api/patients` | List patients |
| `POST` | `/api/patients` | Create a patient |
| `GET` | `/api/patients/{patient_id}` | Get one patient |
| `PATCH` | `/api/patients/{patient_id}` | Update patient details |
| `DELETE` | `/api/patients/{patient_id}` | Delete a patient |
| `GET` | `/api/patients/sort?sort_by=bmi&order=desc` | Sort by height, weight, or BMI |

### Create patient example

`POST /api/patients`

```json
{
  "id": "P006",
  "name": "Sample Patient",
  "city": "Noida",
  "age": 28,
  "gender": "female",
  "height": 1.65,
  "weight": 62.0
}
```

BMI and BMI category are calculated from height and weight. They are included in the response, not accepted as input fields.

## Insurance premium prediction API

`POST /api/insurance/predict`

Example request:

```json
{
  "age": 32,
  "weight": 80,
  "height": 1.75,
  "income": 12,
  "smoker": true,
  "city": "Mumbai",
  "occupation": "private_job"
}
```

The API derives BMI, age group, lifestyle risk, and city tier, then sends the feature columns expected by the saved model. The response contains `predicted_category` and `model_version`.

Allowed occupation values are `retired`, `freelancer`, `student`, `government_job`, `business_owner`, `unemployed`, and `private_job`.

The model artifact was supplied with the original files. Its training data and evaluation metrics were not supplied, so no accuracy claim is made. The lifestyle-risk field is a feature-engineering rule used by this example, not a medical assessment.

## Health check

`GET /health` returns application status and whether the model file exists. It does not load the model.

## Run tests

```bash
pytest -q
```

The prediction test uses a fake model to verify the API's feature mapping. It does not load the pickle file. To try actual predictions, run the API with the included model artifact and the pinned scikit-learn version.

## Run with Docker

```bash
docker compose up --build
```

The API is available at <http://127.0.0.1:8000/docs>. Patient records are stored in a Docker volume.

## A few things to keep in mind

- The patient API uses JSON file storage. It is useful for learning the request/response flow, but it is not a replacement for a database in a multi-user production system.
- The patient API does not include authentication or role-based access in this version.
- Do not put real patient information in the sample file or commit runtime data.
- Pickle files should only be loaded when you trust where they came from.
- This is a learning project, not a deployed or production-ready healthcare service.
