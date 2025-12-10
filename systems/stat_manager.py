"""
Stat Manager System
Manages pet statistics including hunger, happiness, energy, and cleanliness.
"""

import time


class StatManager:
    """Manages pet statistics with automatic decay over time."""
    
    def __init__(self):
        """Initialize all stats at 100."""
        self.hunger = 100
        self.happiness = 100
        self.energy = 100
        self.cleanliness = 100
        self.last_update = time.time()
    
    def update(self, delta_time):
        """
        Update stats based on time elapsed.
        Decreases hunger by 2 per minute and cleanliness by 1 per minute.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        # Calculate decay based on delta_time
        minutes_elapsed = delta_time / 60.0
        
        # Apply decay rates
        hunger_decay = 2 * minutes_elapsed
        cleanliness_decay = 1 * minutes_elapsed
        
        # Decrease stats
        self.modify_stat('hunger', -hunger_decay)
        self.modify_stat('cleanliness', -cleanliness_decay)
        
        # Update last update time
        self.last_update = time.time()
    
    def modify_stat(self, stat_name, amount):
        """
        Modify a stat value with clamping between 0 and 100.
        
        Args:
            stat_name: Name of the stat to modify ('hunger', 'happiness', 'energy', 'cleanliness')
            amount: Amount to add (positive) or subtract (negative)
        """
        if stat_name not in ['hunger', 'happiness', 'energy', 'cleanliness']:
            raise ValueError(f"Invalid stat name: {stat_name}")
        
        # Get current value
        current_value = getattr(self, stat_name)
        
        # Calculate new value and clamp between 0 and 100
        new_value = max(0, min(100, current_value + amount))
        
        # Set new value
        setattr(self, stat_name, new_value)
    
    def get_health_rating(self):
        """
        Calculate health rating as the average of hunger, happiness, and energy.
        
        Returns:
            float: Health rating between 0 and 100
        """
        return (self.hunger + self.happiness + self.energy) / 3.0
    
    def to_dict(self):
        """
        Convert stats to dictionary format for webhook payload.
        
        Returns:
            dict: Dictionary containing all stat values
        """
        return {
            'hunger': self.hunger,
            'happiness': self.happiness,
            'energy': self.energy,
            'cleanliness': self.cleanliness,
            'health': self.get_health_rating()
        }
