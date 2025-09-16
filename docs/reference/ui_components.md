UI Components

Function: apple_metric_card(icon: str, title: str, value: str, delta: str = "") -> None
- Renders an Apple-style metric card using Streamlit HTML.
- Parameters
  - icon: Emoji or icon text (e.g., "😴")
  - title: Metric label (e.g., "Sleep")
  - value: Primary value text (e.g., "7.5h")
  - delta: Change indicator (e.g., "+0.5"). If negative, style turns inverse.

Example
```python
from ui_components import apple_metric_card
apple_metric_card("😴", "Sleep", "7.5h", "+0.5")
```

