Quickstart

Prerequisites
- Python 3.10+
- Environment variables: `GEMINI_API_KEY`, `DATABASE_URL` (PostgreSQL)

Setup
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=... 
export DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/db
```

Run Streamlit App
```bash
streamlit run app.py
```

Run FastAPI Bridge
```bash
python api/fastapi_bridge.py
```

Example: Using `AdvancedAIChatHandler`
```python
from advanced_ai_chat import AdvancedAIChatHandler
ai = AdvancedAIChatHandler()
ai.initialize_chat(user_id=1)
print(ai.generate_response("I have trouble sleeping", user_id=1, health_data=[]))
```

Example: Adding Health Data via API
```bash
curl -X POST http://localhost:8000/api/health-data \
  -H 'Content-Type: application/json' \
  -d '{"date":"2025-09-16","sleep":7.5,"diet":7,"activity":6,"stress":4,"notes":"ok"}'
```

