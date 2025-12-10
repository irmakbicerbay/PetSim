"""
Auto Movement System
Handles autonomous pet movement behavior.
"""

import random


class AutoMovementSystem:
    """Manages automatic pet movement at random intervals."""
    
    def __init__(self, pet):
        """
        Initialize auto movement system.
        
        Args:
            pet: Reference to the Pet instance
        """
        self.pet = pet
        self.movement_timer = 0
        self.movement_interval = random.uniform(2, 5)  # More frequent movement: 2-5 seconds
        self.is_moving = False
        self.movement_duration = 0
        self.movement_direction = None
        self.movement_speed = 50  # Pixels per second
    
    def update(self, delta_time):
        """
        Update movement state and trigger movements at intervals.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        if not self.is_moving:
            # Increment timer when not moving
            self.movement_timer += delta_time
            
            # Check if it's time to trigger movement
            if self.movement_timer >= self.movement_interval:
                self.trigger_movement()
                self.movement_timer = 0
                # Set new random interval for next movement
                self.movement_interval = random.uniform(2, 5)
        else:
            # Move the pet
            self._move_pet(delta_time)
            
            # Decrement movement duration while moving
            self.movement_duration -= delta_time
            
            # Check if movement is complete
            if self.movement_duration <= 0:
                self.stop_movement()
    
    def trigger_movement(self):
        """
        Trigger automatic movement with validation and random direction.
        Movement only occurs if hunger > 20 and energy > 10, and not during interactions.
        """
        # Don't move if pet is busy with interactions
        if (self.pet.is_moving_to_target or self.pet.is_sleeping or 
            self.pet.is_playing or self.pet.get_mood() == "Sick/Fainted"):
            return
        
        # Validate pet can move
        if self.pet.stats.hunger <= 20:
            return  # Too hungry to move
        
        if self.pet.stats.energy <= 10:
            # Trigger sleep animation if energy is too low
            self.pet.animation.play_animation("idle")
            return
        
        # Choose random direction (50% left, 50% right)
        if random.random() < 0.5:
            self.movement_direction = "left"
            self.pet.animation.play_animation("walk_left")
        else:
            self.movement_direction = "right"
            self.pet.animation.play_animation("walk_right")
        
        # Set random movement duration between 1.5-3 seconds (longer walks)
        self.movement_duration = random.uniform(1.5, 3.0)
        self.is_moving = True
    
    def _move_pet(self, delta_time):
        """
        Move the pet in the current direction.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        if self.movement_direction is None:
            return
        
        # Calculate movement distance
        distance = self.movement_speed * delta_time
        
        # Update pet position
        x, y = self.pet.position
        
        left_bound, right_bound = getattr(self.pet, "movement_bounds", (250, 1670))
        
        if self.movement_direction == "left":
            x -= distance
            # Keep within scaled bounds
            x = max(left_bound, x)
        elif self.movement_direction == "right":
            x += distance
            # Keep within scaled bounds
            x = min(right_bound, x)
        
        # Yerde kal (ground_y seviyesinde)
        self.pet.position = (x, self.pet.ground_y)
    
    def stop_movement(self):
        """
        Stop movement, decrease energy, and return to idle animation.
        Triggers sleep animation if energy drops below 10.
        """
        self.is_moving = False
        self.movement_direction = None
        
        # Decrease energy when movement completes
        self.pet.stats.modify_stat('energy', -5)
        
        # Check if energy is too low after movement
        if self.pet.stats.energy < 10:
            # Trigger sleep animation
            self.pet.animation.play_animation("idle")
        else:
            # Return to idle animation
            self.pet.animation.play_animation("idle")
