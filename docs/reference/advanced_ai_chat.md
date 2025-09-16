AdvancedAIChatHandler

Sophisticated AI medical assistant using Gemini. Requires `GEMINI_API_KEY`.

Class: AdvancedAIChatHandler()
- __init__()
  - Initializes DatabaseManager, configures Gemini with `GEMINI_API_KEY`, sets system prompt, creates model

Methods
- initialize_chat(user_id: int)
  - Creates a personalized welcome message if no history exists
  - Example
    ```python
    ai = AdvancedAIChatHandler()
    ai.initialize_chat(user_id=1)
    ```

- get_messages(user_id: int) -> List[Dict]
  - Returns chat history for a user

- add_message(user_id: int, role: str, content: str, alert_triggered: bool=False)
  - Adds a message to chat history

- add_proactive_message(user_id: int, alert: Dict)
  - Generates proactive AI message based on trend alert

- generate_response(user_input: str, user_id: int, health_data: Optional[List[Dict]]=None) -> str
  - Generates an AI response with health data and conversation context
  - Example
    ```python
    response = ai.generate_response("I have headaches at night", user_id=1, health_data=[])
    ```

- clear_chat(user_id: int)
  - Clears chat and re-initializes welcome message

- get_chat_analytics(user_id: int) -> Dict[str, Any]
  - Returns counts and averages about the conversation

Notes
- Health data keys expected in DB path are `sleep`, `diet`, `activity`, `stress`.
- Ensure `DATABASE_URL` and database tables are set via `DatabaseManager` when used together.

