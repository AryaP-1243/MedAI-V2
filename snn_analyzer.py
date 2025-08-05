import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any

class SNNTrendAnalyzer:
    """
    Simplified Spiking Neural Network trend analyzer for health data.
    This is a proof-of-concept implementation demonstrating the integration concept.
    """
    
    def __init__(self):
        self.window_size = 7  # 7-day analysis window
        self.alert_threshold = -0.3  # Threshold for negative trends
        
    def analyze_trends(self, health_data: List[Dict]) -> List[Dict]:
        """
        Analyze health trends and generate proactive alerts.
        
        Args:
            health_data: List of health data entries
            
        Returns:
            List of alert dictionaries
        """
        if len(health_data) < 3:
            return []
        
        alerts = []
        
        # Analyze each metric
        metrics = ['sleep', 'diet', 'activity', 'stress']
        
        for metric in metrics:
            trend_score = self._calculate_trend_score(health_data, metric)
            
            # Generate alerts for concerning trends
            if self._should_alert(metric, trend_score):
                alert = self._generate_alert(metric, trend_score, health_data)
                alerts.append(alert)
        
        return alerts
    
    def detailed_analysis(self, health_data: List[Dict]) -> Dict[str, Any]:
        """
        Perform detailed SNN analysis with comprehensive results.
        
        Args:
            health_data: List of health data entries
            
        Returns:
            Dictionary with detailed analysis results
        """
        results = {}
        metrics = ['sleep', 'diet', 'activity', 'stress']
        
        for metric in metrics:
            trend_score = self._calculate_trend_score(health_data, metric)
            predicted_values = self._generate_predicted_values(health_data, metric)
            spike_rate = self._calculate_spike_rate(health_data, metric)
            
            results[metric] = {
                'trend_score': trend_score,
                'predicted_values': predicted_values,
                'spike_rate': spike_rate,
                'status': self._get_trend_status(trend_score, metric)
            }
        
        return results
    
    def _calculate_trend_score(self, health_data: List[Dict], metric: str) -> float:
        """
        Calculate trend score using simplified SNN-inspired algorithm.
        
        Args:
            health_data: Health data entries
            metric: Metric to analyze ('sleep', 'diet', 'activity', 'stress')
            
        Returns:
            Trend score between -1 (declining) and +1 (improving)
        """
        if len(health_data) < 2:
            return 0.0
        
        # Extract values for the metric
        values = [entry[metric] for entry in health_data]
        
        # Calculate weighted differences (recent changes weighted more)
        weights = np.exp(np.linspace(-1, 0, len(values) - 1))  # Exponential weighting
        differences = np.diff(values)
        weighted_trend = np.average(differences, weights=weights)
        
        # Normalize to [-1, 1] range
        max_change = 10.0 if metric != 'sleep' else 6.0  # Different scales for different metrics
        normalized_trend = np.tanh(weighted_trend / max_change * 4)  # tanh for smooth normalization
        
        # For stress, invert the trend (lower stress is better)
        if metric == 'stress':
            normalized_trend = -normalized_trend
        
        return float(normalized_trend)
    
    def _should_alert(self, metric: str, trend_score: float) -> bool:
        """
        Determine if an alert should be generated based on trend score.
        
        Args:
            metric: The health metric
            trend_score: Calculated trend score
            
        Returns:
            Boolean indicating if alert should be generated
        """
        # Different thresholds for different metrics
        thresholds = {
            'sleep': -0.25,
            'diet': -0.3,
            'activity': -0.35,
            'stress': -0.2  # More sensitive for stress (remember it's inverted)
        }
        
        return trend_score < thresholds.get(metric, self.alert_threshold)
    
    def _generate_alert(self, metric: str, trend_score: float, health_data: List[Dict]) -> Dict[str, Any]:
        """
        Generate a specific alert message based on the metric and trend.
        
        Args:
            metric: The concerning health metric
            trend_score: The calculated trend score
            health_data: Recent health data for context
            
        Returns:
            Alert dictionary with type, message, and metadata
        """
        severity = "High" if trend_score < -0.5 else "Medium" if trend_score < -0.3 else "Low"
        
        messages = {
            'sleep': f"Your sleep patterns have been declining over the past week. Average sleep has decreased by {abs(trend_score)*100:.0f}%.",
            'diet': f"Your diet quality shows a concerning downward trend. Consider reviewing your nutritional habits.",
            'activity': f"Your physical activity levels have been decreasing. This could impact your overall health.",
            'stress': f"Your stress levels have been increasing. This trend may affect your sleep and overall wellbeing."
        }
        
        return {
            'type': metric.title(),
            'severity': severity,
            'trend_score': trend_score,
            'message': messages.get(metric, f"Concerning trend detected in {metric}"),
            'timestamp': datetime.now(),
            'data_points': len(health_data)
        }
    
    def _generate_predicted_values(self, health_data: List[Dict], metric: str) -> List[float]:
        """
        Generate predicted values based on SNN trend analysis.
        
        Args:
            health_data: Historical health data
            metric: Metric to predict
            
        Returns:
            List of predicted values
        """
        values = [entry[metric] for entry in health_data]
        trend_score = self._calculate_trend_score(health_data, metric)
        
        # Simple linear prediction with SNN-inspired noise
        predicted = []
        for i, value in enumerate(values):
            # Add trend-based adjustment
            trend_adjustment = trend_score * (i / len(values)) * 0.5
            # Add some SNN-inspired variability
            snn_noise = np.sin(i * 0.5) * 0.1 * abs(trend_score)
            
            predicted_value = value + trend_adjustment + snn_noise
            predicted.append(max(0, predicted_value))  # Ensure non-negative values
        
        return predicted
    
    def _calculate_spike_rate(self, health_data: List[Dict], metric: str) -> float:
        """
        Calculate simulated spike rate for SNN visualization.
        
        Args:
            health_data: Health data entries
            metric: Metric to analyze
            
        Returns:
            Simulated spike rate
        """
        values = [entry[metric] for entry in health_data]
        variability = np.std(values) if len(values) > 1 else 0
        
        # Simulate spike rate based on data variability
        # Higher variability = higher spike rate (more neural activity)
        base_rate = 20  # Base spikes per second
        variability_factor = min(variability * 5, 50)  # Cap the variability influence
        
        return base_rate + variability_factor
    
    def _get_trend_status(self, trend_score: float, metric: str) -> str:
        """
        Get human-readable trend status.
        
        Args:
            trend_score: Calculated trend score
            metric: Health metric
            
        Returns:
            Status string
        """
        if abs(trend_score) < 0.1:
            return "Stable"
        elif trend_score > 0.3:
            return "Significantly Improving"
        elif trend_score > 0.1:
            return "Improving"
        elif trend_score < -0.3:
            return "Significantly Declining" 
        else:
            return "Declining"
    
    def encode_to_spikes(self, value: float, max_value: float = 10.0) -> np.ndarray:
        """
        Rate encoding: Convert continuous value to spike train.
        This demonstrates the SNN encoding process.
        
        Args:
            value: Continuous value to encode
            max_value: Maximum possible value for normalization
            
        Returns:
            Binary spike train array
        """
        # Normalize value to [0, 1]
        normalized_value = min(max(value / max_value, 0), 1)
        
        # Generate spike train based on rate encoding
        time_steps = 100
        spike_probability = normalized_value
        
        # Generate random spikes based on probability
        np.random.seed(int(value * 1000) % 1000)  # Deterministic but varied
        spikes = np.random.random(time_steps) < spike_probability
        
        return spikes.astype(int)
    
    def lif_neuron_response(self, input_spikes: np.ndarray, tau: float = 10.0, threshold: float = 1.0) -> np.ndarray:
        """
        Simulate Leaky Integrate-and-Fire neuron response.
        This demonstrates the core SNN computation.
        
        Args:
            input_spikes: Input spike train
            tau: Membrane time constant
            threshold: Firing threshold
            
        Returns:
            Output spike train
        """
        dt = 1.0  # Time step
        decay = np.exp(-dt / tau)
        
        membrane_potential = 0.0
        output_spikes = []
        
        for spike in input_spikes:
            # Leak
            membrane_potential *= decay
            
            # Integrate
            if spike:
                membrane_potential += 1.0
            
            # Fire
            if membrane_potential >= threshold:
                output_spikes.append(1)
                membrane_potential = 0.0  # Reset
            else:
                output_spikes.append(0)
        
        return np.array(output_spikes)
