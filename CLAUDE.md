# CLAUDE.md

AI 투자 리포트 웹앱. FastAPI + async SQLAlchemy + PostgreSQL 백엔드(`backend/`), React + Vite 프론트(`frontend/`), LangGraph 리포트 파이프라인(`backend/app/services/graph/`).

## 명령

- DB: `docker compose up -d db`
- 백엔드: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`, 테스트 `pytest`
- 프론트: `cd frontend && npm install && npm run lint && npm run build`

## 금지

- `.env`와 비밀값(API 키, DB 비밀번호, JWT secret)을 읽거나 출력하거나 커밋하지 않는다.
