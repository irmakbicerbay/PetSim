"""
Score calculation system for Virtual Pet Game.
Tracks player score based on actions and calculates final score.
"""

import time


class ScoreCalculator:
    """
    Manages score calculation and tracking for the pet game.
    
    Attributes:
        score (int): Current player score
        start_time (float): Game start timestamp
        last_survival_bonus (float): Last time survival bonus was awarded
    """
    
    def __init__(self):
        """Initialize score calculator with zero score and current timestamps."""
        self.score = 0
        self.start_time = time.time()
        self.last_survival_bonus = time.time()
    
    def add_points(self, action):
        """
        Add points based on the action performed.
        
        Args:
            action (str): Action type - "feed", "happiness_max", "minigame", or "walk"
        
        Requirements: 6.1, 6.2, 6.3
        """
        points_map = {
            "feed": 5,
            "happiness_max": 10,
            "minigame": 3,
            "walk": 3,
            "overfeed_penalty": -100  # Penalty for overfeeding
        }
        points = points_map.get(action, 0)
        self.score += points
    
    def check_survival_bonus(self):
        """
        Check if 24 hours have passed and award survival bonus.
        Awards 25 points every 24 hours of gameplay.
        
        Requirements: 6.4
        """
        current_time = time.time()
        time_since_last_bonus = current_time - self.last_survival_bonus
        
        # 86400 seconds = 24 hours
        if time_since_last_bonus >= 86400:
            self.score += 25
            self.last_survival_bonus = current_time
    
    def get_final_score(self, health_rating):
        """
        Calculate final score using weighted formula.
        
        Args:
            health_rating (float): Average of hunger, happiness, and energy (0-100)
        
        Returns:
            float: Final calculated score
        
        Requirements: 6.5, 6.6
        """
        return (self.score * 0.7) + (health_rating * 0.3)
