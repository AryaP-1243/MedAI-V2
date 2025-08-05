import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import bcrypt
from datetime import datetime
from typing import Dict, Any, Optional

class AuthManager:
    """
    Handles user authentication and session management for the health monitoring platform.
    """
    
    def __init__(self):
        self.config_file = 'config.yaml'
        self.initialize_auth_config()
        
    def initialize_auth_config(self):
        """Initialize authentication configuration"""
        # Create default config if it doesn't exist
        try:
            with open(self.config_file, 'r') as file:
                self.config = yaml.load(file, Loader=SafeLoader)
        except FileNotFoundError:
            self.create_default_config()
            
        # Initialize authenticator
        self.authenticator = stauth.Authenticate(
            self.config['credentials'],
            self.config['cookie']['name'],
            self.config['cookie']['key'],
            self.config['cookie']['expiry_days'],
            self.config['pre-authorized']
        )
    
    def create_default_config(self):
        """Create default authentication configuration"""
        # Hash passwords for demo users using bcrypt directly
        import bcrypt
        
        def hash_password(password: str) -> str:
            """Hash password using bcrypt"""
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            return hashed.decode('utf-8')
        
        self.config = {
            'credentials': {
                'usernames': {
                    'demo_user': {
                        'email': 'demo@healthapp.com',
                        'name': 'Demo User',
                        'password': hash_password('demo123')
                    },
                    'patient_one': {
                        'email': 'patient1@healthapp.com',
                        'name': 'John Smith',
                        'password': hash_password('patient123')
                    },
                    'health_user': {
                        'email': 'user@healthapp.com',
                        'name': 'Health Monitor',
                        'password': hash_password('health123')
                    }
                }
            },
            'cookie': {
                'name': 'health_monitor_cookie',
                'key': 'health_monitor_key_2024',
                'expiry_days': 30
            },
            'pre-authorized': {
                'emails': ['demo@healthapp.com', 'patient1@healthapp.com', 'user@healthapp.com']
            }
        }
        
        # Save config to file
        with open(self.config_file, 'w') as file:
            yaml.dump(self.config, file, default_flow_style=False)
    
    def login_form(self) -> tuple[str, bool, str]:
        """
        Display login form and handle authentication
        
        Returns:
            Tuple of (name, authentication_status, username)
        """
        return self.authenticator.login()
    
    def logout(self):
        """Handle user logout"""
        self.authenticator.logout()
    
    def register_user(self):
        """Display user registration form"""
        try:
            (email, username, name) = self.authenticator.register_user(pre_authorization=False)
            if email:
                st.success('User registered successfully')
                st.info('Please contact administrator for account activation')
                # Update config file
                with open(self.config_file, 'w') as file:
                    yaml.dump(self.config, file, default_flow_style=False)
                return True
        except Exception as e:
            st.error(f'Registration failed: {e}')
        return False
    
    def reset_password(self):
        """Display password reset form"""
        try:
            (username, email, new_random_password) = self.authenticator.forgot_password()
            if username:
                st.success('New password generated successfully')
                st.info(f'New password: {new_random_password}')
                # Update config file
                with open(self.config_file, 'w') as file:
                    yaml.dump(self.config, file, default_flow_style=False)
                return True
        except Exception as e:
            st.error(f'Password reset failed: {e}')
        return False
    
    def update_user_details(self):
        """Display form to update user details"""
        try:
            if self.authenticator.update_user_details(st.session_state['username']):
                st.success('Details updated successfully')
                # Update config file
                with open(self.config_file, 'w') as file:
                    yaml.dump(self.config, file, default_flow_style=False)
                return True
        except Exception as e:
            st.error(f'Update failed: {e}')
        return False
    
    def change_password(self):
        """Display password change form"""
        try:
            if self.authenticator.reset_password(st.session_state['username']):
                st.success('Password modified successfully')
                # Update config file
                with open(self.config_file, 'w') as file:
                    yaml.dump(self.config, file, default_flow_style=False)
                return True
        except Exception as e:
            st.error(f'Password change failed: {e}')
        return False
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authentication_status', False)
    
    def get_current_user(self) -> Dict[str, Any]:
        """Get current user information"""
        if self.is_authenticated():
            return {
                'name': st.session_state.get('name', ''),
                'username': st.session_state.get('username', ''),
                'authentication_status': st.session_state.get('authentication_status', False)
            }
        return {}
    
    def show_demo_credentials(self):
        """Display demo credentials for testing"""
        st.sidebar.markdown("### 🔑 Demo Credentials")
        st.sidebar.markdown("""
        **Username: demo_user**  
        Password: demo123
        
        **Username: patient_one**  
        Password: patient123
        
        **Username: health_user**  
        Password: health123
        """)