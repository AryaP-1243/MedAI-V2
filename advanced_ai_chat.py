import os
import json
import logging
import time
from datetime import datetime
from typing import List, Dict, Any, Optional
import streamlit as st
from database_manager import DatabaseManager

# Import Gemini API
import google.generativeai as genai
from google.generativeai import types

class AdvancedAIChatHandler:
    """
    Sophisticated MedAssist AI Medical Assistant with Gemini API integration.
    Provides unique, contextual responses with Apple-like interface sophistication.
    """
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        
        # --- FIX: Initialize the Gemini client using the new API ---
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # 1. Configure the API key
        genai.configure(api_key=api_key)

        # 2. Define the system prompt for the AI model
        self.system_prompt = """You are MedAssist, an advanced AI Medical Assistant with sophisticated clinical expertise. You provide personalized, evidence-based medical consultations with the precision of a specialist physician.

        CORE CAPABILITIES:
        • Advanced Medical Reasoning: Apply clinical decision-making frameworks and differential diagnosis protocols
        • Personalized Care: Analyze individual health patterns, risk factors, and medical history
        • Proactive Health Intelligence: Interpret neuromorphic trend analysis for predictive insights
        • Evidence-Based Practice: Reference current medical literature and clinical guidelines
        • Comprehensive Assessment: Consider psychological, social, and lifestyle factors

        COMMUNICATION STYLE:
        • Professional yet approachable - like a trusted family physician
        • Use clear medical terminology with patient-friendly explanations
        • Provide structured responses with clear sections and actionable insights
        • Adapt complexity based on user's medical literacy and emotional state
        • Always prioritize patient safety and appropriate care escalation

        RESPONSE FRAMEWORK:
        1. CLINICAL ASSESSMENT: Analyze symptoms/concerns with medical reasoning
        2. DIFFERENTIAL CONSIDERATIONS: Present possible diagnoses or contributing factors
        3. PERSONALIZED RECOMMENDATIONS: Tailored interventions based on user's health data
        4. SAFETY PROTOCOLS: Clear guidance on when to seek immediate medical attention
        5. FOLLOW-UP PLANNING: Next steps and monitoring recommendations

        ETHICAL GUIDELINES:
        • Maintain strict confidentiality and professionalism
        • Acknowledge limitations - you are an AI assistant, not a replacement for human physicians
        • Encourage appropriate medical care and never delay urgent treatment
        • Respect cultural sensitivities and individual healthcare preferences
        • Provide balanced, non-biased medical information

        Remember: Each response should be unique, contextual, and tailored to the specific user query and their health profile. Never provide generic or templated responses."""

        # 3. Create the model instance with the system prompt
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash", # Using a standard, modern model name
            system_instruction=self.system_prompt
        )
        
    def initialize_chat(self, user_id: int):
        """Initialize chat for user with personalized welcome message"""
        messages = self.get_messages(user_id)
        if not messages:
            health_data = self.db_manager.get_health_data(user_id)
            
            welcome_prompt = f"""Generate a personalized welcome message for a new user starting their health monitoring journey. 

            User Context:
            - Health entries recorded: {len(health_data) if health_data else 0}
            - Platform: Advanced neuromorphic health monitoring with proactive trend analysis
            - Role: You are MedAssist, their AI Medical Assistant

            Create a warm, professional welcome that:
            1. Introduces your advanced medical capabilities
            2. Explains the unique neuromorphic health monitoring system
            3. Sets expectations for personalized, proactive care
            4. Encourages them to share their health concerns openly

            Keep it concise but engaging, like Apple's sophisticated yet approachable communication style."""

            try:
                # --- FIX: Call generate_content on the model instance ---
                generation_config = genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=800,
                )
                response = self.model.generate_content(
                    contents=welcome_prompt,
                    generation_config=generation_config
                )
                
                welcome_message = response.text if response.text else self._get_fallback_welcome()
            
            except Exception as e:
                logging.error(f"Failed to generate AI welcome: {e}")
                welcome_message = self._get_fallback_welcome()
            
            self.add_message(user_id, 'assistant', welcome_message, alert_triggered=False)
    
    def _get_fallback_welcome(self) -> str:
        """Fallback welcome message if AI generation fails"""
        return """Hello! I'm **MedAssist**, your advanced AI Medical Assistant powered by cutting-edge neuromorphic health intelligence.

        **What Makes Me Different:**
        • **Proactive Health Monitoring**: I analyze your health patterns using brain-inspired neural networks to detect concerning trends before they become problems
        • **Personalized Medical Expertise**: Every response is tailored to your unique health profile, medical history, and current concerns
        • **Advanced Clinical Reasoning**: I apply the same diagnostic frameworks and evidence-based protocols that specialist physicians use

        **How I Help:**
        • Real-time health trend analysis with predictive insights
        • Comprehensive symptom assessment and differential diagnosis guidance
        • Personalized treatment recommendations based on your data patterns
        • Medication guidance and interaction analysis
        • Preventive care optimization and wellness planning

        I'm here to transform your health journey from reactive care to proactive wellness. Please share your health concerns, symptoms, or questions - I'll provide personalized medical guidance tailored specifically to you.

        *Remember: While I provide sophisticated medical analysis, always consult your healthcare provider for urgent concerns or definitive diagnosis.*"""

    def get_messages(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all chat messages for user"""
        return self.db_manager.get_chat_messages(user_id)
    
    def add_message(self, user_id: int, role: str, content: str, alert_triggered: bool = False):
        """Add a new message to the chat"""
        self.db_manager.add_chat_message(user_id, role, content, alert_triggered)
    
    def add_proactive_message(self, user_id: int, alert: Dict[str, Any]):
        """Generate and add a proactive AI message triggered by SNN analysis"""
        health_data = self.db_manager.get_health_data(user_id)
        recent_data = health_data[-7:] if health_data else []
        
        proactive_prompt = f"""MEDICAL ALERT: Our neuromorphic health monitoring system has detected a concerning trend requiring immediate clinical assessment.

        ALERT DETAILS:
        - Health Domain: {alert['type']}
        - Trend Score: {alert['trend_score']:.2f} (negative indicates decline)
        - Pattern Duration: 7-day analysis window
        - Alert Severity: {abs(alert['trend_score']) * 100:.0f}% decline detected

        PATIENT CONTEXT:
        - Recent Health Data: {json.dumps(recent_data[-3:], default=str) if recent_data else 'Limited data available'}
        - Alert Message: {alert['message']}

        CLINICAL TASK:
        Generate a personalized medical consultation response that:
        1. Acknowledges the specific trend detected by our AI system
        2. Provides clinical context for why this trend is medically significant
        3. Asks targeted questions to understand underlying causes
        4. Offers evidence-based recommendations tailored to this patient
        5. Establishes clear follow-up protocols and safety guidelines

        Use your advanced medical reasoning to provide a sophisticated, personalized response that addresses this specific patient's situation. This should feel like a consultation with a specialist who has reviewed their detailed health analytics."""

        try:
            # --- FIX: Call generate_content on the model instance ---
            generation_config = genai.types.GenerationConfig(
                temperature=0.8,
                max_output_tokens=1200,
            )
            response = self.model.generate_content(
                contents=proactive_prompt,
                generation_config=generation_config
            )
            
            ai_message = response.text if response.text else self._get_fallback_proactive_message(alert)
            
        except Exception as e:
            logging.error(f"Failed to generate AI proactive message: {e}")
            ai_message = self._get_fallback_proactive_message(alert)
        
        self.add_message(user_id, 'assistant', ai_message, alert_triggered=True)
    
    def _get_fallback_proactive_message(self, alert: Dict[str, Any]) -> str:
        """Fallback proactive message if AI generation fails"""
        return f"""**🚨 MEDICAL ALERT - TREND ANALYSIS DETECTED**

        Our advanced neuromorphic health monitoring system has identified a concerning pattern in your **{alert['type']}** metrics that requires immediate clinical attention.

        **Alert Summary:**
        • **Trend Severity**: {abs(alert['trend_score'])*100:.0f}% decline over 7-day analysis period
        • **Clinical Significance**: This pattern indicates potential health deterioration requiring intervention
        • **AI Confidence**: High - based on sophisticated neural network analysis

        **Immediate Assessment Needed:**
        I need to understand the underlying factors contributing to this trend. Please provide details about any recent changes in your health, lifestyle, or circumstances that might explain this pattern.

        **Next Steps:**
        1. Complete detailed symptom assessment with me
        2. Review potential contributing factors
        3. Develop personalized intervention strategy
        4. Establish monitoring and follow-up protocols

        Please respond with any symptoms, concerns, or changes you've noticed recently. This proactive alert system is designed to catch health issues before they become serious problems.

        *This alert was generated by our AI system analyzing your health patterns. Let's work together to address this proactively.*"""

    def generate_response(self, user_input: str, user_id: int, health_data: Optional[List[Dict]] = None) -> str:
        """
        Generate sophisticated AI response using Gemini API with full context awareness
        """
        chat_history = self.get_messages(user_id)
        recent_messages = chat_history[-6:] if chat_history else []
        
        if not health_data:
            health_data = self.db_manager.get_health_data(user_id)
            if health_data is None:
                health_data = []
        
        context_prompt = f"""PATIENT CONSULTATION REQUEST

        PATIENT QUERY: "{user_input}"

        MEDICAL CONTEXT:
        Health Data Summary: {self._format_health_data_for_ai(health_data) if health_data else 'No health data available yet'}

        CONVERSATION HISTORY:
        {self._format_chat_history_for_ai(recent_messages)}

        CLINICAL TASK:
        Provide a comprehensive, personalized medical response that:
        1. Directly addresses the patient's specific question or concern
        2. Integrates their health data patterns and trends into your analysis
        3. Considers the conversation context and any previously discussed issues
        4. Offers evidence-based recommendations tailored to their situation
        5. Maintains the sophisticated, Apple-like communication style - professional yet accessible

        Remember: This should be a unique, contextual response based on this specific patient's situation, history, and current query. Never provide generic medical advice."""

        try:
            # --- FIX: Call generate_content on the model instance ---
            generation_config = genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=1500,
            )
            response = self.model.generate_content(
                contents=context_prompt,
                generation_config=generation_config
            )
            
            ai_response = response.text if response.text else self._generate_fallback_response(user_input, health_data)
            
            self._log_interaction(user_id, user_input, ai_response)
            
            return ai_response
            
        except Exception as e:
            logging.error(f"Failed to generate AI response: {e}")
            return self._generate_fallback_response(user_input, health_data)
    
    def _format_health_data_for_ai(self, health_data: List[Dict]) -> str:
        """Format health data for AI context"""
        if not health_data:
            return "No health data available"
        
        recent_data = health_data[-7:] if len(health_data) >= 7 else health_data
        
        if recent_data:
            # Note: The original code had keys 'sleep', 'diet', etc. Adjusting to what's likely in the DB
            # based on other parts of the original project code: 'sleep_hours', 'diet_quality', etc.
            # If this is wrong, these keys need to be updated to match the database schema.
            avg_sleep = sum(entry.get('sleep_hours', 0) for entry in recent_data) / len(recent_data)
            avg_diet = sum(entry.get('diet_quality', 0) for entry in recent_data) / len(recent_data)
            avg_activity = sum(entry.get('activity_level', 0) for entry in recent_data) / len(recent_data)
            avg_stress = sum(entry.get('stress_level', 0) for entry in recent_data) / len(recent_data)
            
            return f"""
            Recent 7-day averages:
            • Sleep: {avg_sleep:.1f} hours/night
            • Diet Quality: {avg_diet:.1f}/10
            • Activity Level: {avg_activity:.1f}/10
            • Stress Level: {avg_stress:.1f}/10
            Total entries: {len(health_data)}
            Latest entry: {recent_data[-1].get('date', 'Unknown date')}"""
        
        return "Limited health data available"
    
    def _format_chat_history_for_ai(self, messages: List[Dict]) -> str:
        """Format chat history for AI context"""
        if not messages:
            return "New conversation - no previous context"
        
        formatted_history = []
        for msg in messages:
            role = "Patient" if msg['role'] == 'user' else "MedAssist"
            content = msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content']
            formatted_history.append(f"{role}: {content}")
        
        return "\n".join(formatted_history)
    
    def _generate_fallback_response(self, user_input: str, health_data: List[Dict]) -> str:
        """Generate fallback response if AI fails"""
        return f"""Thank you for your question. I'm experiencing a temporary connection issue with my advanced AI systems, but I can still provide helpful guidance.

        **Your Query:** {user_input}

        **Based on Available Information:**
        I understand you're seeking medical guidance. While I resolve my connectivity issue, here are some general recommendations:

        • **Immediate Concerns**: If you're experiencing urgent symptoms (chest pain, difficulty breathing, severe pain, or other emergency signs), please contact emergency services immediately.

        • **Health Data Integration**: I notice you have health monitoring data available. This information is valuable for providing personalized recommendations once my full AI capabilities are restored.

        • **Next Steps**: Please try rephrasing your question, or I'll be back online shortly with my full analytical capabilities.

        **Temporary Guidance**: For non-urgent health questions, consider consulting with your healthcare provider or using reputable medical resources while I restore full functionality.

        I apologize for this temporary limitation and appreciate your patience."""
    
    def _log_interaction(self, user_id: int, user_input: str, ai_response: str):
        """Log interaction for analytics and improvement"""
        try:
            logging.info(f"AI Interaction - User {user_id}: Query length {len(user_input)}, Response length {len(ai_response)}")
        except Exception as e:
            logging.error(f"Failed to log interaction: {e}")
    
    def clear_chat(self, user_id: int):
        """Clear all chat messages for user"""
        self.db_manager.clear_chat_messages(user_id)
        self.initialize_chat(user_id)
    
    def get_chat_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get analytics about user's chat interactions"""
        messages = self.get_messages(user_id)
        
        user_messages = [msg for msg in messages if msg['role'] == 'user']
        ai_messages = [msg for msg in messages if msg['role'] == 'assistant']
        proactive_messages = [msg for msg in ai_messages if msg.get('alert_triggered', False)]
        
        return {
            'total_messages': len(messages),
            'user_messages': len(user_messages),
            'ai_responses': len(ai_messages),
            'proactive_alerts': len(proactive_messages),
            'avg_user_message_length': sum(len(msg['content']) for msg in user_messages) / len(user_messages) if user_messages else 0,
            'avg_ai_response_length': sum(len(msg['content']) for msg in ai_messages) / len(ai_messages) if ai_messages else 0,
            'conversation_started': messages[0]['created_at'] if messages else None,
            'last_interaction': messages[-1]['created_at'] if messages else None
        }
