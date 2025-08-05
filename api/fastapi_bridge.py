from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
from datetime import date, datetime
import sys
import os

# Add your project directory to Python path
sys.path.append('/Users/aryap/MedAssist_New')

# Import your existing classes
try:
    from database_manager import DatabaseManager
    from advanced_ai_chat import AdvancedAIChatHandler
    from enhanced_medical_system import EnhancedMedicalSystem
    from db_health_data import DatabaseHealthDataManager
    from snn_analyzer import SNNTrendAnalyzer
    from gamification_system import HealthGamificationSystem
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure your Python files are in the correct path")

app = FastAPI(
    title="MedAssist API Bridge", 
    version="1.0.0",
    description="API bridge connecting your Streamlit backend to Next.js frontend"
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize your existing systems
try:
    db_manager = DatabaseManager()
    ai_chat = AdvancedAIChatHandler()
    medical_system = EnhancedMedicalSystem()
    health_data_manager = DatabaseHealthDataManager()
    snn_analyzer = SNNTrendAnalyzer()
    gamification = HealthGamificationSystem()
    print("✅ All systems initialized successfully")
except Exception as e:
    print(f"❌ System initialization error: {e}")
    # Create fallback instances
    db_manager = None
    ai_chat = None
    medical_system = None
    health_data_manager = None
    snn_analyzer = None
    gamification = None

# Pydantic models for API
class HealthDataEntry(BaseModel):
    date: str
    sleep: float
    diet: int
    activity: int
    stress: int
    notes: Optional[str] = ""

class ChatMessage(BaseModel):
    message: str

class AuthRequest(BaseModel):
    username: str
    password: str

class SymptomAnalysisRequest(BaseModel):
    symptoms: str
    severity: str
    duration: str
    allergies: Optional[str] = ""
    current_meds: Optional[str] = ""
    age_group: str

class HealthScoreRequest(BaseModel):
    sleep_hours: float
    water_intake: int
    exercise_minutes: int
    stress_level: int
    mood_rating: str

class FoodAnalysisRequest(BaseModel):
    meal_description: str
    meal_type: str
    portion_size: str
    dietary_goals: List[str] = []
    dietary_restrictions: List[str] = []
    activity_level: str

class MedicationRequest(BaseModel):
    medication_name: str
    symptoms_experienced: Optional[str] = ""
    dosage: Optional[str] = ""
    duration: str
    other_medications: Optional[str] = ""
    medical_conditions: Optional[str] = ""

class MentalHealthRequest(BaseModel):
    mood_description: str
    mood_triggers: List[str] = []
    energy_level: int
    anxiety_level: int

# Health check endpoint
@app.get("/")
async def health_check():
    return {
        "status": "healthy",
        "message": "MedAssist API Bridge is running",
        "streamlit_url": "http://localhost:8501",
        "systems_available": {
            "database": db_manager is not None,
            "ai_chat": ai_chat is not None,
            "medical_system": medical_system is not None,
            "health_data": health_data_manager is not None,
            "snn_analyzer": snn_analyzer is not None,
            "gamification": gamification is not None
        }
    }

# Authentication endpoints
@app.post("/api/auth/login")
async def login(auth_request: AuthRequest):
    if not db_manager:
        # Fallback authentication for demo
        demo_users = {
            "demo_user": {"id": 1, "name": "Demo User", "email": "demo@healthapp.com"},
            "patient_one": {"id": 2, "name": "John Smith", "email": "patient1@healthapp.com"},
            "health_user": {"id": 3, "name": "Health Monitor", "email": "user@healthapp.com"}
        }
        
        demo_passwords = {
            "demo_user": "demo123",
            "patient_one": "patient123", 
            "health_user": "health123"
        }
        
        if (auth_request.username in demo_users and 
            demo_passwords.get(auth_request.username) == auth_request.password):
            user_data = demo_users[auth_request.username]
            return {
                "success": True,
                "user": {
                    "username": auth_request.username,
                    "name": user_data["name"],
                    "email": user_data["email"]
                }
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    
    try:
        user_data = db_manager.authenticate_user(
            auth_request.username, 
            auth_request.password
        )
        if user_data:
            return {
                "success": True,
                "user": {
                    "username": user_data["username"],
                    "name": user_data["name"],
                    "email": user_data["email"]
                }
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Authentication error: {str(e)}")

# Health data endpoints
@app.post("/api/health-data")
async def add_health_data(entry: HealthDataEntry, user_id: int = 1):
    if not health_data_manager:
        return {"success": True, "message": "Health data received (demo mode)"}
    
    try:
        # Convert string date to date object
        entry_dict = entry.dict()
        entry_dict['date'] = datetime.strptime(entry.date, '%Y-%m-%d').date()
        
        success = health_data_manager.add_entry(user_id, entry_dict)
        if success:
            return {"success": True, "message": "Health data added successfully"}
        else:
            raise HTTPException(status_code=400, detail="Failed to add health data - entry may already exist")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding health data: {str(e)}")

@app.get("/api/health-data")
async def get_health_data(user_id: int = 1, days: int = 7):
    if not health_data_manager:
        # Return demo data
        from datetime import timedelta
        demo_data = []
        for i in range(days):
            demo_data.append({
                "date": (datetime.now().date() - timedelta(days=i)).isoformat(),
                "sleep": 7.5 + (i * 0.1),
                "diet": 7 + (i % 3),
                "activity": 6 + (i % 4),
                "stress": 5 - (i % 3),
                "notes": f"Demo entry {i+1}"
            })
        return {"data": demo_data}
    
    try:
        data = health_data_manager.get_recent_data(user_id, days)
        # Convert dates to strings for JSON serialization
        for entry in data:
            if 'date' in entry:
                entry['date'] = entry['date'].isoformat()
            if 'created_at' in entry:
                entry['created_at'] = entry['created_at'].isoformat()
        return {"data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving health data: {str(e)}")

@app.get("/api/health-data/latest")
async def get_latest_health_data(user_id: int = 1):
    if not health_data_manager:
        return {
            "data": {
                "date": datetime.now().date().isoformat(),
                "sleep": 7.5,
                "diet": 7,
                "activity": 6,
                "stress": 4,
                "notes": "Demo latest entry"
            }
        }
    
    try:
        data = health_data_manager.get_latest_entry(user_id)
        if data:
            # Convert dates to strings
            if 'date' in data:
                data['date'] = data['date'].isoformat()
            if 'created_at' in data:
                data['created_at'] = data['created_at'].isoformat()
        return {"data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving latest health data: {str(e)}")

# AI Chat endpoints
@app.post("/api/chat/message")
async def send_chat_message(message: ChatMessage, user_id: int = 1):
    if not ai_chat:
        # Fallback response
        return {
            "response": f"Thank you for your message: '{message.message}'. I'm currently in demo mode. Your full AI assistant will be available when the backend systems are connected.",
            "timestamp": datetime.now().isoformat()
        }
    
    try:
        # Initialize chat if needed
        ai_chat.initialize_chat(user_id)
        
        # Add user message
        ai_chat.add_message(user_id, 'user', message.message)
        
        # Get health data for context
        health_data = []
        if health_data_manager:
            health_data = health_data_manager.get_recent_data(user_id, 7)
        
        # Generate AI response
        response = ai_chat.generate_response(message.message, user_id, health_data)
        
        # Add AI response
        ai_chat.add_message(user_id, 'assistant', response)
        
        return {
            "response": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "response": f"I apologize, but I'm experiencing technical difficulties. Error: {str(e)}. Please try again or contact support.",
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/chat/messages")
async def get_chat_messages(user_id: int = 1):
    if not ai_chat:
        return {"messages": []}
    
    try:
        messages = ai_chat.get_messages(user_id)
        # Convert timestamps to strings
        for message in messages:
            if 'timestamp' in message:
                message['timestamp'] = message['timestamp'].isoformat()
        return {"messages": messages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving chat messages: {str(e)}")

# Medical AI endpoints
@app.post("/api/medical/symptom-analysis")
async def analyze_symptoms(request: SymptomAnalysisRequest, user_id: int = 1):
    if not medical_system:
        # Fallback analysis
        return {
            "success": True,
            "analysis": {
                "possibleConditions": [
                    {
                        "condition": "Common Cold",
                        "likelihood": "Moderate (60%)",
                        "description": "Viral upper respiratory infection"
                    }
                ],
                "treatments": [
                    "Rest and hydration",
                    "Over-the-counter pain relievers if needed",
                    "Warm salt water gargle for sore throat"
                ],
                "redFlags": [
                    "High fever (>101.3°F)",
                    "Difficulty breathing",
                    "Severe headache"
                ],
                "lifestyle": [
                    "Get adequate sleep",
                    "Stay hydrated",
                    "Eat nutritious foods"
                ]
            },
            "urgencyLevel": "ROUTINE",
            "recommendations": "Monitor symptoms and rest. Consult healthcare provider if symptoms worsen.",
            "timestamp": datetime.now().isoformat()
        }
    
    try:
        # Use your existing medical system
        analysis_prompt = f"""
        MEDICAL SYMPTOM ANALYSIS REQUEST
        
        Patient Information:
        - Symptoms: {request.symptoms}
        - Severity: {request.severity}
        - Duration: {request.duration}
        - Age Group: {request.age_group}
        - Known Allergies: {request.allergies if request.allergies else 'None reported'}
        - Current Medications: {request.current_meds if request.current_meds else 'None reported'}
        
        Please provide:
        1. Possible conditions/diagnoses (ranked by likelihood)
        2. Recommended over-the-counter treatments
        3. When to seek immediate medical attention
        4. Lifestyle recommendations
        5. Drug interaction warnings (if applicable)
        6. Contraindications based on allergies
        
        Format as a comprehensive medical assessment.
        """
        
        if ai_chat:
            response = ai_chat.generate_response(analysis_prompt, user_id)
        else:
            response = "Medical analysis system temporarily unavailable. Please consult with a healthcare provider for symptom evaluation."
        
        # Determine urgency level
        urgency_level = "ROUTINE"
        if request.severity in ["Emergency", "Severe"]:
            urgency_level = "EMERGENCY" if request.severity == "Emergency" else "URGENT"
        
        return {
            "success": True,
            "analysis": response,
            "urgencyLevel": urgency_level,
            "recommendations": "Based on your symptoms, consider the guidance provided above. If symptoms persist or worsen, consult a healthcare provider.",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing symptoms: {str(e)}")

@app.post("/api/medical/health-score")
async def calculate_health_score(request: HealthScoreRequest, user_id: int = 1):
    if not medical_system:
        # Simple fallback calculation
        score = int((request.sleep_hours / 8 * 25) + 
                   (request.water_intake / 8 * 20) + 
                   (min(request.exercise_minutes, 60) / 60 * 25) + 
                   ((10 - request.stress_level) / 10 * 30))
        return {
            "success": True,
            "score": min(100, max(0, score)),
            "breakdown": {
                "sleep": request.sleep_hours,
                "water": request.water_intake,
                "exercise": request.exercise_minutes,
                "stress": request.stress_level,
                "mood": request.mood_rating
            },
            "timestamp": datetime.now().isoformat()
        }
    
    try:
        score = medical_system.calculate_health_score(
            request.sleep_hours,
            request.water_intake,
            request.exercise_minutes,
            request.stress_level,
            request.mood_rating
        )
        
        return {
            "success": True,
            "score": score,
            "breakdown": {
                "sleep": request.sleep_hours,
                "water": request.water_intake,
                "exercise": request.exercise_minutes,
                "stress": request.stress_level,
                "mood": request.mood_rating
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating health score: {str(e)}")

@app.post("/api/medical/mental-health")
async def mental_health_analysis(request: MentalHealthRequest, user_id: int = 1):
    try:
        prompt = f"""
        MENTAL HEALTH ASSESSMENT REQUEST
        
        Patient's mood description: {request.mood_description}
        Mood triggers: {', '.join(request.mood_triggers) if request.mood_triggers else 'None specified'}
        Energy level: {request.energy_level}/10
        Anxiety level: {request.anxiety_level}/10
        
        Provide:
        1. Emotional analysis and validation
        2. Coping strategies specific to their situation
        3. Relaxation techniques
        4. When to consider professional help
        5. Positive affirmations and encouragement
        
        Be empathetic, supportive, and professional.
        """
        
        if ai_chat:
            response = ai_chat.generate_response(prompt, user_id)
        else:
            response = "Mental health support system temporarily unavailable. If you're experiencing distress, please reach out to a mental health professional or crisis helpline."
        
        return {
            "success": True,
            "analysis": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in mental health analysis: {str(e)}")

@app.post("/api/medical/food-analysis")
async def analyze_food(request: FoodAnalysisRequest, user_id: int = 1):
    try:
        prompt = f"""
        COMPREHENSIVE NUTRITION ANALYSIS REQUEST
        
        Meal: {request.meal_description}
        Type: {request.meal_type}
        Portion: {request.portion_size}
        Dietary Goals: {', '.join(request.dietary_goals) if request.dietary_goals else 'General health'}
        Restrictions: {', '.join(request.dietary_restrictions) if request.dietary_restrictions else 'None'}
        Activity Level: {request.activity_level}
        
        Provide detailed analysis:
        1. Estimated calories and macronutrients (protein, carbs, fat)
        2. Micronutrient highlights (vitamins, minerals)
        3. Health impact assessment relative to their goals
        4. Improvement suggestions for next time
        5. Meal timing recommendations
        6. Hydration needs
        7. Portion optimization advice
        
        Be specific with numbers and actionable recommendations.
        """
        
        if ai_chat:
            response = ai_chat.generate_response(prompt, user_id)
        else:
            response = "Nutrition analysis system temporarily unavailable. Consider consulting with a registered dietitian for personalized nutrition guidance."
        
        return {
            "success": True,
            "analysis": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing food: {str(e)}")

@app.post("/api/medical/medication-check")
async def check_medication(request: MedicationRequest, user_id: int = 1):
    try:
        prompt = f"""
        MEDICATION SAFETY ANALYSIS REQUEST
        
        Medication: {request.medication_name}
        Dosage: {request.dosage if request.dosage else 'Not specified'}
        Duration of use: {request.duration}
        Symptoms experienced: {request.symptoms_experienced if request.symptoms_experienced else 'None reported'}
        Other medications: {request.other_medications if request.other_medications else 'None'}
        Medical conditions: {request.medical_conditions if request.medical_conditions else 'None'}
        
        Provide comprehensive analysis:
        1. Common side effects of this medication
        2. Serious side effects to watch for
        3. Analysis of reported symptoms (if any)
        4. Drug interaction warnings
        5. Contraindications with medical conditions
        6. When to contact healthcare provider
        7. Alternative medications (if applicable)
        8. Lifestyle recommendations while on this medication
        
        Include urgency level and clear action steps.
        """
        
        if ai_chat:
            response = ai_chat.generate_response(prompt, user_id)
        else:
            response = "Medication analysis system temporarily unavailable. Please consult with your pharmacist or healthcare provider for medication-related questions."
        
        return {
            "success": True,
            "analysis": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking medication: {str(e)}")

# Analytics endpoints
@app.get("/api/analytics/trends")
async def get_health_trends(user_id: int = 1, days: int = 7):
    if not health_data_manager:
        # Return demo trends
        return {
            "trends": {
                "sleep": {"trend_score": 0.1, "direction": "improving", "current_value": 7.5, "average": 7.3},
                "diet": {"trend_score": -0.2, "direction": "declining", "current_value": 6, "average": 6.8},
                "activity": {"trend_score": 0.0, "direction": "stable", "current_value": 7, "average": 7.0},
                "stress": {"trend_score": -0.1, "direction": "improving", "current_value": 4, "average": 4.5}
            },
            "data_points": 7,
            "period_days": days
        }
    
    try:
        health_data = health_data_manager.get_recent_data(user_id, days)
        
        if len(health_data) < 2:
            return {
                "trends": {},
                "message": "Insufficient data for trend analysis",
                "data_points": len(health_data),
                "period_days": days
            }
        
        # Calculate basic trends
        metrics = ['sleep', 'diet', 'activity', 'stress']
        trends = {}
        
        for metric in metrics:
            values = [entry[metric] for entry in health_data]
            if len(values) >= 2:
                trend = (values[-1] - values[0]) / len(values)
                direction = "improving" if trend > 0.1 else "declining" if trend < -0.1 else "stable"
                
                # For stress, invert the direction (lower stress is better)
                if metric == 'stress':
                    direction = "improving" if trend < -0.1 else "worsening" if trend > 0.1 else "stable"
                
                trends[metric] = {
                    "trend_score": trend,
                    "direction": direction,
                    "current_value": values[-1],
                    "average": sum(values) / len(values)
                }
        
        return {
            "trends": trends,
            "data_points": len(health_data),
            "period_days": days
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating trends: {str(e)}")

# SNN Analysis endpoint
@app.get("/api/analytics/snn-analysis")
async def get_snn_analysis(user_id: int = 1, days: int = 7):
    if not snn_analyzer or not health_data_manager:
        return {
            "alerts": [],
            "analysis": "SNN analysis system not available",
            "timestamp": datetime.now().isoformat()
        }
    
    try:
        health_data = health_data_manager.get_recent_data(user_id, days)
        
        if len(health_data) < 3:
            return {
                "alerts": [],
                "analysis": "Insufficient data for SNN analysis (need at least 3 data points)",
                "data_points": len(health_data),
                "timestamp": datetime.now().isoformat()
            }
        
        alerts = snn_analyzer.analyze_trends(health_data)
        
        return {
            "alerts": alerts,
            "analysis": f"SNN analysis completed on {len(health_data)} data points",
            "data_points": len(health_data),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in SNN analysis: {str(e)}")

# Gamification endpoints
@app.get("/api/gamification/dashboard")
async def get_gamification_dashboard(user_id: int = 1):
    if not gamification:
        return {
            "level": 1,
            "xp": 0,
            "achievements": [],
            "challenges": [],
            "leaderboard": []
        }
    
    try:
        # This would call your gamification system methods
        return {
            "level": 5,
            "xp": 1250,
            "achievements": [
                {"name": "Health Tracker", "description": "Log health data for 7 days", "earned": True},
                {"name": "AI Conversationalist", "description": "Chat with AI assistant 10 times", "earned": True}
            ],
            "challenges": [
                {"name": "Sleep Champion", "description": "Get 8+ hours of sleep for 5 days", "progress": 3, "target": 5},
                {"name": "Stress Buster", "description": "Keep stress below 5 for a week", "progress": 2, "target": 7}
            ],
            "leaderboard": [
                {"rank": 1, "name": "Health Hero", "xp": 2500},
                {"rank": 2, "name": "You", "xp": 1250},
                {"rank": 3, "name": "Wellness Warrior", "xp": 1100}
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving gamification data: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting MedAssist API Bridge...")
    print("📍 Your Streamlit app: http://localhost:8501")
    print("🔗 API Bridge will run on: http://localhost:8000")
    print("🌐 Next.js frontend: http://localhost:3000")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        reload=True,
        log_level="info"
    )

