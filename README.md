# Python FastAPI + Uvicorn Boilerplate

## Quick Start
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

## Swagger UI → http://localhost:8000/docs
## ReDoc    → http://localhost:8000/redoc

## Adding a New Route (Auto-Registration)
```python
# app/api/v1/routes/products.py
from fastapi import APIRouter
router = APIRouter(prefix="/products", tags=["Products"])

@router.get("")
async def list_products():
    return {"items": []}
```
**That's it.** The route appears in Swagger automatically.

## Micro-Frontend Support
Set `CORS_ORIGINS` to a comma-separated list of all MFE origins:
```
CORS_ORIGINS=http://localhost:3000,http://localhost:4000,http://localhost:4001
```

## Deploy
```bash
docker build -t fastapi-app .
docker run -p 8000:8000 --env-file .env fastapi-app
```
# python-boilerplate
