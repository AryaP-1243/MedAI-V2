import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
from typing import Dict, List, Optional

class HealthGamificationSystem:
    def __init__(self):
        self.achievements = {
            "🌟 First Step": {"description": "Complete your first health check-in", "points": 10},
            "💧 Hydration Hero": {"description": "Drink 8+ glasses of water for 3 days", "points": 50},
            "🏃 Exercise Enthusiast": {"description": "Exercise 30+ minutes for 7 days", "points": 100},
            "😴 Sleep Champion": {"description": "Get 7+ hours sleep for 5 days", "points": 75},
            "🥗 Nutrition Navigator": {"description": "Log healthy meals for 10 days", "points": 150},
            "🧘 Mindfulness Master": {"description": "Complete 5 meditation sessions", "points": 80},
            "💪 Streak Superstar": {"description": "Maintain 14-day wellness streak", "points": 200},
            "🎯 Health Score Hero": {"description": "Achieve 80+ health score 5 times", "points": 120},
            "📊 Data Devotee": {"description": "Track health data for 30 days", "points": 300},
            "🏆 Wellness Warrior": {"description": "Earn 1000 total points", "points": 500}
        }
        
        self.daily_challenges = [
            {"name": "💧 Hydration Challenge", "task": "Drink 8 glasses of water", "points": 10},
            {"name": "🏃 Move More", "task": "Exercise for 30 minutes", "points": 15},
            {"name": "🥗 Healthy Eating", "task": "Eat 5 servings of fruits/vegetables", "points": 20},
            {"name": "😴 Sleep Well", "task": "Get 7+ hours of sleep", "points": 15},
            {"name": "🧘 Mindful Moment", "task": "Complete 10-minute meditation", "points": 12},
            {"name": "📝 Journal Entry", "task": "Write about your health goals", "points": 8},
            {"name": "🚶 Step Counter", "task": "Take 8000+ steps", "points": 10},
            {"name": "🍎 Healthy Snack", "task": "Choose fruits over processed snacks", "points": 5}
        ]
    
    def initialize_user_gamification(self, user_id: int):
        """Initialize gamification data for user"""
        if f'gamification_{user_id}' not in st.session_state:
            st.session_state[f'gamification_{user_id}'] = {
                'total_points': 0,
                'level': 1,
                'achievements_earned': [],
                'daily_streaks': {},
                'completed_challenges': [],
                'last_activity': None,
                'weekly_points': 0,
                'monthly_points': 0
            }
    
    def show_gamification_dashboard(self, user_id: int):
        """Display comprehensive gamification dashboard"""
        self.initialize_user_gamification(user_id)
        user_data = st.session_state[f'gamification_{user_id}']
        
        st.header("🎮 Health Gamification Center")
        st.markdown("*Level up your health journey with challenges, achievements, and rewards!*")
        
        # Progress Overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            level = self.calculate_level(user_data['total_points'])
            st.metric("🏆 Current Level", level)
            
            # Level progress bar
            points_for_current_level = (level - 1) * 100
            points_for_next_level = level * 100
            progress = (user_data['total_points'] - points_for_current_level) / 100
            st.progress(min(1.0, progress))
            st.caption(f"Progress to Level {level + 1}")
        
        with col2:
            st.metric("⭐ Total Points", user_data['total_points'])
        
        with col3:
            st.metric("🏅 Achievements", len(user_data['achievements_earned']))
        
        with col4:
            current_streak = self.calculate_current_streak(user_data)
            st.metric("🔥 Current Streak", f"{current_streak} days")
        
        # Tabs for different gamification features
        tab1, tab2, tab3, tab4 = st.tabs(["🎯 Daily Challenges", "🏅 Achievements", "📊 Leaderboard", "🎁 Rewards"])
        
        with tab1:
            self.show_daily_challenges(user_id, user_data)
        
        with tab2:
            self.show_achievements(user_id, user_data)
        
        with tab3:
            self.show_leaderboard(user_id)
        
        with tab4:
            self.show_rewards_system(user_id, user_data)
    
    def show_daily_challenges(self, user_id: int, user_data: Dict):
        """Display and manage daily challenges"""
        st.subheader("🎯 Today's Wellness Challenges")
        
        # Get today's challenges (3 random challenges per day)
        import random
        today = datetime.now().strftime('%Y-%m-%d')
        
        if f'daily_challenges_{today}' not in st.session_state:
            st.session_state[f'daily_challenges_{today}'] = random.sample(self.daily_challenges, 3)
        
        today_challenges = st.session_state[f'daily_challenges_{today}']
        
        for i, challenge in enumerate(today_challenges):
            challenge_key = f"{today}_{challenge['name']}"
            is_completed = challenge_key in user_data['completed_challenges']
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                status = "✅ Completed" if is_completed else "⏳ In Progress"
                st.markdown(f"**{challenge['name']}**: {challenge['task']} - {status}")
            
            with col2:
                st.markdown(f"**{challenge['points']} pts**")
            
            with col3:
                if not is_completed:
                    if st.button("Complete", key=f"complete_{i}"):
                        self.complete_challenge(user_id, challenge, challenge_key)
                        st.rerun()
                else:
                    st.markdown("🎉 Done!")
        
        # Challenge statistics
        completed_today = sum(1 for challenge in today_challenges 
                            if f"{today}_{challenge['name']}" in user_data['completed_challenges'])
        
        st.progress(completed_today / len(today_challenges))
        st.caption(f"Completed {completed_today}/{len(today_challenges)} challenges today")
        
        if completed_today == len(today_challenges):
            st.success("🎉 All daily challenges completed! Bonus +25 points!")
            if f'bonus_{today}' not in user_data.get('daily_bonuses', []):
                self.award_points(user_id, 25, "Daily Challenge Completion Bonus")
    
    def show_achievements(self, user_id: int, user_data: Dict):
        """Display achievement system"""
        st.subheader("🏅 Achievement Gallery")
        
        for achievement_name, achievement_data in self.achievements.items():
            is_earned = achievement_name in user_data['achievements_earned']
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                status = "🏆 EARNED" if is_earned else "🔒 Locked"
                opacity = "1.0" if is_earned else "0.5"
                st.markdown(
                    f'<div style="opacity: {opacity}"><strong>{achievement_name}</strong>: {achievement_data["description"]}</div>', 
                    unsafe_allow_html=True
                )
            
            with col2:
                st.markdown(f"**{achievement_data['points']} pts**")
            
            with col3:
                if is_earned:
                    st.markdown("✅ Earned")
                else:
                    progress = self.check_achievement_progress(user_id, achievement_name, user_data)
                    if progress > 0:
                        st.progress(progress)
                    else:
                        st.markdown("⏳ In Progress")
    
    def show_leaderboard(self, user_id: int):
        """Display leaderboard (simulated for demo)"""
        st.subheader("📊 Community Leaderboard")
        
        # Simulated leaderboard data
        leaderboard_data = [
            {"rank": 1, "username": "HealthHero2025", "points": 2850, "level": 29},
            {"rank": 2, "username": "WellnessWarrior", "points": 2650, "level": 27},
            {"rank": 3, "username": "FitnessFanatic", "points": 2400, "level": 24},
            {"rank": 4, "username": "MindfulMover", "points": 2200, "level": 22},
            {"rank": 5, "username": "HealthyHabits", "points": 2000, "level": 20},
        ]
        
        # Add current user
        current_user_data = st.session_state.get(f'gamification_{user_id}', {})
        current_user_points = current_user_data.get('total_points', 0)
        current_user_level = self.calculate_level(current_user_points)
        
        current_user = st.session_state.get('current_user', {})
        username = current_user.get('username', 'You')
        
        leaderboard_data.append({
            "rank": 6, 
            "username": f"{username} (You)", 
            "points": current_user_points, 
            "level": current_user_level
        })
        
        df = pd.DataFrame(leaderboard_data)
        
        for _, row in df.iterrows():
            is_current_user = "(You)" in str(row['username'])
            bgcolor = "#e3f2fd" if is_current_user else "transparent"
            
            st.markdown(
                f"""
                <div style="background-color: {bgcolor}; padding: 10px; margin: 5px; border-radius: 5px;">
                    <strong>#{row['rank']}</strong> {row['username']} - 
                    <strong>{row['points']}</strong> points (Level {row['level']})
                </div>
                """, 
                unsafe_allow_html=True
            )
    
    def show_rewards_system(self, user_id: int, user_data: Dict):
        """Display rewards and redemption system"""
        st.subheader("🎁 Rewards & Benefits")
        
        rewards = [
            {"name": "📊 Advanced Analytics", "cost": 500, "description": "Unlock detailed health insights"},
            {"name": "🎨 Custom Themes", "cost": 300, "description": "Personalize your dashboard"},
            {"name": "📱 Mobile App Access", "cost": 1000, "description": "Premium mobile features"},
            {"name": "👨‍⚕️ Doctor Consultation", "cost": 2000, "description": "Free 30-min consultation"},
            {"name": "🧬 DNA Health Report", "cost": 5000, "description": "Personalized genetic insights"},
        ]
        
        current_points = user_data['total_points']
        
        for reward in rewards:
            can_afford = current_points >= reward['cost']
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                opacity = "1.0" if can_afford else "0.6"
                st.markdown(
                    f'<div style="opacity: {opacity}"><strong>{reward["name"]}</strong>: {reward["description"]}</div>',
                    unsafe_allow_html=True
                )
            
            with col2:
                st.markdown(f"**{reward['cost']} pts**")
            
            with col3:
                if can_afford:
                    if st.button("Redeem", key=f"redeem_{reward['name']}"):
                        st.success(f"🎉 {reward['name']} redeemed!")
                        user_data['total_points'] -= reward['cost']
                        st.rerun()
                else:
                    needed = reward['cost'] - current_points
                    st.caption(f"Need {needed} more")
    
    def complete_challenge(self, user_id: int, challenge: Dict, challenge_key: str):
        """Complete a daily challenge"""
        user_data = st.session_state[f'gamification_{user_id}']
        
        if challenge_key not in user_data['completed_challenges']:
            user_data['completed_challenges'].append(challenge_key)
            self.award_points(user_id, challenge['points'], f"Challenge: {challenge['name']}")
            
            # Check for achievements
            self.check_and_award_achievements(user_id)
            
            st.success(f"🎉 Challenge completed! +{challenge['points']} points!")
    
    def award_points(self, user_id: int, points: int, reason: str):
        """Award points to user"""
        user_data = st.session_state[f'gamification_{user_id}']
        user_data['total_points'] += points
        user_data['last_activity'] = datetime.now().isoformat()
        
        # Level up check
        old_level = self.calculate_level(user_data['total_points'] - points)
        new_level = self.calculate_level(user_data['total_points'])
        
        if new_level > old_level:
            st.balloons()
            st.success(f"🎉 LEVEL UP! You are now Level {new_level}!")
    
    def calculate_level(self, points: int) -> int:
        """Calculate user level based on points"""
        return max(1, points // 100 + 1)
    
    def calculate_current_streak(self, user_data: Dict) -> int:
        """Calculate current activity streak"""
        # Simplified streak calculation
        return len(user_data.get('completed_challenges', [])) // 3
    
    def check_achievement_progress(self, user_id: int, achievement_name: str, user_data: Dict) -> float:
        """Check progress towards specific achievement"""
        # Simplified progress calculation
        if "First Step" in achievement_name:
            return 1.0 if user_data['total_points'] > 0 else 0.0
        elif "Hydration Hero" in achievement_name:
            # Count water-related challenges
            water_challenges = sum(1 for challenge in user_data['completed_challenges'] 
                                 if 'Hydration' in challenge)
            return min(1.0, water_challenges / 3)
        elif "Exercise Enthusiast" in achievement_name:
            exercise_challenges = sum(1 for challenge in user_data['completed_challenges'] 
                                    if 'Move' in challenge or 'Exercise' in challenge)
            return min(1.0, exercise_challenges / 7)
        else:
            return 0.0
    
    def check_and_award_achievements(self, user_id: int):
        """Check and award any earned achievements"""
        user_data = st.session_state[f'gamification_{user_id}']
        
        for achievement_name, achievement_data in self.achievements.items():
            if achievement_name not in user_data['achievements_earned']:
                if self.check_achievement_progress(user_id, achievement_name, user_data) >= 1.0:
                    user_data['achievements_earned'].append(achievement_name)
                    self.award_points(user_id, achievement_data['points'], f"Achievement: {achievement_name}")
                    st.success(f"🏆 Achievement Unlocked: {achievement_name}!")