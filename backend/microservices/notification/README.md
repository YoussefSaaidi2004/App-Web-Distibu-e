# notification microservice

Python / FastAPI microservice, **no database**, with Swagger documentation generated automatically.
It exposes one endpoint for now; the notification logic is a TODO for students (see [TODO.md](TODO.md)).

## Run
```bash
cd chemin\vers\notification

# 1. Créer et activer l'environnement virtuel (une seule fois)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Installer les dépendances
python -m pip install -r requirements.txt

# 3. Lancer le microservice
python -m uvicorn app.main:app --reload --port 8084   # or: python -m app.main
```
- API: http://localhost:8084/api/notifications/hello
- Swagger UI: http://localhost:8084/swagger-ui
- Health: http://localhost:8084/health
- Info: http://localhost:8084/info
- OpenAPI JSON: http://localhost:8084/v3/api-docs
- ReDoc: http://localhost:8084/redoc

Port `8084` (candidat = 8088, job = 8082, meeting = 8083).

## Endpoint
| Method | Path | Response |
|---|---|---|
| GET | /api/notifications/hello | `200 {"message": "hello I'm microservice notification"}` |
| GET | /health | `200 {"status": "UP"}` |
| GET | /info | `200 {"name": "notification", "version": "1.0.0"}` |

## Tests
```bash
pip install -r requirements-dev.txt
pytest
```

## Structure
```
notification/
├── app/
│   ├── main.py                    FastAPI app + Swagger config
│   ├── schemas.py                 Pydantic models (validation + Swagger schemas)
│   └── routers/notification.py    /api/notifications routes (hello + TODO)
├── tests/test_hello.py
├── TODO.md                        work for students
├── requirements.txt / requirements-dev.txt
└── pytest.ini
```

## Eureka (service discovery)
The service registers itself as **NOTIFICATION** in the Eureka server during the FastAPI
`lifespan` startup event (`app/main.py`, library `py-eureka-client`) and unregisters at shutdown.

```bash
pip install -r requirements.txt
python -m app.main                  # instance 1 on 8084
PORT=8094 python -m app.main        # instance 2 on 8094 (PowerShell: $env:PORT=8094; python -m app.main)
```
Environment variables: `PORT` (default 8084), `EUREKA_SERVER` (default `http://localhost:8761/eureka`),
`EUREKA_ENABLED` (`false` to disable, used by the unit tests).
