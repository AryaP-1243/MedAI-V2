import os
import hashlib
from datetime import datetime, date
from typing import List, Dict, Any, Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import streamlit as st

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class HealthData(Base):
    __tablename__ = "health_data"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    date = Column(Date, index=True)
    sleep = Column(Float)
    diet = Column(Integer)
    activity = Column(Integer)
    stress = Column(Integer)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    role = Column(String)  # 'user' or 'assistant'
    content = Column(Text)
    alert_triggered = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class HealthAlert(Base):
    __tablename__ = "health_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    alert_type = Column(String)
    severity = Column(String)
    trend_score = Column(Float)
    message = Column(Text)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    """
    Manages database operations for the health monitoring platform.
    """
    
    def __init__(self):
        self.create_tables()
        self.initialize_demo_users()
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=engine)
    
    def get_db(self) -> Session:
        """Get database session"""
        db = SessionLocal()
        try:
            return db
        except Exception:
            db.close()
            raise
    
    def initialize_demo_users(self):
        """Initialize demo users if they don't exist"""
        db = self.get_db()
        try:
            # Check if users already exist
            if db.query(User).count() == 0:
                demo_users = [
                    {
                        'username': 'demo_user',
                        'name': 'Demo User',
                        'email': 'demo@healthapp.com',
                        'password': 'demo123'
                    },
                    {
                        'username': 'patient_one',
                        'name': 'John Smith',
                        'email': 'patient1@healthapp.com',
                        'password': 'patient123'
                    },
                    {
                        'username': 'health_user',
                        'name': 'Health Monitor',
                        'email': 'user@healthapp.com',
                        'password': 'health123'
                    }
                ]
                
                for user_data in demo_users:
                    password_hash = self._hash_password(user_data['password'])
                    user = User(
                        username=user_data['username'],
                        name=user_data['name'],
                        email=user_data['email'],
                        password_hash=password_hash
                    )
                    db.add(user)
                
                db.commit()
        finally:
            db.close()
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # User Management
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        db = self.get_db()
        try:
            password_hash = self._hash_password(password)
            user = db.query(User).filter(
                User.username == username,
                User.password_hash == password_hash,
                User.is_active == True
            ).first()
            
            if user:
                return {
                    'id': user.id,
                    'username': user.username,
                    'name': user.name,
                    'email': user.email
                }
            return None
        finally:
            db.close()
    
    def create_user(self, username: str, name: str, email: str, password: str) -> bool:
        """Create a new user"""
        db = self.get_db()
        try:
            # Check if user already exists
            existing_user = db.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                return False
            
            password_hash = self._hash_password(password)
            user = User(
                username=username,
                name=name,
                email=email,
                password_hash=password_hash
            )
            db.add(user)
            db.commit()
            return True
        finally:
            db.close()
    
    # Health Data Management
    def add_health_entry(self, user_id: int, entry: Dict[str, Any]) -> bool:
        """Add health data entry"""
        db = self.get_db()
        try:
            # Check if entry for this date already exists
            existing_entry = db.query(HealthData).filter(
                HealthData.user_id == user_id,
                HealthData.date == entry['date']
            ).first()
            
            if existing_entry:
                return False
            
            health_entry = HealthData(
                user_id=user_id,
                date=entry['date'],
                sleep=entry['sleep'],
                diet=entry['diet'],
                activity=entry['activity'],
                stress=entry['stress'],
                notes=entry.get('notes', '')
            )
            db.add(health_entry)
            db.commit()
            return True
        finally:
            db.close()
    
    def get_health_data(self, user_id: int, days: int = 30) -> List[Dict]:
        """Get recent health data for user"""
        db = self.get_db()
        try:
            from datetime import timedelta
            cutoff_date = date.today() - timedelta(days=days-1)
            
            entries = db.query(HealthData).filter(
                HealthData.user_id == user_id,
                HealthData.date >= cutoff_date
            ).order_by(HealthData.date).all()
            
            return [
                {
                    'id': entry.id,
                    'date': entry.date,
                    'sleep': entry.sleep,
                    'diet': entry.diet,
                    'activity': entry.activity,
                    'stress': entry.stress,
                    'notes': entry.notes,
                    'created_at': entry.created_at
                }
                for entry in entries
            ]
        finally:
            db.close()
    
    def get_latest_health_entry(self, user_id: int) -> Optional[Dict]:
        """Get the latest health entry for user"""
        db = self.get_db()
        try:
            entry = db.query(HealthData).filter(
                HealthData.user_id == user_id
            ).order_by(HealthData.date.desc()).first()
            
            if entry:
                return {
                    'id': entry.id,
                    'date': entry.date,
                    'sleep': entry.sleep,
                    'diet': entry.diet,
                    'activity': entry.activity,
                    'stress': entry.stress,
                    'notes': entry.notes,
                    'created_at': entry.created_at
                }
            return None
        finally:
            db.close()
    
    def update_health_entry(self, user_id: int, entry_date: date, updated_data: Dict) -> bool:
        """Update existing health entry"""
        db = self.get_db()
        try:
            entry = db.query(HealthData).filter(
                HealthData.user_id == user_id,
                HealthData.date == entry_date
            ).first()
            
            if entry:
                entry.sleep = updated_data['sleep']
                entry.diet = updated_data['diet']
                entry.activity = updated_data['activity']
                entry.stress = updated_data['stress']
                entry.notes = updated_data.get('notes', '')
                entry.updated_at = datetime.utcnow()
                db.commit()
                return True
            return False
        finally:
            db.close()
    
    def delete_health_entry(self, user_id: int, entry_date: date) -> bool:
        """Delete health entry"""
        db = self.get_db()
        try:
            entry = db.query(HealthData).filter(
                HealthData.user_id == user_id,
                HealthData.date == entry_date
            ).first()
            
            if entry:
                db.delete(entry)
                db.commit()
                return True
            return False
        finally:
            db.close()
    
    # Chat Management
    def add_chat_message(self, user_id: int, role: str, content: str, alert_triggered: bool = False):
        """Add chat message to database"""
        db = self.get_db()
        try:
            message = ChatMessage(
                user_id=user_id,
                role=role,
                content=content,
                alert_triggered=alert_triggered
            )
            db.add(message)
            db.commit()
        finally:
            db.close()
    
    def get_chat_messages(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get chat messages for user"""
        db = self.get_db()
        try:
            messages = db.query(ChatMessage).filter(
                ChatMessage.user_id == user_id
            ).order_by(ChatMessage.created_at).limit(limit).all()
            
            return [
                {
                    'id': msg.id,
                    'role': msg.role,
                    'content': msg.content,
                    'alert_triggered': msg.alert_triggered,
                    'timestamp': msg.created_at
                }
                for msg in messages
            ]
        finally:
            db.close()
    
    def clear_chat_messages(self, user_id: int):
        """Clear all chat messages for user"""
        db = self.get_db()
        try:
            db.query(ChatMessage).filter(ChatMessage.user_id == user_id).delete()
            db.commit()
        finally:
            db.close()
    
    # Alert Management
    def create_alert(self, user_id: int, alert_data: Dict) -> int:
        """Create health alert"""
        db = self.get_db()
        try:
            alert = HealthAlert(
                user_id=user_id,
                alert_type=alert_data['type'],
                severity=alert_data['severity'],
                trend_score=alert_data['trend_score'],
                message=alert_data['message']
            )
            db.add(alert)
            db.commit()
            return alert.id
        finally:
            db.close()
    
    def get_active_alerts(self, user_id: int) -> List[Dict]:
        """Get active alerts for user"""
        db = self.get_db()
        try:
            alerts = db.query(HealthAlert).filter(
                HealthAlert.user_id == user_id,
                HealthAlert.is_resolved == False
            ).order_by(HealthAlert.created_at.desc()).all()
            
            return [
                {
                    'id': alert.id,
                    'type': alert.alert_type,
                    'severity': alert.severity,
                    'trend_score': alert.trend_score,
                    'message': alert.message,
                    'timestamp': alert.created_at
                }
                for alert in alerts
            ]
        finally:
            db.close()
    
    def resolve_alert(self, alert_id: int):
        """Mark alert as resolved"""
        db = self.get_db()
        try:
            alert = db.query(HealthAlert).filter(HealthAlert.id == alert_id).first()
            if alert:
                alert.is_resolved = True
                db.commit()
        finally:
            db.close()
    
    # Statistics
    def get_user_statistics(self, user_id: int) -> Dict:
        """Get comprehensive user statistics"""
        db = self.get_db()
        try:
            # Total entries
            total_entries = db.query(HealthData).filter(HealthData.user_id == user_id).count()
            
            # Date range
            first_entry = db.query(HealthData).filter(HealthData.user_id == user_id).order_by(HealthData.date).first()
            latest_entry = db.query(HealthData).filter(HealthData.user_id == user_id).order_by(HealthData.date.desc()).first()
            
            # Chat statistics
            total_messages = db.query(ChatMessage).filter(ChatMessage.user_id == user_id).count()
            
            # Alert statistics
            total_alerts = db.query(HealthAlert).filter(HealthAlert.user_id == user_id).count()
            active_alerts = db.query(HealthAlert).filter(
                HealthAlert.user_id == user_id,
                HealthAlert.is_resolved == False
            ).count()
            
            return {
                'total_entries': total_entries,
                'first_entry_date': first_entry.date if first_entry else None,
                'latest_entry_date': latest_entry.date if latest_entry else None,
                'total_messages': total_messages,
                'total_alerts': total_alerts,
                'active_alerts': active_alerts
            }
        finally:
            db.close()
