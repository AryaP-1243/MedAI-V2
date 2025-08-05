import streamlit as st
from typing import Dict, Optional
from database_manager import DatabaseManager

class DatabaseAuth:
    """
    Database-backed authentication system for the health monitoring platform.
    """
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        
        # Initialize session state
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'current_user' not in st.session_state:
            st.session_state.current_user = None
    
    def login(self, username: str, password: str) -> bool:
        """
        Authenticate user with username and password using database
        
        Args:
            username: Username
            password: Password
            
        Returns:
            True if authentication successful, False otherwise
        """
        user_data = self.db_manager.authenticate_user(username, password)
        if user_data:
            st.session_state.authenticated = True
            st.session_state.current_user = user_data
            return True
        return False
    
    def register(self, username: str, name: str, email: str, password: str) -> bool:
        """
        Register a new user
        
        Args:
            username: Username
            name: Full name
            email: Email address
            password: Password
            
        Returns:
            True if registration successful, False otherwise
        """
        return self.db_manager.create_user(username, name, email, password)
    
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
        
        # Registration option
        st.markdown("---")
        with st.expander("📝 Create New Account"):
            with st.form("register_form"):
                new_username = st.text_input("Choose Username")
                full_name = st.text_input("Full Name")
                email = st.text_input("Email Address")
                new_password = st.text_input("Choose Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                register_submit = st.form_submit_button("Create Account")
                
                if register_submit:
                    if new_password != confirm_password:
                        st.error("Passwords do not match")
                    elif len(new_password) < 6:
                        st.error("Password must be at least 6 characters")
                    elif self.register(new_username, full_name, email, new_password):
                        st.success("Account created successfully! Please login.")
                    else:
                        st.error("Username or email already exists")
        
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