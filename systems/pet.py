"""
Pet System
Main pet class that manages pet state, behavior, and interactions.
"""

from systems.stat_manager import StatManager
from systems.animation import AnimationController
from systems.auto_movement import AutoMovementSystem
from systems.score import ScoreCalculator


class Pet:
    """
    Main pet class that handles all pet interactions and state management.
    
    Attributes:
        pet_type (str): Type of pet ('cat' or 'dog')
        stats (StatManager): Pet statistics manager
        animation (AnimationController): Animation controller
        auto_movement (AutoMovementSystem): Auto movement system
        score (ScoreCalculator): Score calculator
        position (tuple): Pet position on screen (x, y)
        is_sleeping (bool): Whether pet is in sleep mode
        sleep_timer (float): Timer for energy regeneration during sleep
    """
    
    BASE_WIDTH = 1920
    BASE_HEIGHT = 1080
    
    def __init__(self, pet_type, screen_width=BASE_WIDTH, screen_height=BASE_HEIGHT):
        """
        Initialize pet with specified type.
        
        Args:
            pet_type (str): Type of pet ('cat' or 'dog')
        """
        self.pet_type = pet_type
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.scale_x = self.screen_width / self.BASE_WIDTH
        self.scale_y = self.screen_height / self.BASE_HEIGHT
        self.stats = StatManager()
        self.animation = AnimationController(pet_type)
        self.auto_movement = AutoMovementSystem(self)
        self.score = ScoreCalculator()
        
        # Special positions for interactions scaled from the original 1920x1080 layout
        self.food_bowl_position = (self._scale_x(400), self._scale_y(900))  # Sol altta yemek kabı
        self.bed_position = (self._scale_x(925), self._scale_y(505))  # Yukarı ortada yuvarlak minder
        self.ground_y = self._scale_y(850)  # Yer seviyesi (halının üstü)
        self.center_position = (self.screen_width / 2, self.ground_y)
        self.movement_bounds = (self._scale_x(250), self._scale_x(1670))
        self.mouse_spawn_bounds = {
            "min_x": self._scale_x(400),
            "max_x": self._scale_x(1520),
            "min_y": self._scale_y(600),
            "max_y": self._scale_y(900)
        }
        self.mouse_play_bounds = {
            "min_x": self._scale_x(300),
            "max_x": self._scale_x(1620),
            "min_y": self._scale_y(500),
            "max_y": self._scale_y(950)
        }
        self.cat_play_y_bounds = (self._scale_y(600), self._scale_y(950))
        
        self.position = self.center_position  # Ortada yerde başla
        self.target_position = None  # Hedef pozisyon
        self.is_moving_to_target = False
        self.is_sleeping = False
        self.sleep_timer = 0
        
        # Interaction cooldowns and limits
        self.last_feed_time = 0
        self.feed_cooldown = 3.0  # 3 saniye bekleme (daha hızlı)
        self.feeds_in_session = 0  # Bu oturumda kaç kez yedirildi
        self.max_feeds_before_sick = 4  # 4 yemekten sonra hasta olur (daha toleranslı)
        
        self.last_pet_time = 0
        self.pet_cooldown = 2.0  # 2 saniye bekleme (daha hızlı)
        
        self.last_play_time = 0
        self.play_cooldown = 8.0  # 8 saniye bekleme (biraz daha hızlı)
        
        self.last_sleep_time = 0
        self.sleep_cooldown = 2.0  # Sleep için de cooldown
        
        # Visual effects
        self.heart_effect_timer = 0
        self.show_heart_effect = False
        self.hearts = []  # Multiple hearts for pet effect
        
        # Play mode
        self.is_playing = False
        self.play_timer = 0
        self.play_direction_timer = 0
        self.play_direction_interval = 0.3
        
        # Mouse chase game
        self.mouse_position = None
        self.mouse_speed = 120   # mouse speed 
        self.chase_speed = 140   # cat chase speed (slightly faster)
        self.mouse_direction_timer = 0
        self.mouse_direction_change_interval = 0.8  # Change direction every 0.8 seconds
        self.mouse_caught = False
        
        # 2D mouse movement
        self.mouse_velocity = [0, 0]  # [x, y] velocity
        
        # Pending actions (execute when reaching target)
        self.pending_feed = None  # Will contain food_type when feeding
        self.pending_action = None  # 'feed', 'sleep', etc.
    
    def feed(self, food_type="normal"):
        """
        Feed the pet to increase hunger and happiness.
        Triggers eating animation and awards points.
        Has cooldown and overfeeding protection.
        
        Args:
            food_type (str): Type of food ('normal', 'fish', 'bone')
        
        Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7
        """
        import time
        current_time = time.time()
        
        # Don't allow feeding while sleeping, fainted, moving, or playing
        if (self.is_sleeping or self.get_mood() == "Sick/Fainted" or 
            self.is_moving_to_target or self.is_playing):
            return False
        
        # Check cooldown
        if current_time - self.last_feed_time < self.feed_cooldown:
            return False
        
        # Check if pet is already full (hunger > 80)
        if self.stats.hunger > 80:
            # Overfeeding check
            self.feeds_in_session += 1
            
            if self.feeds_in_session >= self.max_feeds_before_sick:
                # Pet gets sick from overfeeding!
                self.stats.modify_stat('hunger', -50)  # Lose hunger from being sick
                self.stats.modify_stat('happiness', -30)  # Unhappy from being sick
                self.score.add_points("overfeed_penalty")  # -100 points
                self.feeds_in_session = 0  # Reset counter
                self.animation.play_animation("fainted", duration=3.0)
                self.last_feed_time = current_time
                return True
        else:
            # Reset feed counter if pet was actually hungry
            if self.stats.hunger < 50:
                self.feeds_in_session = 0
        
        # Normal feeding - just start movement, don't eat yet
        self.last_feed_time = current_time
        
        # Set pending feed action
        self.pending_feed = food_type
        self.pending_action = 'feed'
        
        # Move to food bowl
        self.target_position = self.food_bowl_position
        self.is_moving_to_target = True
        
        return True
    
    def _scale_x(self, value):
        """Scale X coordinate from base 1920 width."""
        return value * self.scale_x
    
    def _scale_y(self, value):
        """Scale Y coordinate from base 1080 height."""
        return value * self.scale_y
    
    def pet(self):
        """
        Pet the animal to increase happiness and award points.
        Shows heart effect and has cooldown.
        
        Requirements: 9.1, 9.2
        """
        import time
        current_time = time.time()
        
        # Don't allow petting while sleeping, fainted, moving, or playing
        if (self.is_sleeping or self.get_mood() == "Sick/Fainted" or 
            self.is_moving_to_target or self.is_playing):
            return False
        
        # Check cooldown
        if current_time - self.last_pet_time < self.pet_cooldown:
            return False
        
        self.last_pet_time = current_time
        
        # Increase happiness by 15
        self.stats.modify_stat('happiness', 15)
        
        # Create multiple hearts effect
        import random
        for i in range(random.randint(3, 5)):  # 3-5 hearts
            heart = {
                'x': self.position[0] + random.randint(-30, 30),
                'y': self.position[1] - 50,
                'timer': 2.0 + (i * 0.2),  # Staggered timing
                'speed': random.randint(30, 60)  # Different speeds
            }
            self.hearts.append(heart)
        
        # Award points (using minigame points as per design)
        self.score.add_points("minigame")
        
        # Check if happiness reached max for bonus points
        if self.stats.happiness >= 100:
            self.score.add_points("happiness_max")
            
        return True
    
    def play_minigame(self):
        """
        Play a minigame with the pet.
        Decreases energy, increases happiness, and awards points.
        Has cooldown and energy requirements.
        
        Requirements: 9.3, 9.4
        """
        import time
        current_time = time.time()
        
        # Don't allow playing while sleeping, fainted, moving, or already playing
        if (self.is_sleeping or self.get_mood() == "Sick/Fainted" or 
            self.is_moving_to_target or self.is_playing):
            return False
        
        # Check cooldown
        if current_time - self.last_play_time < self.play_cooldown:
            return False
        
        # Check if pet has enough energy
        if self.stats.energy < 15:  # Reasonable requirement
            return False
        
        self.last_play_time = current_time
        
        # Decrease energy by 12 (balanced)
        self.stats.modify_stat('energy', -12)
        
        # Increase happiness by 20 (balanced)
        self.stats.modify_stat('happiness', 20)
        
        # Start mouse chase game
        self.is_playing = True
        self.play_timer = 15.0  # Maximum 15 seconds (safety timeout)
        self.mouse_caught = False
        
        # Spawn mouse at random position (2D movement area)
        import random
        spawn_bounds = self.mouse_spawn_bounds
        self.mouse_position = (
            random.uniform(spawn_bounds["min_x"], spawn_bounds["max_x"]),
            random.uniform(spawn_bounds["min_y"], spawn_bounds["max_y"])
        )
        
        # Award 5 points (increased from 3)
        self.score.add_points("minigame")
        
        # Check if happiness reached max for bonus points
        if self.stats.happiness >= 100:
            self.score.add_points("happiness_max")
            
        return True
    
    def sleep(self):
        """
        Enter or exit sleep mode.
        In sleep mode, energy regenerates over time and other interactions are disabled.
        
        Requirements: 9.5, 9.6, 9.7
        """
        import time
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_sleep_time < self.sleep_cooldown:
            return False
        
        self.last_sleep_time = current_time
        
        # Don't allow sleep while moving or playing
        if self.is_moving_to_target or self.is_playing:
            return False
            
        if not self.is_sleeping:
            # Enter sleep mode first
            self.is_sleeping = True
            self.sleep_timer = 0
            
            # Then move to bed
            self.target_position = self.bed_position
            self.is_moving_to_target = True
        else:
            # Exit sleep mode
            self.is_sleeping = False
            self.sleep_timer = 0
            self.animation.play_animation("idle")
            
            # Move back to center (ground level)
            self.target_position = self.center_position
            self.is_moving_to_target = True
            
        return True
    
    def get_mood(self):
        """
        Calculate and return current mood based on stat thresholds.
        
        Returns:
            str: Current mood ('Happy', 'Normal', 'Hungry', 'Sleepy', 'Sick/Fainted')
        
        Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6
        """
        # Check for fainted/sick state first (highest priority)
        if self.stats.hunger == 0 or self.stats.get_health_rating() < 20:
            return "Sick/Fainted"
        
        # Check for hungry state
        if self.stats.hunger < 20:
            return "Hungry"
        
        # Check for sleepy state
        if self.stats.energy < 20:
            return "Sleepy"
        
        # Check for happy state
        if self.stats.hunger > 70 and self.stats.happiness > 70:
            return "Happy"
        
        # Default to normal state
        if 40 <= self.stats.hunger <= 70 and 40 <= self.stats.happiness <= 70:
            return "Normal"
        
        # If stats are in between, default to Normal
        return "Normal"
    
    def _execute_feeding(self):
        """Execute the actual feeding when pet reaches food bowl."""
        if self.pending_feed is None:
            return
        
        food_type = self.pending_feed
        
        # Increase hunger by 30
        self.stats.modify_stat('hunger', 30)
        
        # Increase happiness by 10
        self.stats.modify_stat('happiness', 10)
        
        # Bonus food logic
        if food_type == "fish" and self.pet_type == "cat":
            # Fish for cat: +15 additional happiness
            self.stats.modify_stat('happiness', 15)
        elif food_type == "bone" and self.pet_type == "dog":
            # Bone for dog: +15 additional happiness
            self.stats.modify_stat('happiness', 15)
        
        # Trigger eating animation for 2 seconds
        self.animation.play_animation("eating", duration=2.0)
        
        # Award 5 points
        self.score.add_points("feed")
        
        # Check if happiness reached max for bonus points
        if self.stats.happiness >= 100:
            self.score.add_points("happiness_max")
        
        # Clear pending action
        self.pending_feed = None
        self.pending_action = None
    
    def _update_mouse_2d(self, delta_time):
        """Update mouse position in 2D - mouse runs in circles and patterns."""
        if not self.mouse_position:
            return
        
        import random
        import math
        
        self.mouse_direction_timer += delta_time
        
        cat_x, cat_y = self.position
        mouse_x, mouse_y = self.mouse_position
        
        # Calculate distance to cat
        dx = mouse_x - cat_x
        dy = mouse_y - cat_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Mouse behavior: panic if cat is close, otherwise move in patterns
        if distance < 150:  # Cat is close - panic mode!
            # Run away from cat with some randomness
            if distance > 0:
                escape_x = (dx / distance) + random.uniform(-0.5, 0.5)
                escape_y = (dy / distance) + random.uniform(-0.5, 0.5)
            else:
                escape_x = random.uniform(-1, 1)
                escape_y = random.uniform(-1, 1)
            
            self.mouse_velocity[0] = escape_x * 1.5  # Panic speed multiplier
            self.mouse_velocity[1] = escape_y * 1.5
        else:
            # Cat is far - move in interesting patterns
            if self.mouse_direction_timer >= self.mouse_direction_change_interval:
                # Choose random movement pattern
                pattern = random.choice(['circle', 'zigzag', 'random'])
                
                if pattern == 'circle':
                    # Circular movement
                    angle = random.uniform(0, 2 * math.pi)
                    self.mouse_velocity[0] = math.cos(angle)
                    self.mouse_velocity[1] = math.sin(angle) * 0.7  # Less vertical movement
                elif pattern == 'zigzag':
                    # Zigzag pattern
                    self.mouse_velocity[0] = random.choice([-1, 1])
                    self.mouse_velocity[1] = random.choice([-0.8, 0.8])
                else:
                    # Random movement
                    self.mouse_velocity[0] = random.uniform(-1, 1)
                    self.mouse_velocity[1] = random.uniform(-0.8, 0.8)
                
                self.mouse_direction_timer = 0
                self.mouse_direction_change_interval = random.uniform(0.6, 1.2)
        
        # Apply movement
        move_distance = self.mouse_speed * delta_time
        new_x = mouse_x + (self.mouse_velocity[0] * move_distance)
        new_y = mouse_y + (self.mouse_velocity[1] * move_distance)
        
        # Bounce off boundaries scaled to current resolution
        min_x = self.mouse_play_bounds["min_x"]
        max_x = self.mouse_play_bounds["max_x"]
        min_y = self.mouse_play_bounds["min_y"]
        max_y = self.mouse_play_bounds["max_y"]
        
        if new_x <= min_x:
            new_x = min_x
            self.mouse_velocity[0] = abs(self.mouse_velocity[0])  # Bounce right
        elif new_x >= max_x:
            new_x = max_x
            self.mouse_velocity[0] = -abs(self.mouse_velocity[0])  # Bounce left
        
        if new_y <= min_y:  # Top boundary
            new_y = min_y
            self.mouse_velocity[1] = abs(self.mouse_velocity[1])  # Bounce down
        elif new_y >= max_y:  # Bottom boundary
            new_y = max_y
            self.mouse_velocity[1] = -abs(self.mouse_velocity[1])  # Bounce up
        
        self.mouse_position = (new_x, new_y)
    
    def _chase_mouse_2d(self, delta_time):
        """Make cat chase the mouse in 2D."""
        if not self.mouse_position:
            return False
        
        import math
        
        cat_x, cat_y = self.position
        mouse_x, mouse_y = self.mouse_position
        
        # Calculate distance to mouse
        dx = mouse_x - cat_x
        dy = mouse_y - cat_y
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Check if caught mouse
        if distance < 60:  # Caught!
            self.mouse_caught = True
            return True
        
        # Move cat towards mouse in 2D
        move_distance = self.chase_speed * delta_time
        
        if distance > 0:
            # Normalize direction and move in both X and Y
            move_x = (dx / distance) * move_distance
            move_y = (dy / distance) * move_distance * 0.7  # Slightly slower vertical movement
            
            # Update cat position in 2D
            new_x = cat_x + move_x
            new_y = cat_y + move_y
            
            # Keep cat in bounds using scaled play area
            left_bound, right_bound = self.movement_bounds
            min_play_y, max_play_y = self.cat_play_y_bounds
            new_x = max(left_bound, min(right_bound, new_x))
            new_y = max(min_play_y, min(max_play_y, new_y))
            
            # Update animation based on primary direction (X axis)
            if abs(move_x) > abs(move_y):  # Horizontal movement is dominant
                if move_x < 0:
                    self.animation.play_animation("walk_left")
                else:
                    self.animation.play_animation("walk_right")
            else:  # Vertical movement is dominant, but still use horizontal animations
                if move_x < 0:
                    self.animation.play_animation("walk_left")
                else:
                    self.animation.play_animation("walk_right")
            
            self.position = (new_x, new_y)
        
        return False
    
    def _move_to_target(self, delta_time):
        """
        Move pet towards target position.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        if not self.is_moving_to_target or self.target_position is None:
            return
        
        # Calculate direction and distance
        target_x, target_y = self.target_position
        current_x, current_y = self.position
        
        dx = target_x - current_x
        dy = target_y - current_y
        distance = (dx**2 + dy**2) ** 0.5
        
        # Check if reached target
        if distance < 5:
            self.position = self.target_position
            self.is_moving_to_target = False
            
            # Handle arrival at specific locations
            if self.target_position == self.bed_position and self.is_sleeping:
                # Arrived at bed for sleeping
                self.animation.play_animation("sleep")  # Sleep animation
            elif self.target_position == self.food_bowl_position and self.pending_action == 'feed':
                # Arrived at food bowl - now actually eat!
                self._execute_feeding()
            else:
                # Default: return to idle
                self.animation.play_animation("idle")
            
            self.target_position = None
            return
        
        # Move towards target
        speed = 100  # pixels per second
        move_distance = speed * delta_time
        
        if distance > 0:
            # Normalize and move
            dx = (dx / distance) * move_distance
            dy = (dy / distance) * move_distance
            
            # Update position
            self.position = (current_x + dx, current_y + dy)
            
            # Update animation based on direction
            if dx < 0:
                self.animation.play_animation("walk_left")
            elif dx > 0:
                self.animation.play_animation("walk_right")
    
    def update(self, delta_time):
        """
        Update pet state including stats, animations, and auto-movement.
        
        Args:
            delta_time (float): Time elapsed since last update in seconds
        
        Requirements: All pet-related requirements
        """
        # Always update stats first
        self.stats.update(delta_time)
        
        # Check for critical states that override everything
        mood = self.get_mood()
        
        # Handle fainted state (highest priority)
        if mood == "Sick/Fainted":
            if self.animation.current_animation != "fainted":
                self.animation.play_animation("fainted")
            self.is_sleeping = False  # Can't sleep when fainted
            # Don't update movement or other systems when fainted
            self.animation.update(delta_time)
            self.score.check_survival_bonus()
            return
        
        # Handle target movement (yemek kabı veya yatağa gitme)
        if self.is_moving_to_target:
            self._move_to_target(delta_time)
        # Handle sleep mode
        elif self.is_sleeping:
            self.sleep_timer += delta_time
            
            # Regenerate energy over time (10 energy per 10 seconds)
            if self.sleep_timer >= 1.0:  # Every second
                self.stats.modify_stat('energy', 1)
                self.sleep_timer = 0
            
            # Auto-exit sleep when energy is full
            if self.stats.energy >= 100:
                self.is_sleeping = False
                self.animation.play_animation("idle")
        else:
            # Update auto movement only when not sleeping, not fainted, and not playing
            if not self.is_playing:
                self.auto_movement.update(delta_time)
        
        # Update animations
        self.animation.update(delta_time)
        
        # Update multiple hearts effect
        for heart in self.hearts[:]:  # Copy list to avoid modification during iteration
            heart['timer'] -= delta_time
            heart['y'] -= heart['speed'] * delta_time  # Float up
            if heart['timer'] <= 0:
                self.hearts.remove(heart)
        
        # Update mouse chase game
        if self.is_playing and self.mouse_position and not self.mouse_caught:
            self.play_timer -= delta_time
            
            # Move mouse in 2D
            self._update_mouse_2d(delta_time)
            
            # Chase mouse
            caught = self._chase_mouse_2d(delta_time)
            
            # End play mode if caught or timeout
            if caught or self.play_timer <= 0:
                self.is_playing = False
                self.mouse_position = None
                self.mouse_caught = False
                
                # Return cat to ground level
                cat_x, cat_y = self.position
                self.position = (cat_x, self.ground_y)
                
                self.animation.play_animation("idle")
        
        # Update animation based on mood (only if not in a timed animation and not sleeping)
        if self.animation.animation_duration is None and not self.is_sleeping:
            if mood == "Hungry" and self.animation.current_animation == "idle":
                # Show hungry animation when idle and hungry
                self.animation.play_animation("hungry")
            elif mood == "Happy" or mood == "Normal":
                # Return to idle if we were showing hungry animation
                if self.animation.current_animation == "hungry":
                    self.animation.play_animation("idle")
        elif self.is_sleeping and not self.is_moving_to_target:
            # Force sleep animation while sleeping (unless moving to bed)
            if self.animation.current_animation != "sleep":
                self.animation.play_animation("sleep")
        
        # Check survival bonus
        self.score.check_survival_bonus()
