# ShopPulse

POS Analytics, Dead-Stock Detection, and Category Demand Forecasting built with **FastAPI**, **PostgreSQL**, and **React + Vite + Recharts**, orchestrated with **Docker Compose**.

## Architecture & Ports
- **db**: PostgreSQL 16 (5432)
- **backend**: FastAPI, SQLAlchemy, pandas, scikit-learn, reportlab (8010 -> 8000)
- **frontend**: React, TypeScript, Vite, Recharts (5175 -> 5173)

## Run
```powershell
docker-compose up -d
docker-compose exec backend python -m pytest -v
```n