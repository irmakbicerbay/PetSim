"""
Animation Controller System
Manages pet sprite animations and transitions.
"""

import pygame
import os


class AnimationController:
    """Controls pet animations and sprite rendering."""
    
    def __init__(self, pet_type):
        """
        Initialize animation controller for a specific pet type.
        
        Args:
            pet_type: Type of pet ('cat' or 'dog')
        """
        self.pet_type = pet_type
        self.animations = self.load_animations()
        self.current_animation = "idle"
        self.animation_timer = 0
        self.animation_duration = None
    
    def load_animations(self):
        """
        Load all sprite images for the pet type.
        Creates placeholder rectangles if assets are missing.
        
        Returns:
            dict: Dictionary mapping animation names to pygame surfaces
        """
        animations = {}
        animation_names = ["idle", "walk_left", "walk_right", "hungry", "eating", "fainted", "sleep"]
        
        # Base path for assets
        base_path = f"assets/{self.pet_type}"
        
        for anim_name in animation_names:
            file_path = os.path.join(base_path, f"{anim_name}.png")
            
            try:
                # Try to load the image
                surface = pygame.image.load(file_path)
                animations[anim_name] = surface
            except (pygame.error, FileNotFoundError):
                # Create placeholder rectangle if file is missing
                placeholder = pygame.Surface((100, 100))
                
                # Different colors for different animations
                color_map = {
                    "idle": (100, 100, 255),      # Blue
                    "walk_left": (100, 255, 100),  # Green
                    "walk_right": (100, 255, 100), # Green
                    "hungry": (255, 200, 100),     # Orange
                    "eating": (255, 255, 100),     # Yellow
                    "fainted": (150, 150, 150),    # Gray
                    "sleep": (200, 150, 255)       # Purple (sleeping)
                }
                
                placeholder.fill(color_map.get(anim_name, (200, 200, 200)))
                animations[anim_name] = placeholder
                
                print(f"Warning: Could not load {file_path}, using placeholder")
        
        return animations
    
    def play_animation(self, animation_name, duration=None):
        """
        Set the current animation with optional duration.
        
        Args:
            animation_name: Name of animation to play ('idle', 'walk_left', etc.)
            duration: Optional duration in seconds. If set, animation will return to idle after duration.
        """
        if animation_name in self.animations:
            self.current_animation = animation_name
            self.animation_duration = duration
            self.animation_timer = 0
        else:
            print(f"Warning: Animation '{animation_name}' not found")
    
    def update(self, delta_time):
        """
        Update animation state and handle timed animations.
        Returns to idle animation when timed animation completes.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        # If we have a timed animation
        if self.animation_duration is not None:
            self.animation_timer += delta_time
            
            # Check if animation duration has elapsed
            if self.animation_timer >= self.animation_duration:
                # Return to idle
                self.current_animation = "idle"
                self.animation_duration = None
                self.animation_timer = 0
    
    def get_current_sprite(self):
        """
        Get the current animation sprite surface.
        
        Returns:
            pygame.Surface: Current animation sprite
        """
        return self.animations.get(self.current_animation, self.animations["idle"])
