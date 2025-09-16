ChatHandler (Session-backed)

Simplified chat logic using Streamlit session state. No external LLM calls.

Class: ChatHandler()
- get_messages() -> List[Dict]
- add_message(role: str, content: str, alert_triggered: bool=False) -> None
- add_proactive_message(alert: Dict[str, Any]) -> None
- generate_response(user_input: str, health_data: List[Dict]=None) -> str
- clear_chat() -> None

Topic-specific Responders
- _generate_sleep_response(user_input: str, health_data: List[Dict]=None) -> str
- _generate_diet_response(user_input: str, health_data: List[Dict]=None) -> str
- _generate_activity_response(user_input: str, health_data: List[Dict]=None) -> str
- _generate_stress_response(user_input: str, health_data: List[Dict]=None) -> str
- _generate_trend_response(health_data: List[Dict]=None) -> str
- _generate_general_response(user_input: str, health_data: List[Dict]=None) -> str

Example
```python
chat = ChatHandler()
chat.add_message("user", "I feel stressed and sleep poorly")
resp = chat.generate_response("help with sleep", health_data=[])
```

