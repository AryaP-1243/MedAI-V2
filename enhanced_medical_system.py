import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, List, Optional, Any
from advanced_ai_chat import AdvancedAIChatHandler

class EnhancedMedicalSystem:
    def __init__(self):
        self.ai_chat = AdvancedAIChatHandler()
        
    def show_symptom_to_medicine_engine(self, user_id: int):
        """AI-Powered Symptom-to-Medicine Engine"""
        st.header("🩺 AI Symptom Analysis & Medicine Recommendations")
        st.markdown("*Describe your symptoms and get personalized medical guidance*")
        
        with st.form("symptom_analysis"):
            col1, col2 = st.columns(2)
            
            with col1:
                symptoms = st.text_area(
                    "Describe your symptoms:",
                    placeholder="e.g., headache, nausea, light sensitivity, fever...",
                    height=100
                )
                
                severity = st.selectbox(
                    "Symptom severity:",
                    ["Mild", "Moderate", "Severe", "Emergency"]
                )
                
                duration = st.selectbox(
                    "How long have you experienced these symptoms?",
                    ["Less than 1 day", "1-3 days", "3-7 days", "1-2 weeks", "More than 2 weeks"]
                )
            
            with col2:
                allergies = st.text_input(
                    "Known allergies (if any):",
                    placeholder="e.g., penicillin, aspirin, nuts..."
                )
                
                current_meds = st.text_input(
                    "Current medications:",
                    placeholder="e.g., metformin, lisinopril..."
                )
                
                age_group = st.selectbox(
                    "Age group:",
                    ["Child (0-12)", "Teen (13-17)", "Adult (18-64)", "Senior (65+)"]
                )
            
            if st.form_submit_button("🔍 Analyze Symptoms", use_container_width=True):
                if symptoms:
                    with st.spinner("Analyzing symptoms and generating recommendations..."):
                        prompt = f"""
                        MEDICAL SYMPTOM ANALYSIS REQUEST
                        
                        Patient Information:
                        - Symptoms: {symptoms}
                        - Severity: {severity}
                        - Duration: {duration}
                        - Age Group: {age_group}
                        - Known Allergies: {allergies if allergies else 'None reported'}
                        - Current Medications: {current_meds if current_meds else 'None reported'}
                        
                        Please provide:
                        1. Possible conditions/diagnoses (ranked by likelihood)
                        2. Recommended over-the-counter treatments
                        3. When to seek immediate medical attention
                        4. Lifestyle recommendations
                        5. Drug interaction warnings (if applicable)
                        6. Contraindications based on allergies
                        
                        Format as a comprehensive medical assessment.
                        """
                        
                        response = self.ai_chat.generate_response(prompt, user_id)
                        
                        st.success("✅ Analysis Complete")
                        st.markdown("### 🎯 AI Medical Assessment")
                        st.markdown(response)
                        
                        # Store in chat history
                        self.ai_chat.add_message(user_id, 'user', f"Symptom Analysis: {symptoms}")
                        self.ai_chat.add_message(user_id, 'assistant', response)
                else:
                    st.error("Please describe your symptoms")
    
    def show_health_score_engine(self, user_id: int):
        """Dynamic Health Score Engine with Gamification"""
        st.header("📊 Dynamic Health Score Engine")
        st.markdown("*Track your daily wellness and get personalized insights*")
        
        # Initialize session state for health tracking
        if 'daily_health_data' not in st.session_state:
            st.session_state.daily_health_data = []
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            with st.form("daily_health_input"):
                st.subheader("📝 Today's Health Input")
                
                # Daily metrics
                sleep_hours = st.slider("Sleep hours:", 0.0, 12.0, 7.0, 0.5)
                water_intake = st.slider("Water intake (glasses):", 0, 15, 8)
                exercise_minutes = st.slider("Exercise minutes:", 0, 180, 30)
                stress_level = st.slider("Stress level (1-10):", 1, 10, 5)
                
                # Food intake
                meals = st.text_area(
                    "Today's meals:",
                    placeholder="e.g., oatmeal breakfast, salad lunch, grilled chicken dinner"
                )
                
                mood_rating = st.selectbox(
                    "Overall mood:",
                    ["😄 Excellent", "😊 Good", "😐 Neutral", "😔 Low", "😢 Very Low"]
                )
                
                if st.form_submit_button("📊 Calculate Health Score", use_container_width=True):
                    # Calculate health score using weighted algorithm
                    score = self.calculate_health_score(
                        sleep_hours, water_intake, exercise_minutes, 
                        stress_level, mood_rating
                    )
                    
                    # Store data
                    today_data = {
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'sleep': sleep_hours,
                        'water': water_intake,
                        'exercise': exercise_minutes,
                        'stress': stress_level,
                        'meals': meals,
                        'mood': mood_rating,
                        'score': score
                    }
                    
                    st.session_state.daily_health_data.append(today_data)
                    
                    # Display score with celebration effects
                    if score >= 80:
                        st.balloons()
                        st.success(f"🎉 Excellent Health Score: {score}/100!")
                    elif score >= 60:
                        st.info(f"😊 Good Health Score: {score}/100")
                    else:
                        st.warning(f"⚠️ Health Score: {score}/100 - Let's improve!")
                    
                    # AI-powered personalized advice
                    advice_prompt = f"""
                    Based on this health data, provide personalized advice:
                    - Sleep: {sleep_hours} hours
                    - Water: {water_intake} glasses
                    - Exercise: {exercise_minutes} minutes
                    - Stress: {stress_level}/10
                    - Mood: {mood_rating}
                    - Meals: {meals}
                    - Health Score: {score}/100
                    
                    Give 3 specific, actionable recommendations to improve health.
                    """
                    
                    with st.spinner("Generating personalized advice..."):
                        advice = self.ai_chat.generate_response(advice_prompt, user_id)
                        st.markdown("### 🧠 Personalized Health Advice")
                        st.markdown(advice)
        
        with col2:
            st.subheader("📈 Health Trends")
            if st.session_state.daily_health_data:
                df = pd.DataFrame(st.session_state.daily_health_data)
                
                # Score trend chart
                fig = px.line(df, x='date', y='score', title='Health Score Trend')
                fig.update_traces(line=dict(color='#667eea', width=3))
                st.plotly_chart(fig, use_container_width=True)
                
                # Latest score display
                latest_score = df.iloc[-1]['score']
                st.metric("Current Score", f"{latest_score}/100")
                
                # Streak calculation
                high_scores = (df['score'] >= 70).sum()
                st.metric("High Score Days", high_scores)
    
    def calculate_health_score(self, sleep, water, exercise, stress, mood):
        """Calculate weighted health score"""
        # Convert mood to numeric
        mood_values = {
            "😄 Excellent": 5,
            "😊 Good": 4,
            "😐 Neutral": 3,
            "😔 Low": 2,
            "😢 Very Low": 1
        }
        mood_numeric = mood_values.get(mood, 3)
        
        # Weighted scoring algorithm
        sleep_score = min(100, (sleep / 8) * 100) * 0.25
        water_score = min(100, (water / 8) * 100) * 0.20
        exercise_score = min(100, (exercise / 30) * 100) * 0.20
        stress_score = (11 - stress) * 10 * 0.15  # Invert stress (lower is better)
        mood_score = mood_numeric * 20 * 0.20
        
        total_score = int(sleep_score + water_score + exercise_score + stress_score + mood_score)
        return min(100, max(0, total_score))
    
    def show_mental_health_assistant(self, user_id: int):
        """Mental Health & Mood Assistant"""
        st.header("🧠 Mental Health & Wellness Assistant")
        st.markdown("*Share your feelings and get personalized mental wellness support*")
        
        tab1, tab2, tab3 = st.tabs(["💭 Mood Check-in", "🧘 Meditation", "🌟 Wellness Tips"])
        
        with tab1:
            with st.form("mood_checkin"):
                mood_description = st.text_area(
                    "How are you feeling today?",
                    placeholder="Describe your mood, thoughts, or any concerns...",
                    height=100
                )
                
                mood_triggers = st.multiselect(
                    "What's affecting your mood?",
                    ["Work stress", "Relationship issues", "Health concerns", "Financial worries", 
                     "Family problems", "Sleep issues", "Social anxiety", "Other"]
                )
                
                energy_level = st.slider("Energy level (1-10):", 1, 10, 5)
                anxiety_level = st.slider("Anxiety level (1-10):", 1, 10, 5)
                
                if st.form_submit_button("🔍 Analyze Mood", use_container_width=True):
                    if mood_description:
                        prompt = f"""
                        MENTAL HEALTH ASSESSMENT REQUEST
                        
                        Patient's mood description: {mood_description}
                        Mood triggers: {', '.join(mood_triggers) if mood_triggers else 'None specified'}
                        Energy level: {energy_level}/10
                        Anxiety level: {anxiety_level}/10
                        
                        Provide:
                        1. Emotional analysis and validation
                        2. Coping strategies specific to their situation
                        3. Relaxation techniques
                        4. When to consider professional help
                        5. Positive affirmations and encouragement
                        
                        Be empathetic, supportive, and professional.
                        """
                        
                        with st.spinner("Analyzing your emotional state..."):
                            response = self.ai_chat.generate_response(prompt, user_id)
                            st.markdown("### 💖 Personalized Mental Health Support")
                            st.markdown(response)
        
        with tab2:
            st.subheader("🧘 Guided Meditation & Relaxation")
            
            meditation_type = st.selectbox(
                "Choose meditation type:",
                ["Stress Relief", "Anxiety Management", "Better Sleep", "Focus Enhancement", "Mindfulness"]
            )
            
            duration = st.selectbox("Duration:", ["5 minutes", "10 minutes", "15 minutes", "20 minutes"])
            
            if st.button("🎵 Start Guided Meditation", use_container_width=True):
                meditation_prompt = f"""
                Create a detailed {duration} {meditation_type.lower()} meditation script.
                Include:
                1. Breathing instructions
                2. Body relaxation guidance
                3. Mindfulness cues
                4. Positive affirmations
                5. Gentle closing
                
                Format as step-by-step guidance.
                """
                
                with st.spinner("Preparing your personalized meditation..."):
                    meditation_script = self.ai_chat.generate_response(meditation_prompt, user_id)
                    st.markdown("### 🎯 Your Personalized Meditation Session")
                    st.markdown(meditation_script)
        
        with tab3:
            st.subheader("🌟 Daily Wellness Tips")
            
            tip_category = st.selectbox(
                "Get tips for:",
                ["General Wellness", "Stress Management", "Better Sleep", "Productivity", 
                 "Healthy Eating", "Exercise Motivation", "Social Connection"]
            )
            
            if st.button("💡 Get Personalized Tips", use_container_width=True):
                tips_prompt = f"""
                Provide 5 practical, actionable {tip_category.lower()} tips that can be 
                implemented today. Make them specific, motivating, and evidence-based.
                Include scientific reasoning where appropriate.
                """
                
                with st.spinner("Generating personalized wellness tips..."):
                    tips = self.ai_chat.generate_response(tips_prompt, user_id)
                    st.markdown("### 🎯 Your Personalized Wellness Tips")
                    st.markdown(tips)
    
    def show_food_analyzer(self, user_id: int):
        """Food Analyzer & Nutrition Engine"""
        st.header("🧪 AI Food Analyzer & Nutrition Intelligence")
        st.markdown("*Analyze your meals and get personalized nutrition guidance*")
        
        with st.form("food_analysis"):
            col1, col2 = st.columns(2)
            
            with col1:
                meal_description = st.text_area(
                    "What did you eat?",
                    placeholder="e.g., grilled chicken breast, quinoa salad, steamed broccoli",
                    height=100
                )
                
                meal_type = st.selectbox(
                    "Meal type:",
                    ["Breakfast", "Lunch", "Dinner", "Snack"]
                )
                
                portion_size = st.selectbox(
                    "Portion size:",
                    ["Small", "Medium", "Large", "Extra Large"]
                )
            
            with col2:
                dietary_goals = st.multiselect(
                    "Your dietary goals:",
                    ["Weight Loss", "Muscle Gain", "Heart Health", "Diabetes Management", 
                     "Lower Cholesterol", "Better Energy", "Digestive Health"]
                )
                
                dietary_restrictions = st.multiselect(
                    "Dietary restrictions:",
                    ["Vegetarian", "Vegan", "Gluten-Free", "Dairy-Free", 
                     "Keto", "Low-Sodium", "Low-Sugar"]
                )
                
                activity_level = st.selectbox(
                    "Activity level:",
                    ["Sedentary", "Lightly Active", "Moderately Active", "Very Active"]
                )
            
            if st.form_submit_button("🔍 Analyze Nutrition", use_container_width=True):
                if meal_description:
                    nutrition_prompt = f"""
                    COMPREHENSIVE NUTRITION ANALYSIS REQUEST
                    
                    Meal: {meal_description}
                    Type: {meal_type}
                    Portion: {portion_size}
                    Dietary Goals: {', '.join(dietary_goals) if dietary_goals else 'General health'}
                    Restrictions: {', '.join(dietary_restrictions) if dietary_restrictions else 'None'}
                    Activity Level: {activity_level}
                    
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
                    
                    with st.spinner("Analyzing nutritional content..."):
                        analysis = self.ai_chat.generate_response(nutrition_prompt, user_id)
                        
                        st.success("✅ Nutrition Analysis Complete")
                        st.markdown("### 📊 Detailed Nutritional Analysis")
                        st.markdown(analysis)
                        
                        # Generate meal suggestions
                        if st.button("🍽️ Get Better Meal Alternatives"):
                            alternatives_prompt = f"""
                            Based on the meal '{meal_description}' and goals '{', '.join(dietary_goals)}',
                            suggest 3 healthier alternatives that:
                            - Meet their dietary restrictions: {', '.join(dietary_restrictions)}
                            - Are practical to prepare
                            - Taste good and satisfying
                            - Better align with their health goals
                            
                            Include preparation tips for each suggestion.
                            """
                            
                            alternatives = self.ai_chat.generate_response(alternatives_prompt, user_id)
                            st.markdown("### 🌟 Healthier Meal Alternatives")
                            st.markdown(alternatives)
    
    def show_side_effect_checker(self, user_id: int):
        """Medication Side Effect Checker"""
        st.header("💊 AI Medication & Side Effect Analyzer")
        st.markdown("*Understand your medications and potential side effects*")
        
        with st.form("medication_analysis"):
            medication_name = st.text_input(
                "Medication name:",
                placeholder="e.g., Aspirin, Metformin, Lisinopril"
            )
            
            symptoms_experienced = st.text_area(
                "Symptoms you're experiencing:",
                placeholder="e.g., nausea, dizziness, rash, headache",
                height=80
            )
            
            col1, col2 = st.columns(2)
            with col1:
                dosage = st.text_input("Dosage:", placeholder="e.g., 500mg twice daily")
                duration = st.selectbox(
                    "How long have you been taking this medication?",
                    ["Less than 1 week", "1-2 weeks", "1 month", "3 months", "6+ months"]
                )
            
            with col2:
                other_medications = st.text_input(
                    "Other medications:",
                    placeholder="List any other medications you're taking"
                )
                
                medical_conditions = st.text_input(
                    "Medical conditions:",
                    placeholder="e.g., diabetes, hypertension, allergies"
                )
            
            if st.form_submit_button("🔍 Analyze Medication", use_container_width=True):
                if medication_name:
                    medication_prompt = f"""
                    MEDICATION SAFETY ANALYSIS REQUEST
                    
                    Medication: {medication_name}
                    Dosage: {dosage if dosage else 'Not specified'}
                    Duration of use: {duration}
                    Symptoms experienced: {symptoms_experienced if symptoms_experienced else 'None reported'}
                    Other medications: {other_medications if other_medications else 'None'}
                    Medical conditions: {medical_conditions if medical_conditions else 'None'}
                    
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
                    
                    with st.spinner("Analyzing medication and potential side effects..."):
                        analysis = self.ai_chat.generate_response(medication_prompt, user_id)
                        
                        st.success("✅ Medication Analysis Complete")
                        st.markdown("### 💊 Comprehensive Medication Report")
                        st.markdown(analysis)
                        
                        # Emergency warning if severe symptoms
                        if any(keyword in symptoms_experienced.lower() for keyword in 
                               ['severe', 'difficulty breathing', 'chest pain', 'swelling', 'rash']):
                            st.error("""
                            🚨 **IMPORTANT**: Some symptoms you mentioned may require immediate medical attention. 
                            If you're experiencing severe reactions, contact your healthcare provider or emergency services immediately.
                            """)
    
    def show_medical_search_assistant(self, user_id: int):
        """Context-Aware Medical Search Assistant"""
        st.header("🔍 AI Medical Research Assistant")
        st.markdown("*Get reliable, context-aware medical information from trusted sources*")
        
        search_query = st.text_input(
            "What would you like to know?",
            placeholder="e.g., Best treatment for PCOD in 2025, How to manage diabetes naturally"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            search_type = st.selectbox(
                "Search focus:",
                ["General Information", "Treatment Options", "Prevention", "Symptoms", 
                 "Latest Research", "Lifestyle Management", "Medication Information"]
            )
        
        with col2:
            reliability_level = st.selectbox(
                "Information depth:",
                ["Quick Overview", "Detailed Analysis", "Research-backed", "Clinical Guidelines"]
            )
        
        if st.button("🔍 Search Medical Information", use_container_width=True):
            if search_query:
                search_prompt = f"""
                MEDICAL INFORMATION RESEARCH REQUEST
                
                Query: {search_query}
                Focus: {search_type}
                Depth: {reliability_level}
                
                Provide comprehensive, evidence-based information including:
                1. Clear explanation in simple terms
                2. Current medical consensus
                3. Treatment approaches (if applicable)
                4. Lifestyle recommendations
                5. When to consult healthcare providers
                6. Recent research developments (2023-2025)
                7. Reputable sources and references
                8. Regional considerations (if applicable)
                
                Ensure information is:
                - Medically accurate and up-to-date
                - Easy to understand
                - Balanced and unbiased
                - Action-oriented where appropriate
                """
                
                with st.spinner("Researching reliable medical information..."):
                    research_results = self.ai_chat.generate_response(search_prompt, user_id)
                    
                    st.success("✅ Research Complete")
                    st.markdown("### 📚 Medical Information Summary")
                    st.markdown(research_results)
                    
                    # Related questions
                    if st.button("🤔 Get Related Questions"):
                        related_prompt = f"""
                        Based on the search query '{search_query}', generate 5 related questions 
                        that users commonly ask. Make them practical and relevant.
                        """
                        
                        related_questions = self.ai_chat.generate_response(related_prompt, user_id)
                        st.markdown("### ❓ Related Questions You Might Have")
                        st.markdown(related_questions)