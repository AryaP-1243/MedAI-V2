import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from database_manager import DatabaseManager

class DatabaseHealthDataManager:
    """
    Manages health data storage and retrieval using PostgreSQL database.
    """
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def add_entry(self, user_id: int, entry: Dict[str, Any]) -> bool:
        """
        Add a new health data entry to the database.
        
        Args:
            user_id: User ID
            entry: Dictionary containing health metrics
            
        Returns:
            True if successful, False if entry for date already exists
        """
        if self._validate_entry(entry):
            return self.db_manager.add_health_entry(user_id, entry)
        return False
    
    def _validate_entry(self, entry: Dict[str, Any]) -> bool:
        """
        Validate health data entry.
        
        Args:
            entry: Health data entry to validate
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ['date', 'sleep', 'diet', 'activity', 'stress']
        
        # Check required fields
        for field in required_fields:
            if field not in entry:
                return False
        
        # Validate ranges
        if not (0 <= entry['sleep'] <= 24):
            return False
        if not (1 <= entry['diet'] <= 10):
            return False
        if not (1 <= entry['activity'] <= 10):
            return False
        if not (1 <= entry['stress'] <= 10):
            return False
        
        # Validate date
        if not isinstance(entry['date'], date):
            return False
        
        return True
    
    def get_recent_data(self, user_id: int, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get recent health data entries for user.
        
        Args:
            user_id: User ID
            days: Number of recent days to retrieve
            
        Returns:
            List of recent health data entries
        """
        return self.db_manager.get_health_data(user_id, days)
    
    def get_all_data(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get all health data entries for user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of all health data entries
        """
        return self.db_manager.get_health_data(user_id, days=365*2)  # Last 2 years
    
    def get_latest_entry(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Get the most recent health data entry for user.
        
        Args:
            user_id: User ID
            
        Returns:
            Latest entry or None if no data exists
        """
        return self.db_manager.get_latest_health_entry(user_id)
    
    def get_trend_delta(self, user_id: int, metric: str, days: int = 3) -> Optional[str]:
        """
        Get trend delta for a specific metric.
        
        Args:
            user_id: User ID
            metric: Health metric to analyze
            days: Number of days to compare
            
        Returns:
            Trend delta string or None
        """
        recent_data = self.get_recent_data(user_id, days * 2)  # Get more data for comparison
        
        if len(recent_data) < days:
            return None
        
        # Split into two periods for comparison
        mid_point = len(recent_data) // 2
        older_period = recent_data[:mid_point]
        newer_period = recent_data[mid_point:]
        
        if not older_period or not newer_period:
            return None
        
        # Calculate averages
        older_avg = sum(entry[metric] for entry in older_period) / len(older_period)
        newer_avg = sum(entry[metric] for entry in newer_period) / len(newer_period)
        
        # Calculate change
        change = newer_avg - older_avg
        
        # Format change for display
        if abs(change) < 0.1:
            return None  # No significant change
        
        # For stress, invert the interpretation (lower is better)
        if metric == 'stress':
            change = -change
        
        if change > 0:
            return f"+{change:.1f}"
        else:
            return f"{change:.1f}"
    
    def get_data_by_date_range(self, user_id: int, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        Get health data entries within a specific date range.
        
        Args:
            user_id: User ID
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            List of health data entries within the date range
        """
        all_data = self.get_all_data(user_id)
        return [
            entry for entry in all_data
            if start_date <= entry['date'] <= end_date
        ]
    
    def update_entry(self, user_id: int, entry_date: date, updated_data: Dict[str, Any]) -> bool:
        """
        Update an existing health data entry.
        
        Args:
            user_id: User ID
            entry_date: Date of the entry to update
            updated_data: New data for the entry
            
        Returns:
            True if successful, False if entry not found
        """
        if self._validate_entry(updated_data):
            return self.db_manager.update_health_entry(user_id, entry_date, updated_data)
        return False
    
    def delete_entry(self, user_id: int, entry_date: date) -> bool:
        """
        Delete a health data entry.
        
        Args:
            user_id: User ID
            entry_date: Date of the entry to delete
            
        Returns:
            True if successful, False if entry not found
        """
        return self.db_manager.delete_health_entry(user_id, entry_date)
    
    def get_statistics(self, user_id: int) -> Dict[str, Any]:
        """
        Get overall statistics for user's health data.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary containing statistics
        """
        all_data = self.get_all_data(user_id)
        
        if not all_data:
            return {}
        
        df = pd.DataFrame(all_data)
        
        stats = {
            'total_entries': len(df),
            'date_range': {
                'start': df['date'].min(),
                'end': df['date'].max()
            },
            'averages': {
                'sleep': df['sleep'].mean(),
                'diet': df['diet'].mean(),
                'activity': df['activity'].mean(),
                'stress': df['stress'].mean()
            },
            'trends': {
                'sleep': self._calculate_overall_trend(all_data, 'sleep'),
                'diet': self._calculate_overall_trend(all_data, 'diet'),
                'activity': self._calculate_overall_trend(all_data, 'activity'),
                'stress': self._calculate_overall_trend(all_data, 'stress')
            }
        }
        
        return stats
    
    def _calculate_overall_trend(self, data: List[Dict], metric: str) -> str:
        """
        Calculate overall trend for a metric across all data.
        
        Args:
            data: Health data list
            metric: Health metric to analyze
            
        Returns:
            Trend description string
        """
        if len(data) < 2:
            return "Insufficient data"
        
        # Simple linear regression approach
        values = [entry[metric] for entry in data]
        x = list(range(len(values)))
        
        # Calculate slope
        n = len(values)
        sum_x = sum(x)
        sum_y = sum(values)
        sum_xy = sum(x[i] * values[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        
        # Interpret slope
        if abs(slope) < 0.01:
            return "Stable"
        elif slope > 0:
            return "Improving" if metric != 'stress' else "Worsening"
        else:
            return "Declining" if metric != 'stress' else "Improving"
    
    def export_data(self, user_id: int) -> pd.DataFrame:
        """
        Export health data as a pandas DataFrame.
        
        Args:
            user_id: User ID
            
        Returns:
            DataFrame containing all health data
        """
        all_data = self.get_all_data(user_id)
        
        if not all_data:
            return pd.DataFrame()
        
        return pd.DataFrame(all_data)
    
    def clear_all_data(self, user_id: int):
        """Clear all health data entries for user"""
        # Get all entries and delete them
        all_data = self.get_all_data(user_id)
        for entry in all_data:
            self.db_manager.delete_health_entry(user_id, entry['date'])