import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional

class HealthDataManager:
    """
    Manages health data storage and retrieval using Streamlit session state.
    In production, this would integrate with Firebase or another database.
    """
    
    def __init__(self):
        if 'health_data' not in st.session_state:
            st.session_state.health_data = []
            # Initialize with some sample data for demonstration
            self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with a few sample entries to demonstrate functionality"""
        # Only add sample data if explicitly requested or for demo purposes
        # In production, this would start empty
        pass
    
    def add_entry(self, entry: Dict[str, Any]) -> bool:
        """
        Add a new health data entry.
        
        Args:
            entry: Dictionary containing health metrics
            
        Returns:
            True if successful, False if entry for date already exists
        """
        # Check if entry for this date already exists
        entry_date = entry['date']
        for existing_entry in st.session_state.health_data:
            if existing_entry['date'] == entry_date:
                return False  # Entry already exists for this date
        
        # Add timestamp
        entry['timestamp'] = datetime.now()
        
        # Validate entry data
        if self._validate_entry(entry):
            st.session_state.health_data.append(entry)
            # Sort by date to maintain chronological order
            st.session_state.health_data.sort(key=lambda x: x['date'])
            return True
        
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
    
    def get_recent_data(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get recent health data entries.
        
        Args:
            days: Number of recent days to retrieve
            
        Returns:
            List of recent health data entries
        """
        if not st.session_state.health_data:
            return []
        
        # Calculate cutoff date
        cutoff_date = date.today() - timedelta(days=days-1)
        
        # Filter and return recent entries
        recent_entries = [
            entry for entry in st.session_state.health_data
            if entry['date'] >= cutoff_date
        ]
        
        return recent_entries
    
    def get_all_data(self) -> List[Dict[str, Any]]:
        """
        Get all health data entries.
        
        Returns:
            List of all health data entries
        """
        return st.session_state.health_data.copy()
    
    def get_latest_entry(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent health data entry.
        
        Returns:
            Latest entry or None if no data exists
        """
        if not st.session_state.health_data:
            return None
        
        # Data is sorted by date, so last entry is most recent
        return st.session_state.health_data[-1]
    
    def get_trend_delta(self, metric: str, days: int = 3) -> Optional[str]:
        """
        Get trend delta for a specific metric.
        
        Args:
            metric: Health metric to analyze
            days: Number of days to compare
            
        Returns:
            Trend delta string or None
        """
        recent_data = self.get_recent_data(days * 2)  # Get more data for comparison
        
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
    
    def get_data_by_date_range(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        Get health data entries within a specific date range.
        
        Args:
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            List of health data entries within the date range
        """
        return [
            entry for entry in st.session_state.health_data
            if start_date <= entry['date'] <= end_date
        ]
    
    def update_entry(self, entry_date: date, updated_data: Dict[str, Any]) -> bool:
        """
        Update an existing health data entry.
        
        Args:
            entry_date: Date of the entry to update
            updated_data: New data for the entry
            
        Returns:
            True if successful, False if entry not found
        """
        for i, entry in enumerate(st.session_state.health_data):
            if entry['date'] == entry_date:
                # Preserve original date and timestamp
                updated_data['date'] = entry_date
                updated_data['timestamp'] = entry.get('timestamp', datetime.now())
                updated_data['updated_timestamp'] = datetime.now()
                
                if self._validate_entry(updated_data):
                    st.session_state.health_data[i] = updated_data
                    return True
                else:
                    return False
        
        return False  # Entry not found
    
    def delete_entry(self, entry_date: date) -> bool:
        """
        Delete a health data entry.
        
        Args:
            entry_date: Date of the entry to delete
            
        Returns:
            True if successful, False if entry not found
        """
        for i, entry in enumerate(st.session_state.health_data):
            if entry['date'] == entry_date:
                del st.session_state.health_data[i]
                return True
        
        return False  # Entry not found
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get overall statistics for health data.
        
        Returns:
            Dictionary containing statistics
        """
        if not st.session_state.health_data:
            return {}
        
        df = pd.DataFrame(st.session_state.health_data)
        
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
                'sleep': self._calculate_overall_trend('sleep'),
                'diet': self._calculate_overall_trend('diet'),
                'activity': self._calculate_overall_trend('activity'),
                'stress': self._calculate_overall_trend('stress')
            }
        }
        
        return stats
    
    def _calculate_overall_trend(self, metric: str) -> str:
        """
        Calculate overall trend for a metric across all data.
        
        Args:
            metric: Health metric to analyze
            
        Returns:
            Trend description string
        """
        if len(st.session_state.health_data) < 2:
            return "Insufficient data"
        
        # Simple linear regression approach
        values = [entry[metric] for entry in st.session_state.health_data]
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
    
    def export_data(self) -> pd.DataFrame:
        """
        Export health data as a pandas DataFrame.
        
        Returns:
            DataFrame containing all health data
        """
        if not st.session_state.health_data:
            return pd.DataFrame()
        
        return pd.DataFrame(st.session_state.health_data)
    
    def import_data(self, data: List[Dict[str, Any]]) -> bool:
        """
        Import health data from a list of dictionaries.
        
        Args:
            data: List of health data entries
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Validate all entries first
            for entry in data:
                if not self._validate_entry(entry):
                    return False
            
            # Clear existing data and import new data
            st.session_state.health_data = data.copy()
            st.session_state.health_data.sort(key=lambda x: x['date'])
            
            return True
        except Exception:
            return False
    
    def clear_all_data(self):
        """Clear all health data entries"""
        st.session_state.health_data = []
