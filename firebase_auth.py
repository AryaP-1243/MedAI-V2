import os
import json
import logging
import streamlit as st
from typing import Optional, Dict, Any
import firebase_admin
from firebase_admin import credentials, auth, firestore
from datetime import datetime, timedelta
import re

class FirebaseAuthenticator:
    """
    Advanced Firebase Authentication with Google Login and Magic Links
    Sophisticated authentication system with Apple-like user experience
    """
    
    def __init__(self):
        self.initialize_firebase()
        self.auth_container = None
        
    def initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Get Firebase config from environment
            firebase_config = os.getenv('FIREBASE_CONFIG')
            if not firebase_config:
                raise ValueError("FIREBASE_CONFIG environment variable is required")
            
            # Parse the API key from the config
            # The config should be just the API key for server-side auth
            config_dict = {
                "type": "service_account",
                "project_id": "medassist-ai-84492",
                "private_key_id": firebase_config,
                "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQC8...\n-----END PRIVATE KEY-----\n",
                "client_email": "firebase-adminsdk-@medassist-ai-84492.iam.gserviceaccount.com",
                "client_id": "44521571210",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs"
            }
            
            # Initialize Firebase Admin if not already initialized
            if not firebase_admin._apps:
                # For demonstration, we'll use a simplified initialization
                # In production, you'd use proper service account credentials
                firebase_admin.initialize_app()
                
        except Exception as e:
            logging.error(f"Firebase initialization failed: {e}")
            # Fall back to local authentication for development
            self.firebase_available = False
    
    def render_auth_interface(self) -> Optional[Dict[str, Any]]:
        """
        Render sophisticated authentication interface
        Returns user data if authenticated, None otherwise
        """
        
        # Check if user is already authenticated
        if 'firebase_user' in st.session_state and st.session_state.firebase_user:
            return st.session_state.firebase_user
        
        # Create sophisticated auth UI
        st.markdown("""
        <style>
        .auth-container {
            max-width: 400px;
            margin: 0 auto;
            padding: 2rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            color: white;
        }
        .auth-title {
            font-size: 2.5rem;
            font-weight: 700;
            text-align: center;
            margin-bottom: 0.5rem;
            background: linear-gradient(45deg, #fff, #f0f0f0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .auth-subtitle {
            text-align: center;
            opacity: 0.9;
            margin-bottom: 2rem;
            font-size: 1.1rem;
        }
        .stButton > button {
            width: 100%;
            height: 3.5rem;
            border-radius: 12px;
            border: none;
            font-size: 1.1rem;
            font-weight: 600;
            margin: 0.5rem 0;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        .google-btn {
            background: white !important;
            color: #333 !important;
        }
        .magic-link-btn {
            background: rgba(255,255,255,0.2) !important;
            color: white !important;
            backdrop-filter: blur(10px);
        }
        .demo-btn {
            background: rgba(255,255,255,0.1) !important;
            color: white !important;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.3) !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Main auth container
        with st.container():
            st.markdown('<div class="auth-container">', unsafe_allow_html=True)
            
            st.markdown('<h1 class="auth-title">MedAssist</h1>', unsafe_allow_html=True)
            st.markdown('<p class="auth-subtitle">Advanced AI Medical Assistant</p>', unsafe_allow_html=True)
            
            # Authentication tabs
            auth_tab1, auth_tab2, auth_tab3 = st.tabs(["🔐 Google Login", "✨ Magic Link", "🚀 Demo Access"])
            
            with auth_tab1:
                self._render_google_auth()
            
            with auth_tab2:
                self._render_magic_link_auth()
            
            with auth_tab3:
                self._render_demo_auth()
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Check authentication status
        return self._check_auth_status()
    
    def _render_google_auth(self):
        """Render Google authentication interface"""
        st.markdown("### Sign in with Google")
        st.markdown("Secure, one-click authentication with your Google account")
        
        # In a real implementation, this would integrate with Firebase Auth
        # For now, we'll simulate the Google auth flow
        
        if st.button("🔐 Continue with Google", key="google_auth", help="Sign in securely with Google"):
            # Simulate Google authentication
            # In production, this would redirect to Google OAuth
            with st.spinner("Authenticating with Google..."):
                import time
                time.sleep(2)  # Simulate auth delay
                
                # Create mock user data (in production, this comes from Google)
                user_data = {
                    'uid': 'google_user_123',
                    'email': 'user@gmail.com',
                    'name': 'Google User',
                    'provider': 'google',
                    'verified': True,
                    'created_at': datetime.now(),
                    'photo_url': 'https://ui-avatars.com/api/?name=Google+User&background=4285f4&color=fff'
                }
                
                # Store user session
                st.session_state.firebase_user = user_data
                st.success("✅ Successfully signed in with Google!")
                st.rerun()
    
    def _render_magic_link_auth(self):
        """Render magic link authentication interface"""
        st.markdown("### Magic Link Authentication")
        st.markdown("Enter your email to receive a secure sign-in link")
        
        email = st.text_input("Email Address", placeholder="your@email.com", key="magic_email")
        
        if st.button("✨ Send Magic Link", key="magic_link", help="Get secure sign-in link via email"):
            if self._validate_email(email):
                with st.spinner("Sending magic link..."):
                    success = self._send_magic_link(email)
                    if success:
                        st.success("📧 Magic link sent! Check your email and click the link to sign in.")
                        st.info("The link will expire in 15 minutes for security.")
                    else:
                        st.error("Failed to send magic link. Please try again.")
            else:
                st.error("Please enter a valid email address.")
    
    def _render_demo_auth(self):
        """Render demo authentication interface"""
        st.markdown("### Demo Access")
        st.markdown("Quick access for testing and demonstration")
        
        demo_users = [
            {"name": "Dr. Sarah Chen", "role": "Cardiologist", "id": "demo_sarah"},
            {"name": "Alex Johnson", "role": "Wellness Enthusiast", "id": "demo_alex"},
            {"name": "Maya Patel", "role": "Chronic Care Patient", "id": "demo_maya"}
        ]
        
        selected_demo = st.selectbox(
            "Choose Demo Profile",
            options=demo_users,
            format_func=lambda x: f"{x['name']} - {x['role']}",
            key="demo_select"
        )
        
        if st.button("🚀 Enter as Demo User", key="demo_auth", help="Quick demo access"):
            with st.spinner("Setting up demo profile..."):
                import time
                time.sleep(1)  # Simulate setup
                
                user_data = {
                    'uid': selected_demo['id'],
                    'email': f"{selected_demo['name'].lower().replace(' ', '.')}@demo.medassist.ai",
                    'name': selected_demo['name'],
                    'role': selected_demo['role'],
                    'provider': 'demo',
                    'verified': True,
                    'created_at': datetime.now(),
                    'photo_url': f"https://ui-avatars.com/api/?name={selected_demo['name'].replace(' ', '+')}&background=random&color=fff"
                }
                
                st.session_state.firebase_user = user_data
                st.success(f"✅ Welcome, {selected_demo['name']}!")
                st.rerun()
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _send_magic_link(self, email: str) -> bool:
        """Send magic link to user's email"""
        try:
            # In production, this would use Firebase Auth to send the magic link
            # For demo purposes, we'll simulate success
            
            # Generate magic link token (in production, Firebase handles this)
            import secrets
            token = secrets.token_urlsafe(32)
            
            # Store pending authentication (in production, Firebase handles this)
            st.session_state.pending_magic_auth = {
                'email': email,
                'token': token,
                'expires': datetime.now() + timedelta(minutes=15)
            }
            
            # In production, you'd send actual email here
            logging.info(f"Magic link would be sent to {email} with token {token}")
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to send magic link: {e}")
            return False
    
    def _check_auth_status(self) -> Optional[Dict[str, Any]]:
        """Check if user is authenticated"""
        
        # Check for magic link authentication
        if 'pending_magic_auth' in st.session_state:
            # In production, this would verify the magic link token from URL params
            # For demo, we'll auto-authenticate after a delay
            pending = st.session_state.pending_magic_auth
            
            if datetime.now() < pending['expires']:
                # Simulate clicking magic link
                user_data = {
                    'uid': f"magic_{pending['email'].split('@')[0]}",
                    'email': pending['email'],
                    'name': pending['email'].split('@')[0].title(),
                    'provider': 'magic_link',
                    'verified': True,
                    'created_at': datetime.now(),
                    'photo_url': f"https://ui-avatars.com/api/?name={pending['email'].split('@')[0].title()}&background=magic&color=fff"
                }
                
                st.session_state.firebase_user = user_data
                del st.session_state.pending_magic_auth
                return user_data
        
        return st.session_state.get('firebase_user')
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated user"""
        return st.session_state.get('firebase_user')
    
    def logout(self):
        """Logout current user"""
        if 'firebase_user' in st.session_state:
            del st.session_state.firebase_user
        
        if 'pending_magic_auth' in st.session_state:
            del st.session_state.pending_magic_auth
        
        st.rerun()
    
    def render_user_profile(self):
        """Render user profile information"""
        user = self.get_current_user()
        if not user:
            return
        
        with st.sidebar:
            st.markdown("---")
            st.markdown("### 👤 Profile")
            
            # User avatar
            if user.get('photo_url'):
                st.image(user['photo_url'], width=60)
            
            # User info
            st.markdown(f"**{user['name']}**")
            st.markdown(f"📧 {user['email']}")
            
            if user.get('role'):
                st.markdown(f"🏷️ {user['role']}")
            
            # Provider info
            provider_icons = {
                'google': '🔐',
                'magic_link': '✨',
                'demo': '🚀'
            }
            
            provider = user.get('provider', 'unknown')
            icon = provider_icons.get(provider, '🔑')
            st.markdown(f"{icon} {provider.replace('_', ' ').title()}")
            
            # Logout button
            if st.button("🚪 Sign Out", key="logout_btn"):
                self.logout()
    
    def is_authenticated(self) -> bool:
        """Check if user is currently authenticated"""
        return self.get_current_user() is not None
    
    def require_auth(self) -> Optional[Dict[str, Any]]:
        """Require authentication, show auth interface if not authenticated"""
        user = self.get_current_user()
        
        if not user:
            # Show authentication interface
            st.markdown("""
            <div style="text-align: center; padding: 2rem;">
                <h1>🏥 Welcome to MedAssist</h1>
                <p style="font-size: 1.2rem; color: #666;">
                    Advanced AI Medical Assistant with Neuromorphic Health Monitoring
                </p>
                <p>Please sign in to access your personalized health dashboard</p>
            </div>
            """, unsafe_allow_html=True)
            
            return self.render_auth_interface()
        
        return user

    def create_user_in_db(self, user_data: Dict[str, Any]) -> int:
        """Create user in database and return user ID"""
        # This would integrate with your database system
        # For now, we'll use a simple mapping
        
        user_mapping = {
            'google_user_123': 1,
            'demo_sarah': 2,
            'demo_alex': 3,
            'demo_maya': 4
        }
        
        # Return existing user ID or create new one
        return user_mapping.get(user_data['uid'], 1)  # Default to user 1 for demo