import os
from datetime import datetime
from typing import List, Dict, Any, Optional
import streamlit as st
from database_manager import DatabaseManager

class DatabaseChatHandler:
    """
    MedAssist - AI Medical Assistant with database persistence for chat history.
    Provides doctor-like responses and medical guidance with full persistence.
    """
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def initialize_chat(self, user_id: int):
        """Initialize chat for user with welcome message if no messages exist"""
        messages = self.get_messages(user_id)
        if not messages:
            welcome_msg = """Hello! I'm **MedAssist**, your AI Medical Assistant. I'm here to provide you with professional medical guidance and health insights.

**My Capabilities:**
• **Proactive Health Monitoring**: I'll alert you when our neuromorphic analysis detects concerning health trends
• **Medical Consultation**: Ask me about symptoms, medications, treatments, or health concerns
• **Personalized Recommendations**: Receive tailored advice based on your health data patterns

**How I Can Help:**
• Symptom analysis and differential diagnosis guidance
• Medication information and interactions
• Treatment recommendations and health management
• Preventive care and wellness optimization

Please describe your health concerns or ask any medical questions. I'll provide professional guidance while ensuring you understand when to seek immediate medical attention.

*Note: I provide medical information and guidance, but always consult with your healthcare provider for definitive diagnosis and treatment decisions.*"""
            
            self.add_message(user_id, 'assistant', welcome_msg, alert_triggered=False)
    
    def get_messages(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all chat messages for user"""
        return self.db_manager.get_chat_messages(user_id)
    
    def add_message(self, user_id: int, role: str, content: str, alert_triggered: bool = False):
        """Add a new message to the chat"""
        self.db_manager.add_chat_message(user_id, role, content, alert_triggered)
    
    def add_proactive_message(self, user_id: int, alert: Dict[str, Any]):
        """Add a proactive medical consultation triggered by SNN analysis"""
        proactive_messages = {
            'Sleep': f"**Medical Alert**: I've detected concerning changes in your sleep patterns showing a {abs(alert['trend_score'])*100:.0f}% decline. As your medical assistant, I'm concerned about potential sleep disorders.\n\n**Clinical Assessment Needed:**\n• Are you experiencing difficulty falling asleep (sleep onset insomnia)?\n• Do you wake frequently during the night (sleep maintenance insomnia)?\n• Are you experiencing early morning awakening?\n• Any symptoms of sleep apnea (snoring, gasping)?\n\n**Recommendation**: Poor sleep can significantly impact cardiovascular health, immune function, and cognitive performance. Please describe your current sleep patterns so I can provide appropriate medical guidance.",
            
            'Diet': f"**Nutritional Consultation**: Our analysis indicates declining dietary quality trends. As your medical advisor, I'm concerned about potential nutritional deficiencies and metabolic implications.\n\n**Medical History Needed:**\n• Any gastrointestinal symptoms (nausea, bloating, changes in appetite)?\n• Recent weight changes?\n• Current medications that might affect nutrition?\n• Any dietary restrictions or allergies?\n\n**Clinical Concern**: Poor nutrition can lead to micronutrient deficiencies, metabolic dysfunction, and increased disease risk. Please describe your current eating patterns and any challenges you're facing.",
            
            'Activity': f"**Physical Activity Assessment**: I've detected decreased physical activity levels, which raises medical concerns about cardiovascular deconditioning and metabolic health.\n\n**Clinical Evaluation:**\n• Any recent injuries or physical limitations?\n• Cardiovascular symptoms during activity (chest pain, shortness of breath)?\n• Joint pain or musculoskeletal issues?\n• Fatigue or energy level changes?\n\n**Medical Significance**: Sedentary lifestyle increases risk of cardiovascular disease, diabetes, and musculoskeletal disorders. Please share any physical limitations or symptoms I should consider in my recommendations.",
            
            'Stress': f"**Stress Management Consultation**: Our neuromorphic analysis shows elevated stress patterns. From a medical perspective, chronic stress can have serious physiological consequences.\n\n**Symptom Assessment:**\n• Physical symptoms (headaches, muscle tension, gastrointestinal issues)?\n• Sleep disturbances or appetite changes?\n• Cardiovascular symptoms (palpitations, chest tightness)?\n• Cognitive symptoms (concentration, memory issues)?\n\n**Medical Concern**: Chronic stress activates the hypothalamic-pituitary-adrenal axis, leading to elevated cortisol and potential health complications. Please describe your stress symptoms so I can provide appropriate medical interventions."
        }
        
        message = proactive_messages.get(alert['type'], 
            f"**Medical Alert**: I've detected significant changes in your {alert['type'].lower()} patterns that require clinical assessment. Please describe your current symptoms and any concerns you may have.")
        
        self.add_message(user_id, 'assistant', message, alert_triggered=True)
    
    def generate_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """
        Generate AI response based on user input and health context.
        In production, this would call actual LLM APIs.
        """
        user_input_lower = user_input.lower()
        
        # Analyze user input for key topics
        if any(word in user_input_lower for word in ['sleep', 'tired', 'insomnia', 'rest']):
            return self._generate_sleep_response(user_input, health_data)
        elif any(word in user_input_lower for word in ['diet', 'nutrition', 'food', 'eating']):
            return self._generate_diet_response(user_input, health_data)
        elif any(word in user_input_lower for word in ['exercise', 'activity', 'workout', 'fitness']):
            return self._generate_activity_response(user_input, health_data)
        elif any(word in user_input_lower for word in ['stress', 'anxiety', 'worried', 'overwhelmed']):
            return self._generate_stress_response(user_input, health_data)
        elif any(word in user_input_lower for word in ['trend', 'analysis', 'pattern']):
            return self._generate_trend_response(health_data)
        else:
            return self._generate_general_response(user_input, health_data)
    
    def _generate_sleep_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """Generate medical sleep consultation response"""
        base_response = """**Sleep Medicine Consultation**

Based on your concerns, I'll provide a comprehensive sleep assessment and medical recommendations:

**Clinical Sleep Hygiene Protocol:**
• **Circadian Regulation**: Maintain consistent sleep-wake cycles (within 30 minutes daily)
• **Sleep Environment**: Temperature 65-68°F, darkness, noise control
• **Pre-sleep Routine**: No screens 1-2 hours before bed (blue light disrupts melatonin)
• **Pharmacological Considerations**: Avoid caffeine 6-8 hours before sleep, alcohol 3 hours before

**Medical Sleep Interventions:**
• **Relaxation Techniques**: Progressive muscle relaxation, 4-7-8 breathing
• **Supplementation**: Melatonin 0.5-3mg (consult for timing), Magnesium glycinate 200-400mg
• **Behavioral Therapy**: Cognitive Behavioral Therapy for Insomnia (CBT-I) - gold standard treatment"""

        if health_data and len(health_data) >= 3:
            recent_sleep = [entry['sleep'] for entry in health_data[-3:]]
            avg_sleep = sum(recent_sleep) / len(recent_sleep)
            
            if avg_sleep < 6:
                base_response += f"\n\n**Clinical Assessment**: Your recent average of {avg_sleep:.1f} hours indicates **sleep deprivation**. This can lead to:\n• Impaired immune function\n• Cardiovascular stress\n• Cognitive dysfunction\n• Metabolic dysregulation\n\n**Medical Priority**: Immediate intervention required."
            elif avg_sleep > 9:
                base_response += f"\n\n**Clinical Assessment**: Your average of {avg_sleep:.1f} hours may indicate **hypersomnia**. Consider evaluation for:\n• Sleep apnea\n• Depression\n• Medication side effects\n• Underlying medical conditions"
            else:
                base_response += f"\n\n**Clinical Assessment**: Your {avg_sleep:.1f} hour average falls within normal range (7-9 hours). Continue current sleep hygiene practices."
        
        base_response += "\n\n**When to Seek Immediate Medical Attention:**\n• Sleep apnea symptoms (gasping, loud snoring)\n• Chronic insomnia >3 weeks\n• Daytime dysfunction affecting work/relationships\n• Depression or anxiety related to sleep\n\n**Follow-up**: Schedule sleep study if symptoms persist beyond 4 weeks of intervention."
        return base_response

    def _generate_diet_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """Generate medical nutritional consultation response"""
        base_response = """**Nutritional Medicine Consultation**

I'll provide evidence-based nutritional guidance and medical recommendations for optimal health:

**Clinical Nutrition Protocol:**
• **Macronutrient Distribution**: 45-65% carbohydrates (complex), 20-35% fats (omega-3 rich), 10-35% protein
• **Micronutrient Focus**: Vitamin D, B12, Iron, Magnesium, Zinc - essential for metabolic function
• **Hydration Requirements**: 35ml/kg body weight daily, increased with exercise/fever
• **Meal Timing**: 3 meals + 2 snacks, avoid >4 hour fasting periods for glucose stability

**Medical Dietary Interventions:**
• **Anti-inflammatory Foods**: Fatty fish, leafy greens, berries, nuts - reduce C-reactive protein
• **Glycemic Control**: Low GI foods, fiber 25-35g daily for insulin sensitivity
• **Cardiovascular Protection**: Mediterranean diet pattern, limited sodium <2300mg
• **Gut Microbiome**: Prebiotic foods, fermented products for digestive health"""

        if health_data and len(health_data) >= 3:
            recent_diet = [entry['diet'] for entry in health_data[-3:]]
            avg_diet = sum(recent_diet) / len(recent_diet)
            
            if avg_diet < 5:
                base_response += f"\n\n**Clinical Assessment**: Your nutritional score of {avg_diet:.1f}/10 indicates **significant dietary inadequacy**. Risk factors include:\n• Micronutrient deficiencies\n• Increased inflammation markers\n• Metabolic dysfunction\n• Compromised immune function\n\n**Immediate Intervention**: Comprehensive nutritional rehabilitation required."
            elif avg_diet >= 7:
                base_response += f"\n\n**Clinical Assessment**: Excellent nutritional compliance at {avg_diet:.1f}/10. Continue current dietary pattern with focus on:\n• Maintaining nutrient density\n• Optimizing meal timing\n• Monitoring biomarkers"
            else:
                base_response += f"\n\n**Clinical Assessment**: Moderate nutritional quality at {avg_diet:.1f}/10. Target improvements:\n• Increase vegetable/fruit servings\n• Optimize protein distribution\n• Reduce processed food intake"
        
        base_response += "\n\n**Medical Monitoring**: Consider laboratory assessment of:\n• Comprehensive metabolic panel\n• Lipid profile\n• Vitamin D, B12 levels\n• Inflammatory markers (CRP, ESR)\n\n**Specialist Referral**: Consider registered dietitian consultation for personalized medical nutrition therapy."
        return base_response

    def _generate_activity_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """Generate medical activity consultation response"""
        base_response = """**Exercise Medicine Consultation**

I'll provide evidence-based physical activity recommendations from a clinical perspective:

**Medical Exercise Prescription:**
• **Cardiovascular Training**: 150 minutes moderate intensity or 75 minutes vigorous weekly
• **Resistance Training**: 2-3 sessions per week, major muscle groups
• **Flexibility/Mobility**: Daily stretching, focus on problem areas
• **Progressive Overload**: Gradual increase in intensity to prevent injury

**Clinical Benefits:**
• **Cardiovascular**: Reduced blood pressure, improved lipid profile
• **Metabolic**: Enhanced insulin sensitivity, glucose control
• **Musculoskeletal**: Increased bone density, muscle mass preservation
• **Neurological**: Improved cognitive function, mood regulation"""

        if health_data and len(health_data) >= 3:
            recent_activity = [entry['activity'] for entry in health_data[-3:]]
            avg_activity = sum(recent_activity) / len(recent_activity)
            
            if avg_activity < 4:
                base_response += f"\n\n**Clinical Assessment**: Activity level of {avg_activity:.1f}/10 indicates **sedentary lifestyle**. Health risks include:\n• Cardiovascular deconditioning\n• Metabolic syndrome risk\n• Musculoskeletal weakness\n• Mental health impact\n\n**Medical Recommendation**: Start with 10-15 minutes daily walking, progress gradually."
            elif avg_activity >= 7:
                base_response += f"\n\n**Clinical Assessment**: Excellent activity level at {avg_activity:.1f}/10. Maintain current program with focus on:\n• Exercise variety to prevent overuse\n• Recovery periods\n• Injury prevention strategies"
            else:
                base_response += f"\n\n**Clinical Assessment**: Moderate activity at {avg_activity:.1f}/10. Recommendations:\n• Increase frequency/duration gradually\n• Add resistance training\n• Monitor for exercise tolerance"
        
        base_response += "\n\n**Medical Clearance**: Consult physician before starting if you have:\n• Cardiovascular disease\n• Diabetes with complications\n• Joint/bone disorders\n• Previous exercise-related injuries\n\n**Warning Signs**: Stop exercise and seek medical attention for chest pain, severe shortness of breath, dizziness, or irregular heartbeat."
        return base_response

    def _generate_stress_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """Generate medical stress consultation response"""
        base_response = """**Stress Medicine Consultation**

From a medical perspective, I'll address your stress concerns with evidence-based interventions:

**Physiological Stress Response:**
• **Acute Stress**: Normal adaptive response, temporary cortisol elevation
• **Chronic Stress**: Prolonged HPA axis activation, systemic health impact
• **Allostatic Load**: Cumulative wear from repeated stress exposure

**Medical Stress Management:**
• **Pharmacological**: Consider magnesium, adaptogenic herbs, omega-3 supplements
• **Behavioral**: Mindfulness-based stress reduction (MBSR), cognitive behavioral therapy
• **Physiological**: Regular exercise, adequate sleep, nutrition optimization
• **Social**: Strong support networks, professional counseling if needed"""

        if health_data and len(health_data) >= 3:
            recent_stress = [entry['stress'] for entry in health_data[-3:]]
            avg_stress = sum(recent_stress) / len(recent_stress)
            
            if avg_stress > 7:
                base_response += f"\n\n**Clinical Assessment**: Stress level of {avg_stress:.1f}/10 indicates **high chronic stress**. Health consequences may include:\n• Hypertension, cardiovascular disease\n• Immune system suppression\n• Gastrointestinal disorders\n• Mental health deterioration\n\n**Urgent Intervention**: Immediate stress management strategies required."
            elif avg_stress < 4:
                base_response += f"\n\n**Clinical Assessment**: Stress level of {avg_stress:.1f}/10 indicates excellent stress management. Continue:\n• Current coping strategies\n• Preventive stress management\n• Regular self-assessment"
            else:
                base_response += f"\n\n**Clinical Assessment**: Moderate stress at {avg_stress:.1f}/10. Recommendations:\n• Implement daily stress reduction techniques\n• Address stress triggers\n• Monitor for escalation"
        
        base_response += "\n\n**Red Flags - Seek Immediate Medical Attention:**\n• Suicidal thoughts or self-harm ideation\n• Panic attacks with physical symptoms\n• Substance abuse as coping mechanism\n• Inability to function in daily activities\n\n**Follow-up**: Consider mental health professional referral for persistent stress >4 weeks."
        return base_response

    def _generate_trend_response(self, health_data: List[Dict] = None) -> str:
        """Generate response about health trends"""
        if not health_data or len(health_data) < 3:
            return """**Medical Data Analysis**

Insufficient data for comprehensive trend analysis. I need at least 3 days of data to provide meaningful clinical insights.

**Required Data Points:**
• Sleep pattern analysis (minimum 1 week for circadian rhythm assessment)
• Nutritional quality trends (minimum 3-5 days for dietary pattern recognition)
• Physical activity levels (minimum 1 week for baseline establishment)
• Stress pattern identification (minimum 3-7 days for trend recognition)

**Clinical Value**: Our SNN (Spiking Neural Network) system performs sophisticated temporal pattern analysis that can detect subtle health changes before they become clinically apparent. This enables proactive medical intervention.

Please continue entering your daily health metrics for comprehensive neuromorphic analysis and medical trend detection."""
        
        # Basic trend analysis
        metrics = ['sleep', 'diet', 'activity', 'stress']
        trends = {}
        
        for metric in metrics:
            values = [entry[metric] for entry in health_data[-7:]]  # Last 7 days
            if len(values) >= 2:
                trend = (values[-1] - values[0]) / len(values)
                trends[metric] = trend
        
        response = "**Medical Trend Analysis Report:**\n\n"
        
        for metric, trend in trends.items():
            if metric == 'stress':
                # For stress, negative trend is good
                if trend > 0.2:
                    status = "📈 **Increasing** (Clinical Concern)"
                    assessment = "Requires immediate intervention"
                elif trend < -0.2:
                    status = "📉 **Decreasing** (Positive)"
                    assessment = "Effective stress management"
                else:
                    status = "➡️ **Stable**"
                    assessment = "Monitor for changes"
            else:
                # For other metrics, positive trend is good
                if trend > 0.2:
                    status = "📈 **Improving** (Positive)"
                    assessment = "Continue current interventions"
                elif trend < -0.2:
                    status = "📉 **Declining** (Clinical Concern)"
                    assessment = "Requires medical attention"
                else:
                    status = "➡️ **Stable**"
                    assessment = "Maintain current status"
            
            response += f"**{metric.title()}**: {status}\n*Clinical Assessment*: {assessment}\n\n"
        
        response += "**Neuromorphic Analysis**: Our SNN system continuously monitors these patterns using biological neural network principles to detect concerning trends before they become clinically significant. This enables proactive medical intervention and optimized health outcomes."
        
        return response

    def _generate_general_response(self, user_input: str, health_data: List[Dict] = None) -> str:
        """Generate general medical consultation response"""
        return """**MedAssist - Comprehensive Medical Consultation**

I'm here to provide professional medical guidance and evidence-based healthcare recommendations. As your AI medical assistant, I offer:

**Clinical Services:**
• **Symptom Analysis**: Comprehensive assessment and differential diagnosis guidance
• **Medication Consultation**: Drug information, interactions, side effects, and contraindications
• **Treatment Planning**: Evidence-based therapeutic recommendations
• **Preventive Medicine**: Health optimization and disease prevention strategies
• **Chronic Disease Management**: Long-term care planning and monitoring

**Advanced AI Capabilities:**
• **Neuromorphic Health Monitoring**: Proactive alerts using SNN-based trend analysis
• **Personalized Medicine**: Tailored recommendations based on your health data patterns
• **Predictive Analytics**: Early warning systems for health deterioration
• **Integrated Care**: Combining reactive consultation with proactive monitoring

**Clinical Assessment Tools:**
• **7-Day Trend Analysis**: Continuous health pattern monitoring
• **Risk Stratification**: Identifying patients requiring immediate attention
• **Outcome Prediction**: Using machine learning for health trajectory forecasting

**How to Proceed:**
Please describe your specific health concerns, symptoms, or medical questions. Include:
• Symptom onset, duration, and severity
• Associated symptoms or triggers
• Current medications or treatments
• Medical history relevant to your concern

**Medical Disclaimer**: While I provide comprehensive medical information and clinical guidance, I am an AI assistant. For urgent medical situations, contact emergency services immediately. For definitive diagnosis and treatment, always consult with your licensed healthcare provider."""

    def clear_chat(self, user_id: int):
        """Clear all chat messages for user"""
        self.db_manager.clear_chat_messages(user_id)
        # Re-add welcome message
        self.initialize_chat(user_id)