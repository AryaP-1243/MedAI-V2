DatabaseHealthDataManager

Facade over `DatabaseManager` for health data operations with validation and convenience methods.

Class: DatabaseHealthDataManager()
- add_entry(user_id: int, entry: Dict[str, Any]) -> bool
  - Validates and inserts a new entry

- get_recent_data(user_id: int, days: int=7) -> List[Dict]
- get_all_data(user_id: int) -> List[Dict]
- get_latest_entry(user_id: int) -> Optional[Dict]
- get_trend_delta(user_id: int, metric: str, days: int=3) -> Optional[str]
- get_data_by_date_range(user_id: int, start_date: date, end_date: date) -> List[Dict]
- update_entry(user_id: int, entry_date: date, updated_data: Dict[str, Any]) -> bool
- delete_entry(user_id: int, entry_date: date) -> bool
- get_statistics(user_id: int) -> Dict[str, Any]
- export_data(user_id: int) -> pd.DataFrame
- clear_all_data(user_id: int) -> None

Entry Schema
- date: datetime.date
- sleep: float (0-24)
- diet: int (1-10)
- activity: int (1-10)
- stress: int (1-10)
- notes: Optional[str]

Example
```python
mgr = DatabaseHealthDataManager()
from datetime import date
mgr.add_entry(1, {"date": date.today(), "sleep": 7.5, "diet": 7, "activity": 6, "stress": 4})
recent = mgr.get_recent_data(1, days=7)
```

