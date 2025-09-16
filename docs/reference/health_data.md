HealthDataManager (Session-backed)

In-memory/session state manager for health data (no database).

Class: HealthDataManager()
- add_entry(entry: Dict[str, Any]) -> bool
- get_recent_data(days: int=7) -> List[Dict]
- get_all_data() -> List[Dict]
- get_latest_entry() -> Optional[Dict]
- get_trend_delta(metric: str, days: int=3) -> Optional[str]
- get_data_by_date_range(start_date: date, end_date: date) -> List[Dict]
- update_entry(entry_date: date, updated_data: Dict[str, Any]) -> bool
- delete_entry(entry_date: date) -> bool
- get_statistics() -> Dict[str, Any]
- export_data() -> pd.DataFrame
- import_data(data: List[Dict[str, Any]]) -> bool
- clear_all_data() -> None

Entry Schema
- date: datetime.date
- sleep: float (0-24)
- diet: int (1-10)
- activity: int (1-10)
- stress: int (1-10)
- notes: Optional[str]

Example
```python
from datetime import date
mgr = HealthDataManager()
mgr.add_entry({"date": date.today(), "sleep": 7.0, "diet": 6, "activity": 5, "stress": 5})
print(mgr.get_latest_entry())
```

