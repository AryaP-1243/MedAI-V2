import streamlit as st
import hashlib
from typing import Dict, Optional

class SimpleAuth:
    """
    Simple authentication system for the health monitoring platform.
    """
    
    def __init__(self):
        # Demo users with hashed passwords
        self.users = {
            'demo_user': {
                'name': 'Demo User',
                'email': 'demo@healthapp.com',
                'password_hash': self._hash_password('demo123')
            },
            'patient_one': {
                'name': 'John Smith',
                'email': 'patient1@healthapp.com',
                'password_hash': self._hash_password('patient123')
            },
            'health_user': {
                'name': 'Health Monitor',
                'email': 'user@healthapp.com',
                'password_hash': self._hash_password('health123')
            }
        }
        
        # Initialize session state
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'current_user' not in st.session_state:
            st.session_state.current_user = None
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def login(self, username: str, password: str) -> bool:
        """
        Authenticate user with username and password
        
        Args:
            username: Username
            password: Password
            
        Returns:
            True if authentication successful, False otherwise
        """
        if username in self.users:
            password_hash = self._hash_password(password)
            if self.users[username]['password_hash'] == password_hash:
                st.session_state.authenticated = True
                st.session_state.current_user = {
                    'username': username,
                    'name': self.users[username]['name'],
                    'email': self.users[username]['email']
                }
                return True
        return False
    
    def logout(self):
        """Logout current user"""
        st.session_state.authenticated = False
        st.session_state.current_user = None
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> Optional[Dict]:
        """Get current user information"""
        return st.session_state.get('current_user', None)
    
    def show_login_form(self):
        """Display login form"""
        st.subheader("🔐 Login to Continue")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", type="primary")
            
            if submit:
                if self.login(username, password):
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
        
        # Show demo credentials
        st.markdown("### 🔑 Demo Credentials")
        st.markdown("""
        **Username:** demo_user | **Password:** demo123  
        **Username:** patient_one | **Password:** patient123  
        **Username:** health_user | **Password:** health123
        """)
    
    def show_user_info(self):
        """Display current user information"""
        user = self.get_current_user()
        if user:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Welcome, {user['name']}**")
            with col2:
                if st.button("🚪 Logout"):
                    self.logout()
                    st.rerun()