DatabaseAuth

Authentication using `DatabaseManager` with Streamlit session state.

Class: DatabaseAuth()
- login(username: str, password: str) -> bool
- register(username: str, name: str, email: str, password: str) -> bool
- logout() -> None
- is_authenticated() -> bool
- get_current_user() -> Optional[Dict]
- show_login_form() -> None
- show_user_info() -> None

Example (Streamlit)
```python
auth = DatabaseAuth()
if not auth.is_authenticated():
    auth.show_login_form()
else:
    user = auth.get_current_user()
    st.write("Welcome", user["name"]) 
```

