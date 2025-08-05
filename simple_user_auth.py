import streamlit as st
import logging
from database_manager import DatabaseManager
from typing import Optional, Dict

class SimpleUserAuth:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.db_manager.create_tables()
        self.db_manager.initialize_demo_users()
    
    def register_user(self, username: str, password: str, email: str = "") -> bool:
        """Register a new user"""
        try:
            name = username.title()  # Use username as name for simplicity
            result = self.db_manager.create_user(username, name, email, password)
            if result:
                logging.info(f"User {username} registered successfully")
            return result
        except Exception as e:
            logging.error(f"Failed to register user {username}: {e}")
            return False
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user info"""
        try:
            return self.db_manager.authenticate_user(username, password)
        except Exception as e:
            logging.error(f"Authentication failed for user {username}: {e}")
            return None
    
    def show_login_form(self):
        """Display login/register form"""
        st.markdown("""
        <div style="text-align: center; padding: 2rem;">
            <h1>🏥 MedAssist - Advanced Health Intelligence</h1>
            <p style="font-size: 1.2rem; color: #666;">Your AI-powered health monitoring platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Create tabs for Login and Register
        tab1, tab2 = st.columns(2)
        
        with tab1:
            st.subheader("🔐 Login")
            with st.form("login_form"):
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                
                if st.form_submit_button("Login", use_container_width=True):
                    if username and password:
                        user = self.authenticate_user(username, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.current_user = user
                            st.session_state.db_user_id = user['id']
                            st.success(f"Welcome back, {user['username']}!")
                            st.rerun()
                        else:
                            st.error("Invalid username or password")
                    else:
                        st.error("Please enter both username and password")
        
        with tab2:
            st.subheader("👤 Register")
            with st.form("register_form"):
                new_username = st.text_input("Choose Username", key="reg_username")
                new_email = st.text_input("Email (optional)", key="reg_email")
                new_password = st.text_input("Create Password", type="password", key="reg_password")
                confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm")
                
                if st.form_submit_button("Create Account", use_container_width=True):
                    if new_username and new_password:
                        if new_password == confirm_password:
                            if self.register_user(new_username, new_password, new_email):
                                st.success("Account created successfully! Please login.")
                            else:
                                st.error("Username already exists. Please choose a different one.")
                        else:
                            st.error("Passwords do not match")
                    else:
                        st.error("Please enter username and password")
        
        # Demo accounts section
        st.markdown("---")
        st.markdown("""
        ### 🧪 Demo Accounts
        Try these demo accounts to explore the platform:
        - **Username:** demo_user | **Password:** demo123
        - **Username:** patient_one | **Password:** patient123
        - **Username:** health_user | **Password:** health123
        """)
    
    def logout(self):
        """Logout current user"""
        st.session_state.authenticated = False
        st.session_state.current_user = None
        st.session_state.db_user_id = None
        st.rerun()
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> dict:
        """Get current authenticated user"""
        return st.session_state.get('current_user', None)