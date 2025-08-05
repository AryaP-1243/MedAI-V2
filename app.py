from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
from snn_analyzer import SNNTrendAnalyzer
from chat_handler import ChatHandler
from health_data import HealthDataManager
from db_auth import DatabaseAuth
from db_health_data import DatabaseHealthDataManager
from advanced_ai_chat import AdvancedAIChatHandler
from simple_user_auth import SimpleUserAuth
from enhanced_medical_system import EnhancedMedicalSystem
from gamification_system import HealthGamificationSystem

# Page configuration
st.set_page_config(
    page_title="MedAssist - Advanced Health Intelligence",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize systems
if 'user_auth' not in st.session_state:
    try:
        st.session_state.user_auth = SimpleUserAuth()
    except Exception as e:
        # Fallback authentication without database
        st.session_state.user_auth = None

if 'medical_system' not in st.session_state:
    st.session_state.medical_system = EnhancedMedicalSystem()

if 'gamification' not in st.session_state:
    st.session_state.gamification = HealthGamificationSystem()

def main():
    # Handle authentication gracefully
    if st.session_state.user_auth is None:
        # Fallback authentication when database is unavailable
        show_fallback_auth()
        return
    
    # Simple Authentication Check
    if not st.session_state.user_auth.is_authenticated():
        st.session_state.user_auth.show_login_form()
        return
    
    # User is authenticated, show the app
    show_authenticated_app()

def show_fallback_auth():
    """Fallback authentication when database is unavailable"""
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <h1>🏥 MedAssist - Advanced Health Intelligence</h1>
        <p style="font-size: 1.2rem; color: #666;">Your AI-powered health monitoring platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("demo_access"):
        st.subheader("🚀 Demo Access")
        st.markdown("Experience the full power of MedAssist without registration")
        
        demo_username = st.text_input("Enter a demo username:", value="demo_user")
        
        if st.form_submit_button("🎯 Access Demo Platform", use_container_width=True):
            if demo_username:
                # Set demo session
                st.session_state.authenticated = True
                st.session_state.current_user = {'username': demo_username, 'id': 1}
                st.session_state.db_user_id = 1
                st.success(f"Welcome to MedAssist, {demo_username}!")
                st.rerun()
            else:
                st.error("Please enter a username")
    
    st.markdown("""
    ### 🎯 What You'll Experience:
    - **AI Symptom Analysis**: Get personalized medical recommendations
    - **Health Score Engine**: Track and improve your wellness metrics
    - **Mental Health Assistant**: Mood analysis and meditation guidance
    - **Food Analyzer**: Nutritional insights and meal recommendations
    - **Medication Checker**: Side effect analysis and drug interactions
    - **Medical Research**: Context-aware health information search
    - **Gamification**: Challenges, achievements, and wellness rewards
    """)



def show_authenticated_app():
    """Display main application for authenticated users"""
    # Initialize session state for authenticated users
    if 'health_data_manager' not in st.session_state:
        st.session_state.health_data_manager = DatabaseHealthDataManager()

    if 'snn_analyzer' not in st.session_state:
        st.session_state.snn_analyzer = SNNTrendAnalyzer()

    if 'chat_handler' not in st.session_state:
        st.session_state.chat_handler = AdvancedAIChatHandler()

    if 'current_alerts' not in st.session_state:
        st.session_state.current_alerts = []
    
    # Header with user info
    if st.session_state.user_auth:
        current_user = st.session_state.user_auth.get_current_user()
    else:
        current_user = st.session_state.get('current_user', {'username': 'Demo User'})
    
    # Main title
    st.title("🏥 MedAssist - Advanced Health Intelligence")
    st.markdown(f"*Welcome back, **{current_user['username']}** - Your AI-powered comprehensive health platform*")
    
    # Sidebar for navigation
    st.sidebar.title("🧠 Medical Intelligence Center")
    st.sidebar.markdown(f"👤 **User**: {current_user['username']}")
    
    if st.session_state.user_auth and st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.user_auth.logout()
    
    st.sidebar.markdown("---")
    
    # Comprehensive navigation menu
    page = st.sidebar.selectbox(
        "🎯 Choose Medical Service:",
        [
            "🏠 Advanced Dashboard",
            "🩺 AI Symptom Analyzer", 
            "📊 Health Score Engine",
            "🧠 Mental Health Assistant",
            "🧪 Food & Nutrition Analyzer", 
            "💊 Medication Checker",
            "🔍 Medical Research Assistant",
            "🎮 Health Gamification",
            "🤖 MedAssist AI Chat",
            "📈 Trend Analysis",
            "📝 Health Data Entry",
            "⚙️ System Overview"
        ]
    )
    
    # Show appropriate section based on selection
    user_id = st.session_state.get('db_user_id', 1)
    
    # Route to appropriate medical service
    if "Advanced Dashboard" in page:
        show_dashboard()
    elif "AI Symptom Analyzer" in page:
        st.session_state.medical_system.show_symptom_to_medicine_engine(user_id)
    elif "Health Score Engine" in page:
        st.session_state.medical_system.show_health_score_engine(user_id)
    elif "Mental Health Assistant" in page:
        st.session_state.medical_system.show_mental_health_assistant(user_id)
    elif "Food & Nutrition Analyzer" in page:
        st.session_state.medical_system.show_food_analyzer(user_id)
    elif "Medication Checker" in page:
        st.session_state.medical_system.show_side_effect_checker(user_id)
    elif "Medical Research Assistant" in page:
        st.session_state.medical_system.show_medical_search_assistant(user_id)
    elif "Health Gamification" in page:
        st.session_state.gamification.show_gamification_dashboard(user_id)
    elif "MedAssist AI Chat" in page:
        show_chat_interface()
    elif "Health Data Entry" in page:
        show_health_data_entry()
    elif "Trend Analysis" in page:
        show_trend_analysis()
    elif "System Overview" in page:
        show_system_overview()

def show_dashboard():
    st.header("🏥 Advanced Medical Intelligence Dashboard")
    st.markdown("*Your comprehensive AI-powered health monitoring and medical consultation platform*")
    
    # Get user ID
    user_id = st.session_state.get('db_user_id', 1)
    
    # Quick access medical services
    st.subheader("⚡ Quick Medical Services")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🩺 Symptom Analysis", use_container_width=True):
            st.session_state.quick_nav = "🩺 AI Symptom Analyzer"
            st.rerun()
        st.caption("AI-powered symptom analysis & medicine recommendations")
    
    with col2:
        if st.button("🧠 Mental Health", use_container_width=True):
            st.session_state.quick_nav = "🧠 Mental Health Assistant"
            st.rerun()
        st.caption("Mood analysis, meditation & wellness support")
    
    with col3:
        if st.button("🧪 Food Analysis", use_container_width=True):
            st.session_state.quick_nav = "🧪 Food & Nutrition Analyzer"
            st.rerun()
        st.caption("Nutritional insights & meal recommendations")
    
    with col4:
        if st.button("💊 Medication Check", use_container_width=True):
            st.session_state.quick_nav = "💊 Medication Checker"
            st.rerun()
        st.caption("Side effects & drug interaction analysis")
    
    st.markdown("---")
    
    # Health overview metrics
    st.subheader("📊 Health Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Check for proactive alerts
    health_data = st.session_state.health_data_manager.get_recent_data(user_id, 7)
    if len(health_data) >= 3:  # Need at least 3 days for trend analysis
        alerts = st.session_state.snn_analyzer.analyze_trends(health_data)
        st.session_state.current_alerts = alerts
        
        if alerts:
            st.error("🚨 **Proactive Health Alert Detected!**")
            for alert in alerts:
                st.warning(f"**{alert['type']}**: {alert['message']}")
                if st.button(f"Chat about {alert['type'].lower()}", key=f"chat_btn_{alert['type']}"):
                    st.session_state.chat_handler.add_proactive_message(user_id, alert)
                    st.rerun()
    
    # Recent metrics overview
    col1, col2, col3, col4 = st.columns(4)
    
    recent_data = st.session_state.health_data_manager.get_latest_entry(user_id)
    if recent_data:
        with col1:
            st.metric("Sleep Hours", f"{recent_data['sleep']:.1f}h", 
                     delta=st.session_state.health_data_manager.get_trend_delta(user_id, 'sleep'))
        with col2:
            st.metric("Diet Score", f"{recent_data['diet']}/10",
                     delta=st.session_state.health_data_manager.get_trend_delta(user_id, 'diet'))
        with col3:
            st.metric("Activity Level", f"{recent_data['activity']}/10",
                     delta=st.session_state.health_data_manager.get_trend_delta(user_id, 'activity'))
        with col4:
            st.metric("Stress Level", f"{recent_data['stress']}/10",
                     delta=st.session_state.health_data_manager.get_trend_delta(user_id, 'stress'))
    
    # Quick trend visualization
    if len(health_data) > 1:
        st.subheader("7-Day Health Trends")
        fig = create_trend_chart(health_data)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add more health data entries to see trend analysis.")

def show_health_data_entry():
    st.header("📝 Advanced Health Metrics Input")
    st.markdown("Enter your daily health metrics to power our AI-driven trend analysis and proactive monitoring.")
    
    # Get database user ID
    user_id = st.session_state.db_user_id
    
    with st.form("health_data_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Physical Metrics")
            sleep_hours = st.slider("Sleep Hours", 0.0, 12.0, 7.5, 0.5,
                                   help="Hours of sleep you got last night")
            activity_level = st.slider("Activity Level", 1, 10, 5,
                                     help="Rate your physical activity (1=Sedentary, 10=Very Active)")
        
        with col2:
            st.subheader("Wellness Metrics")
            diet_quality = st.slider("Diet Quality", 1, 10, 6,
                                    help="Rate your diet quality (1=Poor, 10=Excellent)")
            stress_level = st.slider("Stress Level", 1, 10, 5,
                                   help="Rate your stress level (1=Very Relaxed, 10=Very Stressed)")
        
        # Optional notes
        notes = st.text_area("Additional Notes (Optional)",
                           placeholder="Any symptoms, mood changes, or other observations...")
        
        submitted = st.form_submit_button("Save Health Data", type="primary")
        
        if submitted:
            entry = {
                'date': datetime.now().date(),
                'sleep': sleep_hours,
                'diet': diet_quality,
                'activity': activity_level,
                'stress': stress_level,
                'notes': notes
            }
            
            success = st.session_state.health_data_manager.add_entry(user_id, entry)
            if success:
                st.success("✅ Health data saved successfully!")
                
                # Run immediate trend analysis
                recent_data = st.session_state.health_data_manager.get_recent_data(user_id, 7)
                if len(recent_data) >= 3:
                    alerts = st.session_state.snn_analyzer.analyze_trends(recent_data)
                    if alerts:
                        st.info("🔍 New trends detected! Check the Dashboard for alerts.")
                
                st.rerun()
            else:
                st.error("Data for today already exists. Please edit existing entry or try again tomorrow.")

def show_trend_analysis():
    st.header("📈 SNN-Based Trend Analysis")
    st.markdown("Neuromorphic analysis of your health patterns using Spiking Neural Networks")
    
    health_data = st.session_state.health_data_manager.get_recent_data(30)  # Last 30 days
    
    if len(health_data) < 3:
        st.warning("⚠️ Need at least 3 days of data for meaningful trend analysis.")
        return
    
    # Analysis controls
    col1, col2 = st.columns([2, 1])
    with col1:
        analysis_period = st.selectbox("Analysis Period", [7, 14, 30], index=0)
    with col2:
        if st.button("Run SNN Analysis", type="primary"):
            with st.spinner("Running neuromorphic analysis..."):
                # Simulate SNN processing time
                import time
                time.sleep(2)
                st.success("✅ Analysis complete!")
    
    # Get data for selected period
    period_data = st.session_state.health_data_manager.get_recent_data(analysis_period)
    
    # SNN Analysis Results
    st.subheader("🧠 SNN Analysis Results")
    
    if len(period_data) >= 3:
        analysis_results = st.session_state.snn_analyzer.detailed_analysis(period_data)
        
        # Display trend scores
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            score = analysis_results['sleep']['trend_score']
            st.metric("Sleep Trend", f"{score:.2f}", 
                     delta=f"{'Improving' if score > 0 else 'Declining' if score < 0 else 'Stable'}")
        with col2:
            score = analysis_results['diet']['trend_score']
            st.metric("Diet Trend", f"{score:.2f}",
                     delta=f"{'Improving' if score > 0 else 'Declining' if score < 0 else 'Stable'}")
        with col3:
            score = analysis_results['activity']['trend_score']
            st.metric("Activity Trend", f"{score:.2f}",
                     delta=f"{'Improving' if score > 0 else 'Declining' if score < 0 else 'Stable'}")
        with col4:
            score = analysis_results['stress']['trend_score']
            st.metric("Stress Trend", f"{score:.2f}",
                     delta=f"{'Improving' if score < 0 else 'Worsening' if score > 0 else 'Stable'}")
        
        # Detailed visualizations
        st.subheader("📊 Detailed Trend Visualization")
        fig = create_detailed_trend_chart(period_data, analysis_results)
        st.plotly_chart(fig, use_container_width=True)
        
        # SNN Technical Details
        with st.expander("🔬 SNN Technical Details"):
            st.markdown("""
            **Spiking Neural Network Analysis:**
            - **Architecture**: Leaky Integrate-and-Fire (LIF) neurons
            - **Encoding**: Rate encoding for continuous health metrics
            - **Temporal Window**: 7-day sliding window analysis
            - **Spike Processing**: Surrogate gradient training for trend detection
            - **Output**: Health trend scores ranging from -1 (declining) to +1 (improving)
            """)
            
            # Show simulated spike patterns
            st.markdown("**Simulated Spike Patterns:**")
            spike_fig = create_spike_pattern_visualization(period_data)
            st.plotly_chart(spike_fig, use_container_width=True)

def show_chat_interface():
    st.header("🤖 MedAssist - Advanced AI Medical Assistant")
    st.markdown("Sophisticated medical consultation powered by Gemini AI with real-time health intelligence")
    
    # Get database user ID
    user_id = st.session_state.db_user_id
    
    # Initialize chat for user
    st.session_state.chat_handler.initialize_chat(user_id)
    
    # Check for active alerts
    if st.session_state.current_alerts:
        st.info("💡 **Proactive Mode**: The system has detected health trends that may need attention.")
    
    # Chat history display
    chat_container = st.container()
    with chat_container:
        messages = st.session_state.chat_handler.get_messages(user_id)
        for message in messages:
            if message['role'] == 'user':
                with st.chat_message("user"):
                    st.write(message['content'])
            else:
                with st.chat_message("assistant"):
                    st.write(message['content'])
                    if message.get('alert_triggered'):
                        st.caption("🔍 *This message was triggered by trend analysis*")
    
    # Chat input
    user_input = st.chat_input("Ask about your health or describe symptoms...")
    
    if user_input:
        # Add user message
        st.session_state.chat_handler.add_message(user_id, "user", user_input)
        
        # Generate AI response using advanced Gemini system
        with st.spinner("🧠 MedAssist AI is analyzing your query with advanced medical intelligence..."):
            # Get recent health data for context
            health_data = st.session_state.health_data_manager.get_recent_data(user_id, 7)
            response = st.session_state.chat_handler.generate_response(user_input, user_id, health_data)
            st.session_state.chat_handler.add_message(user_id, "assistant", response)
        
        st.rerun()
    
    # Quick action buttons
    st.subheader("Quick Medical Consultations")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💤 Sleep Disorders"):
            st.session_state.chat_handler.add_message(user_id, "user", "I'm experiencing sleep disturbances and need medical guidance.")
            st.rerun()
    with col2:
        if st.button("🍎 Nutritional Medicine"):
            st.session_state.chat_handler.add_message(user_id, "user", "I need medical advice on nutrition and dietary interventions based on my health data.")
            st.rerun()
    with col3:
        if st.button("🏃 Exercise Medicine"):
            st.session_state.chat_handler.add_message(user_id, "user", "Please provide medical guidance on physical activity and exercise prescription.")
            st.rerun()

def show_system_overview():
    st.header("⚙️ Advanced System Architecture")
    st.markdown("Understanding the sophisticated AI-powered health monitoring platform")
    
    # System Architecture
    st.subheader("🏗️ Advanced System Architecture")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Enhanced Data Flow:**
        1. **Firebase Authentication** → Secure multi-provider login
        2. **Health Data Input** → Advanced metrics collection
        3. **SNN Processing** → Neuromorphic pattern analysis
        4. **Gemini AI Integration** → Sophisticated medical consultation
        5. **Proactive Intelligence** → Predictive health alerts
        """)
    
    with col2:
        st.markdown("""
        **Sophisticated Components:**
        - **Firebase Auth**: Google/Magic Link authentication
        - **Gemini AI**: Advanced medical reasoning
        - **PostgreSQL**: Persistent data architecture
        - **Neuromorphic SNN**: Brain-inspired analytics
        - **Real-time Intelligence**: Proactive health monitoring
        """)
    
    # Current Status
    st.subheader("📊 Advanced System Analytics")
    
    # Get database user ID
    user_id = st.session_state.db_user_id
    
    health_data = st.session_state.health_data_manager.get_all_data(user_id)
    total_entries = len(health_data)
    
    # Calculate days tracked with proper date handling
    if health_data:
        dates = []
        for entry in health_data:
            if 'created_at' in entry:
                date_val = entry['created_at'].date() if hasattr(entry['created_at'], 'date') else entry['created_at']
            else:
                date_val = entry['date']
            dates.append(date_val)
        
        if dates:
            min_date = min(dates)
            days_tracked = (datetime.now().date() - min_date).days + 1
        else:
            days_tracked = 0
    else:
        days_tracked = 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Entries", total_entries)
    with col2:
        st.metric("Days Tracked", days_tracked)
    with col3:
        st.metric("Active Alerts", len(st.session_state.current_alerts))
    with col4:
        try:
            chat_analytics = st.session_state.chat_handler.get_chat_analytics(user_id)
            st.metric("AI Interactions", chat_analytics['total_messages'])
        except:
            st.metric("AI Interactions", 0)
    
    # Data Summary
    if health_data:
        st.subheader("📈 Data Summary")
        # Convert to display-friendly format
        display_data = []
        for entry in health_data:
            row = {
                'Date': entry['created_at'].date() if 'created_at' in entry and hasattr(entry['created_at'], 'date') else entry.get('date', 'N/A'),
                'Sleep': entry['sleep'],
                'Diet': entry['diet'],
                'Activity': entry['activity'],
                'Stress': entry['stress'],
                'Notes': entry.get('notes', '')
            }
            display_data.append(row)
        
        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True)
    
    # Integration Vision
    st.subheader("🚀 Integration Vision")
    st.markdown("""
    **The Future of Proactive Healthcare:**
    
    This prototype demonstrates the integration of two powerful AI paradigms:
    
    1. **Reactive AI (Traditional)**: Responds to user queries and symptoms
    2. **Proactive AI (Neuromorphic)**: Predicts health trends before symptoms appear
    
    **Integration Benefits:**
    - Early intervention through trend detection
    - Contextual AI responses based on personal health patterns
    - Continuous learning from user interactions
    - Seamless transition between proactive alerts and reactive support
    
    **Next Steps for Production:**
    - Firebase integration for cloud storage
    - Advanced SNN architectures with real neural training
    - ML model deployment for scalable trend analysis
    - Enhanced security and privacy measures
    - Integration with wearable devices and health APIs
    """)

def create_trend_chart(health_data):
    """Create a multi-metric trend chart"""
    if not health_data:
        return None
    
    # Handle both database format (with created_at) and session format (with date)  
    data_for_df = []
    for entry in health_data:
        row = {
            'sleep': entry['sleep'],
            'diet': entry['diet'], 
            'activity': entry['activity'],
            'stress': entry['stress']
        }
        
        if 'created_at' in entry:
            row['date'] = entry['created_at'].date() if hasattr(entry['created_at'], 'date') else entry['created_at']
        else:
            row['date'] = entry['date']
            
        data_for_df.append(row)
    
    df = pd.DataFrame(data_for_df)
    df['date'] = pd.to_datetime(df['date'])
    
    fig = go.Figure()
    
    # Add traces for each metric
    fig.add_trace(go.Scatter(x=df['date'], y=df['sleep'], name='Sleep (hours)', line=dict(color='blue')))
    fig.add_trace(go.Scatter(x=df['date'], y=df['diet'], name='Diet Quality', line=dict(color='green')))
    fig.add_trace(go.Scatter(x=df['date'], y=df['activity'], name='Activity Level', line=dict(color='orange')))
    fig.add_trace(go.Scatter(x=df['date'], y=df['stress'], name='Stress Level', line=dict(color='red')))
    
    fig.update_layout(
        title="Health Metrics Trends",
        xaxis_title="Date",
        yaxis_title="Score/Hours",
        hovermode='x unified'
    )
    
    return fig

def create_detailed_trend_chart(health_data, analysis_results):
    """Create detailed trend visualization with SNN analysis"""
    df = pd.DataFrame(health_data)
    df['date'] = pd.to_datetime(df['date'])
    
    fig = go.Figure()
    
    # Add actual data
    metrics = ['sleep', 'diet', 'activity', 'stress']
    colors = ['blue', 'green', 'orange', 'red']
    
    for metric, color in zip(metrics, colors):
        fig.add_trace(go.Scatter(
            x=df['date'], 
            y=df[metric], 
            name=f'{metric.title()} (Actual)',
            line=dict(color=color, width=2)
        ))
        
        # Add trend line
        trend_score = analysis_results[metric]['trend_score']
        trend_values = analysis_results[metric]['predicted_values']
        
        fig.add_trace(go.Scatter(
            x=df['date'], 
            y=trend_values, 
            name=f'{metric.title()} (SNN Trend)',
            line=dict(color=color, dash='dash', width=1),
            opacity=0.7
        ))
    
    fig.update_layout(
        title="SNN-Enhanced Trend Analysis",
        xaxis_title="Date",
        yaxis_title="Score/Hours",
        hovermode='x unified'
    )
    
    return fig

def create_spike_pattern_visualization(health_data):
    """Create a visualization of simulated SNN spike patterns"""
    # Simulate spike patterns for demonstration
    np.random.seed(42)  # For reproducible results
    
    fig = go.Figure()
    
    metrics = ['Sleep', 'Diet', 'Activity', 'Stress']
    colors = ['blue', 'green', 'orange', 'red']
    
    for i, (metric, color) in enumerate(zip(metrics, colors)):
        # Generate simulated spike trains
        time_steps = np.arange(0, 100, 1)
        spike_times = np.random.choice(time_steps, size=20, replace=False)
        spike_values = np.ones(len(spike_times)) * (i + 1)
        
        fig.add_trace(go.Scatter(
            x=spike_times,
            y=spike_values,
            mode='markers',
            name=f'{metric} Spikes',
            marker=dict(color=color, size=8, symbol='line-ns')
        ))
    
    fig.update_layout(
        title="Simulated SNN Spike Patterns",
        xaxis_title="Time Steps",
        yaxis_title="Neuron Layer",
        yaxis=dict(tickvals=[1, 2, 3, 4], ticktext=metrics)
    )
    
    return fig

if __name__ == "__main__":
    main()

