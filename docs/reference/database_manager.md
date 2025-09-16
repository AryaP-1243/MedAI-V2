DatabaseManager

SQLAlchemy-backed persistence for users, health data, chat messages, and alerts.

Environment
- DATABASE_URL: SQLAlchemy connection string

Models
- User(id, username, name, email, password_hash, created_at, is_active)
- HealthData(id, user_id, date, sleep, diet, activity, stress, notes, created_at, updated_at)
- ChatMessage(id, user_id, role, content, alert_triggered, created_at)
- HealthAlert(id, user_id, alert_type, severity, trend_score, message, is_resolved, created_at)

Class: DatabaseManager()
- create_tables()
- get_db() -> Session
- authenticate_user(username, password) -> Optional[Dict]
- create_user(username, name, email, password) -> bool

Health Data
- add_health_entry(user_id, entry: Dict) -> bool
- get_health_data(user_id, days=30) -> List[Dict]
- get_latest_health_entry(user_id) -> Optional[Dict]
- update_health_entry(user_id, entry_date: date, updated_data: Dict) -> bool
- delete_health_entry(user_id, entry_date: date) -> bool

Chat
- add_chat_message(user_id, role, content, alert_triggered=False)
- get_chat_messages(user_id, limit=50) -> List[Dict]
- clear_chat_messages(user_id)

Alerts
- create_alert(user_id, alert_data: Dict) -> int
- get_active_alerts(user_id) -> List[Dict]
- resolve_alert(alert_id: int)

Statistics
- get_user_statistics(user_id: int) -> Dict

Example
```python
db = DatabaseManager()
ok = db.create_user("demo_user", "Demo User", "demo@x.com", "demo123")
entries = db.get_health_data(1, days=7)
```

