"""
Reinforcement Learning Agent for Integrated Assistant
Based on the secure embeddings implementation
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
import numpy as np

from database.database_manager import db_manager
from config.config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RLAgent:
    """Simple RL agent for adjusting AI assistant behavior based on feedback."""
    
    def __init__(self, db_path: Optional[str] = None):
        # Use provided db_path or fallback to config
        self.db_path = db_path or config.DATABASE_PATH
        # Initialize weights for different components
        self.weights = {
            'summarization_quality': 0.5,
            'task_relevance': 0.5,
            'response_helpfulness': 0.5
        }
        self.learning_rate = config.RL_LEARNING_RATE
        self.feedback_history = []
        # Track performance metrics
        self.performance_metrics = {
            'summarization_accuracy': 0.5,
            'task_relevance_score': 0.5,
            'response_helpfulness_score': 0.5
        }
        # Epsilon for exploration vs exploitation
        self.epsilon = config.RL_EPSILON
        
    def collect_feedback(self) -> List[Dict]:
        """Collect recent feedback from the database."""
        try:
            # Get recent feedback with proper column selection
            # Table structure: id, summary_id, task_id, response_id, score, comment, timestamp
            results = db_manager.execute_query_all('''
                SELECT summary_id, task_id, response_id, score, comment, timestamp
                FROM coach_feedback
                ORDER BY timestamp DESC
                LIMIT ?
            ''', {'limit': config.RL_FEEDBACK_LIMIT})
            
            feedback_list = []
            for record in results:
                feedback_list.append({
                    'summary_id': record[0],
                    'task_id': record[1],
                    'response_id': record[2],
                    'score': record[3],
                    'comment': record[4],
                    'timestamp': record[5]
                })
            
            return feedback_list
            
        except Exception as e:
            logger.error(f"Error collecting feedback: {e}")
            return []
    
    def analyze_feedback_patterns(self, feedback_list: List[Dict]) -> Dict:
        """Analyze feedback patterns to identify improvement areas."""
        if not feedback_list:
            return {}
        
        # Calculate overall statistics
        total_feedback = len(feedback_list)
        positive_feedback = sum(1 for f in feedback_list if f['score'] > 0)
        negative_feedback = sum(1 for f in feedback_list if f['score'] < 0)
        neutral_feedback = sum(1 for f in feedback_list if f['score'] == 0)
        
        # Calculate average score
        avg_score = sum(f['score'] for f in feedback_list) / total_feedback if total_feedback > 0 else 0
        
        # Calculate component-specific feedback
        summary_feedback = [f for f in feedback_list if f['summary_id']]
        task_feedback = [f for f in feedback_list if f['task_id']]
        response_feedback = [f for f in feedback_list if f['response_id']]
        
        # Calculate component-specific scores
        summary_avg_score = sum(f['score'] for f in summary_feedback) / len(summary_feedback) if summary_feedback else 0
        task_avg_score = sum(f['score'] for f in task_feedback) / len(task_feedback) if task_feedback else 0
        response_avg_score = sum(f['score'] for f in response_feedback) / len(response_feedback) if response_feedback else 0
        
        analysis = {
            'total_feedback': total_feedback,
            'positive_count': positive_feedback,
            'negative_count': negative_feedback,
            'neutral_count': neutral_feedback,
            'average_score': avg_score,
            'positive_ratio': positive_feedback / total_feedback if total_feedback > 0 else 0,
            'negative_ratio': negative_feedback / total_feedback if total_feedback > 0 else 0,
            'summary_feedback_count': len(summary_feedback),
            'task_feedback_count': len(task_feedback),
            'response_feedback_count': len(response_feedback),
            'summary_avg_score': summary_avg_score,
            'task_avg_score': task_avg_score,
            'response_avg_score': response_avg_score,
            'trend': self._calculate_feedback_trend(feedback_list)
        }
        
        return analysis
    
    def _calculate_feedback_trend(self, feedback_list: List[Dict]) -> str:
        """Calculate the trend of feedback over time."""
        if len(feedback_list) < 10:
            return "insufficient_data"
        
        # Split feedback into recent (last 30%) and older (first 70%)
        split_point = len(feedback_list) // 3
        recent_feedback = feedback_list[:split_point]
        older_feedback = feedback_list[split_point:]
        
        recent_positive = sum(1 for f in recent_feedback if f['score'] > 0)
        older_positive = sum(1 for f in older_feedback if f['score'] > 0)
        
        recent_ratio = recent_positive / len(recent_feedback) if recent_feedback else 0
        older_ratio = older_positive / len(older_feedback) if older_feedback else 0
        
        if recent_ratio > older_ratio + 0.1:
            return "improving"
        elif recent_ratio < older_ratio - 0.1:
            return "declining"
        else:
            return "stable"
    
    def adjust_weights(self, feedback_analysis: Dict):
        """Adjust component weights based on feedback analysis using Q-learning approach."""
        if not feedback_analysis:
            return
        
        # Extract key metrics
        positive_ratio = feedback_analysis.get('positive_ratio', 0.5)
        avg_score = feedback_analysis.get('average_score', 0)
        summary_avg_score = feedback_analysis.get('summary_avg_score', 0)
        task_avg_score = feedback_analysis.get('task_avg_score', 0)
        response_avg_score = feedback_analysis.get('response_avg_score', 0)
        
        # Update performance metrics using exponential moving average
        alpha = 0.3  # Learning rate for metrics
        self.performance_metrics['summarization_accuracy'] = (
            alpha * (summary_avg_score + 1) / 2 +  # Normalize to 0-1 range
            (1 - alpha) * self.performance_metrics['summarization_accuracy']
        )
        self.performance_metrics['task_relevance_score'] = (
            alpha * (task_avg_score + 1) / 2 +  # Normalize to 0-1 range
            (1 - alpha) * self.performance_metrics['task_relevance_score']
        )
        self.performance_metrics['response_helpfulness_score'] = (
            alpha * (response_avg_score + 1) / 2 +  # Normalize to 0-1 range
            (1 - alpha) * self.performance_metrics['response_helpfulness_score']
        )
        
        # Q-learning inspired weight adjustment
        # Reward is the normalized average score (-1 to 1 mapped to 0 to 1)
        reward = (avg_score + 1) / 2
        
        # Exploration vs exploitation
        if np.random.random() < self.epsilon:
            # Exploration: random adjustment
            for key in self.weights:
                self.weights[key] += np.random.normal(0, 0.05)
        else:
            # Exploitation: adjust based on performance and reward
            # Adjust weights based on component performance relative to overall reward
            self.weights['summarization_quality'] += self.learning_rate * (
                reward - self.performance_metrics['summarization_accuracy']
            )
            self.weights['task_relevance'] += self.learning_rate * (
                reward - self.performance_metrics['task_relevance_score']
            )
            self.weights['response_helpfulness'] += self.learning_rate * (
                reward - self.performance_metrics['response_helpfulness_score']
            )
        
        # Ensure weights stay within [0.1, 1.0] range
        for key in self.weights:
            self.weights[key] = max(0.1, min(1.0, self.weights[key]))
        
        logger.info(f"Adjusted weights: {self.weights}")
        logger.info(f"Performance metrics: {self.performance_metrics}")
    
    def get_component_recommendations(self) -> Dict:
        """Get recommendations for component improvements based on current performance."""
        recommendations = {}
        
        # Based on current weights and performance metrics, suggest focus areas
        if self.weights['summarization_quality'] < 0.4 or self.performance_metrics['summarization_accuracy'] < 0.4:
            recommendations['summarization'] = "Focus on improving summary accuracy and relevance"
        
        if self.weights['task_relevance'] < 0.4 or self.performance_metrics['task_relevance_score'] < 0.4:
            recommendations['task_generation'] = "Improve task generation to better match user needs"
        
        if self.weights['response_helpfulness'] < 0.4 or self.performance_metrics['response_helpfulness_score'] < 0.4:
            recommendations['response_generation'] = "Enhance response quality and helpfulness"
        
        # Positive recommendations
        if self.weights['summarization_quality'] > 0.7 and self.performance_metrics['summarization_accuracy'] > 0.7:
            recommendations['summarization_positive'] = "Summarization component is performing well, consider using as example"
        
        if self.weights['task_relevance'] > 0.7 and self.performance_metrics['task_relevance_score'] > 0.7:
            recommendations['task_generation_positive'] = "Task generation is effective, maintain current approach"
        
        if self.weights['response_helpfulness'] > 0.7 and self.performance_metrics['response_helpfulness_score'] > 0.7:
            recommendations['response_generation_positive'] = "Response generation is helpful, continue current strategy"
        
        return recommendations
    
    def update_pipeline_configuration(self):
        """Update pipeline configuration based on learned weights."""
        try:
            # This would typically communicate with the pipeline API to adjust settings
            # For now, we'll just log the recommended changes
            recommendations = self.get_component_recommendations()
            
            if recommendations:
                logger.info("RL Agent Recommendations:")
                for component, recommendation in recommendations.items():
                    logger.info(f"  {component}: {recommendation}")
            
            # In a real implementation, this would make API calls to adjust the pipeline
            # For example:
            # - Adjust summarization model parameters
            # - Modify task generation thresholds
            # - Tune response generation templates
            
        except Exception as e:
            logger.error(f"Error updating pipeline configuration: {e}")
    
    def process_feedback_loop(self):
        """Main feedback processing loop."""
        logger.info("Starting RL agent feedback processing loop")
        
        # Collect feedback
        feedback_list = self.collect_feedback()
        logger.info(f"Collected {len(feedback_list)} feedback records")
        
        # Analyze feedback patterns
        feedback_analysis = self.analyze_feedback_patterns(feedback_list)
        logger.info(f"Feedback analysis: {feedback_analysis}")
        
        # Adjust weights based on feedback using improved RL algorithm
        self.adjust_weights(feedback_analysis)
        
        # Generate recommendations
        recommendations = self.get_component_recommendations()
        if recommendations:
            logger.info("Recommendations for improvement:")
            for component, recommendation in recommendations.items():
                logger.info(f"  {component}: {recommendation}")
        
        # Update pipeline configuration
        self.update_pipeline_configuration()
        
        # Store feedback history
        self.feedback_history.append({
            'timestamp': datetime.now().isoformat(),
            'feedback_count': len(feedback_list),
            'analysis': feedback_analysis,
            'weights': self.weights.copy(),
            'performance_metrics': self.performance_metrics.copy()
        })
        
        logger.info("Feedback processing loop completed")
        return {
            'feedback_processed': len(feedback_list),
            'weights': self.weights,
            'performance_metrics': self.performance_metrics,
            'recommendations': recommendations,
            'analysis': feedback_analysis
        }
    
    def get_performance_report(self) -> Dict:
        """Generate a performance report based on feedback history."""
        if not self.feedback_history:
            return {"message": "No feedback history available"}
        
        latest_record = self.feedback_history[-1]
        
        return {
            "current_weights": self.weights,
            "performance_metrics": self.performance_metrics,
            "latest_analysis": latest_record.get('analysis', {}),
            "total_feedback_cycles": len(self.feedback_history),
            "last_updated": latest_record.get('timestamp', 'Unknown')
        }

# Global RL agent instance
rl_agent = RLAgent()

def start_feedback_processing_loop():
    """Start the feedback processing loop."""
    try:
        result = rl_agent.process_feedback_loop()
        return result
    except Exception as e:
        logger.error(f"Error in feedback processing loop: {e}")
        return {"error": str(e)}

def get_rl_agent_performance():
    """Get RL agent performance report."""
    try:
        return rl_agent.get_performance_report()
    except Exception as e:
        logger.error(f"Error getting RL agent performance: {e}")
        return {"error": str(e)}