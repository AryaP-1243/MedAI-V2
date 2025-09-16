MedAssist Documentation

This documentation covers public APIs, classes, functions, components, and how to use them with examples.

Contents
- Quickstart
- Architecture overview
- Module reference
- API (FastAPI) reference

Quickstart
1) Install dependencies and set environment variables (see project README)
2) Run the Streamlit app: `streamlit run app.py`
3) Optionally run the FastAPI bridge: `python api/fastapi_bridge.py`

Key Environment Variables
- GEMINI_API_KEY: Required for `AdvancedAIChatHandler`
- DATABASE_URL: Required for database-backed modules (SQLAlchemy)

Module Reference
- See `reference/` for detailed docs:
  - `advanced_ai_chat.md`
  - `enhanced_medical_system.md`
  - `database_manager.md`
  - `db_health_data.md`
  - `db_auth.md`
  - `health_data.md`
  - `chat_handler.md`
  - `ui_components.md`

API Reference
- See `api/fastapi_bridge.md` for REST endpoints and examples.

