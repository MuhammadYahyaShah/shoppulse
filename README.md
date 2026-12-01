# ShopPulse

POS Analytics, Dead-Stock Detection, and Category Demand Forecasting built with **FastAPI**, **PostgreSQL 16**, and **React + TypeScript + Recharts**, orchestrated with **Docker Compose**.

## Core Features
- Multi-Tenant Store Workspaces (X-Tenant-ID) with isolated POS datasets
- CSV and Excel POS Ingestion (.csv, .xlsx, .xls) plus one-click sample seeding (sample_pos_retail.csv)
- Retail KPIs and Dead-Stock Detection across configurable idle windows (14d, 30d, 45d, 60d)
- 30-Day and 90-Day Category Demand Forecasting with Ridge regression and confidence intervals
- Executive Brief and downloadable PDF export

## Architecture and Ports
- db: PostgreSQL 16 (5432)
- backend: FastAPI, SQLAlchemy, Pandas, Scikit-learn, ReportLab (8010 -> 8000)
- frontend: React, TypeScript, Vite, Tailwind CSS, Recharts (5175 -> 5173)

## Quick Start
1. Ensure backend/.env exists (copy from backend/.env.example if needed).
2. Run: docker-compose up -d
3. Dashboard: http://localhost:5175 | API Docs: http://localhost:8010/docs

## Running Backend Tests
Run: docker-compose exec backend python -m pytest -v