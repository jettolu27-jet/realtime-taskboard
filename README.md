# ⚡ Real-time Task Board (FastAPI + WebSockets)

Create/update tasks via REST, broadcast updates to all clients over WebSockets. Includes tiny HTML frontend, tests, Dockerfile, and CI.

## Quickstart
```bash
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --host 0.0.0.0 --port 9001
# then open http://localhost:9001/static/index.html
```
