"""
Game Screen for the Virtual Pet Game.
Main gameplay screen with pet interaction and stat display.
"""

import pygame
import time
from screens.base_screen import Screen
from systems.pet import Pet
from utils.webhook import WebhookClient


class GameScreen(Screen):
    """
    Main gameplay screen where players interact with their pet.
    Redesigned with a soft, pastel theme to match the cat aesthetic.
    """
    
    def __init__(self, screen_width: int, screen_height: int, switch_screen_callback, config, pet_type: str = "cat"):
        """Initialize the game screen with themed UI."""
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.switch_screen = switch_screen_callback
        self.config = config
        
        # Initialize pet with current screen dimensions
        self.pet = Pet(pet_type, screen_width, screen_height)
        self.pet_scale = 0.7  # shrink sprites slightly to fit the new layout
        
        # Initialize webhook client
        self.webhook_client = WebhookClient(config)
        self.webhook_timer = 0
        self.webhook_interval = 60  # 60 saniyede bir gönder
        
        # Load player's previous score from webhook
        self._load_player_score()
        
        # Load background
        self.background = self._load_background()
        
        # Theme Colors (Pastel/Soft)
        self.colors = {
            'text': (90, 70, 70),          # Dark warm grey
            'text_light': (255, 255, 255), # White
            'panel_bg': (255, 255, 255, 200), # Semi-transparent white
            'shadow': (0, 0, 0, 50),       # Soft shadow
            
            # Stat Colors
            'hunger': (255, 160, 122),     # Light Salmon
            'happiness': (255, 218, 185),  # Peach Puff
            'energy': (176, 196, 222),     # Light Steel Blue
            
            # Button Colors
            'btn_feed': (255, 182, 193),   # Light Pink
            'btn_pet': (255, 228, 181),    # Moccasin
            'btn_play': (173, 216, 230),   # Light Blue
            'btn_sleep': (221, 160, 221),  # Plum
            'btn_menu': (211, 211, 211),   # Light Gray
            'btn_board': (240, 230, 140)   # Khaki
        }
        
        # Define UI elements
        self.buttons = self._create_buttons()
        self.hovered_button = None
        
    def _load_background(self):
        """Load and scale background."""
        try:
            background = pygame.image.load("assets/ui/cat_menu.png")
            return pygame.transform.scale(background, (self.screen_width, self.screen_height))
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load assets/ui/cat_menu.png: {e}")
            surface = pygame.Surface((self.screen_width, self.screen_height))
            surface.fill((255, 240, 245))  # Lavender Blush fallback
            return surface
            
    def _create_buttons(self) -> dict:
        """
        Create buttons with a new layout:
        - Action buttons (Feed, Pet, Play, Sleep) centered at bottom.
        - Navigation buttons (Menu, Rank) at top right, sleek design.
        """
        buttons = {}
        
        # 1. Action Buttons (Bottom Dock)
        action_names = ["feed", "pet", "play", "sleep"]
        btn_width = 120
        btn_height = 50
        spacing = 15
        
        total_width = (btn_width * len(action_names)) + (spacing * (len(action_names) - 1))
        start_x = (self.screen_width - total_width) // 2
        bottom_y = self.screen_height - 80
        
        for i, name in enumerate(action_names):
            rect = pygame.Rect(start_x + (i * (btn_width + spacing)), bottom_y, btn_width, btn_height)
            
            if name == "feed":
                text = "FEED"
                color = self.colors['btn_feed']
                action = self._create_feed_action()
            elif name == "pet":
                text = "PET"
                color = self.colors['btn_pet']
                action = self._create_pet_action()
            elif name == "play":
                text = "PLAY"
                color = self.colors['btn_play']
                action = self._create_play_action()
            else: # sleep
                text = "SLEEP"
                color = self.colors['btn_sleep']
                action = self._create_sleep_action()
            
            buttons[name] = {
                "rect": rect,
                "text": text,
                "action": action,
                "color": color,
                "type": "action",
                "base_y": bottom_y
            }
            
        # 2. Navigation Buttons (Top Right Corner)
        nav_width = 80
        nav_height = 35
        margin = 20
        spacing = 10
        
        # Rank (Rightmost)
        buttons["leaderboard"] = {
            "rect": pygame.Rect(self.screen_width - nav_width - margin, margin, nav_width, nav_height),
            "text": "RANK",
            "action": self._create_leaderboard_action(),
            "color": (255, 255, 255), # White background
            "type": "nav",
            "base_y": margin
        }
        
        # Menu (Left of Rank)
        buttons["menu"] = {
            "rect": pygame.Rect(self.screen_width - (nav_width * 2) - margin - spacing, margin, nav_width, nav_height),
            "text": "MENU",
            "action": self._create_menu_action(),
            "color": (255, 255, 255), # White background
            "type": "nav",
            "base_y": margin
        }
            
        return buttons
    
    def _create_feed_action(self):
        def feed_and_update():
            self.pet.feed()
            self._send_stats_to_webhook(force=True)
        return feed_and_update
    
    def _create_pet_action(self):
        def pet_and_update():
            self.pet.pet()
            self._send_stats_to_webhook(force=True)
        return pet_and_update
    
    def _create_play_action(self):
        def play_and_update():
            self.pet.play_minigame()
            self._send_stats_to_webhook(force=True)
        return play_and_update
    
    def _create_sleep_action(self):
        def sleep_and_update():
            self.pet.sleep()
            self._send_stats_to_webhook(force=True)
        return sleep_and_update
    
    def _create_menu_action(self):
        return lambda: self.switch_screen("main_menu")
    
    def _create_leaderboard_action(self):
        return lambda: self.switch_screen("leaderboard")

    def _draw_stats_panel(self, surface):
        """Draw stats as a clean vertical sidebar on the left, including Mood."""
        # Panel background (vertical strip)
        panel_width = 240
        panel_height = 230
        x_pos = 20
        y_pos = 20  # Moved up to top left
        
        # Glassmorphism effect (Semi-transparent white with border)
        s = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 255, 255, 160), s.get_rect(), border_radius=20)
        surface.blit(s, (x_pos, y_pos))
        
        # White border for the panel
        pygame.draw.rect(surface, (255, 255, 255), (x_pos, y_pos, panel_width, panel_height), 2, border_radius=20)
        
        font_label = pygame.font.Font(None, 24)
        font_val = pygame.font.Font(None, 24)
        font_mood = pygame.font.Font(None, 32)
        
        # 1. Draw Mood at the top
        mood = self.pet.get_mood()
        mood_surface = font_mood.render(f"Mood: {mood}", True, self.colors['text'])
        mood_rect = mood_surface.get_rect(center=(x_pos + panel_width // 2, y_pos + 35))
        surface.blit(mood_surface, mood_rect)
        
        # Divider
        pygame.draw.line(surface, (255, 255, 255), (x_pos + 30, y_pos + 60), (x_pos + panel_width - 30, y_pos + 60), 2)
        
        # 2. Draw Stats
        stats = [
            ('Hunger', self.pet.stats.hunger, self.colors['hunger']),
            ('Happiness', self.pet.stats.happiness, self.colors['happiness']),
            ('Energy', self.pet.stats.energy, self.colors['energy']),
        ]
        
        padding_x = 25
        bar_height = 14
        spacing = 48
        start_y = y_pos + 80
        
        for i, (name, value, color) in enumerate(stats):
            current_y = start_y + (i * spacing)
            
            # Label (Left aligned)
            label = font_label.render(name.upper(), True, (100, 100, 100))
            surface.blit(label, (x_pos + padding_x, current_y))
            
            # Value Text (Right aligned, same line as label)
            val_text = font_val.render(f"{int(value)}%", True, (80, 80, 80))
            val_rect = val_text.get_rect(topright=(x_pos + panel_width - padding_x, current_y))
            surface.blit(val_text, val_rect)
            
            # Bar Background (Below text)
            bar_y = current_y + 22
            bar_max_width = panel_width - (padding_x * 2)
            bar_bg_rect = pygame.Rect(x_pos + padding_x, bar_y, bar_max_width, bar_height)
            pygame.draw.rect(surface, (230, 230, 230), bar_bg_rect, border_radius=7)
            
            # Bar Fill
            fill_width = int((value / 100) * bar_max_width)
            if fill_width > 0:
                fill_rect = pygame.Rect(x_pos + padding_x, bar_y, fill_width, bar_height)
                pygame.draw.rect(surface, color, fill_rect, border_radius=7)

    def _draw_mood_score(self, surface):
        """Draw Score centered at top, minimalist design."""
        score = int(self.pet.score.get_final_score(self.pet.stats.get_health_rating()))
        
        font_score = pygame.font.Font(None, 60)
        font_label = pygame.font.Font(None, 24)
        
        # Text with shadow for readability
        score_str = str(score)
        label_str = "SCORE"
        
        # Calculate positions
        center_x = self.screen_width // 2
        top_y = 30
        
        # Draw Shadow first
        shadow_offset = 2
        
        # Label Shadow & Text
        label_surf = font_label.render(label_str, True, (255, 255, 255))
        label_shadow = font_label.render(label_str, True, (0, 0, 0, 100))
        label_rect = label_surf.get_rect(center=(center_x, top_y))
        
        surface.blit(label_shadow, (label_rect.x + shadow_offset, label_rect.y + shadow_offset))
        surface.blit(label_surf, label_rect)
        
        # Score Shadow & Text
        score_surf = font_score.render(score_str, True, (255, 215, 0)) # Gold
        score_shadow = font_score.render(score_str, True, (0, 0, 0, 50))
        score_rect = score_surf.get_rect(center=(center_x, top_y + 35))
        
        surface.blit(score_shadow, (score_rect.x + shadow_offset, score_rect.y + shadow_offset))
        surface.blit(score_surf, score_rect)

    def _draw_buttons(self, surface):
        font = pygame.font.Font(None, 24)
        font_bold = pygame.font.Font(None, 28)
        
        for name, data in self.buttons.items():
            rect = data["rect"]
            color = data["color"]
            is_nav = data.get("type") == "nav"
            
            # Shadow
            shadow_rect = rect.copy()
            shadow_rect.y += 4
            pygame.draw.rect(surface, (0, 0, 0, 30), shadow_rect, border_radius=15 if not is_nav else 10)
            
            # Button Body
            pygame.draw.rect(surface, color, rect, border_radius=15 if not is_nav else 10)
            
            # White Border / Highlight
            pygame.draw.rect(surface, (255, 255, 255), rect, 3, border_radius=15 if not is_nav else 10)
            
            # Text
            f = font_bold if not is_nav else font
            text = f.render(data["text"], True, self.colors['text'])
            text_rect = text.get_rect(center=rect.center)
            surface.blit(text, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(pygame.mouse.get_pos())
        elif event.type == pygame.MOUSEMOTION:
            self._update_hover(pygame.mouse.get_pos())

    def _handle_click(self, mouse_pos):
        for data in self.buttons.values():
            if data["rect"].collidepoint(mouse_pos):
                data["action"]()
                break

    def _update_hover(self, mouse_pos):
        self.hovered_button = None
        for name, data in self.buttons.items():
            if data["rect"].collidepoint(mouse_pos):
                self.hovered_button = name
                break

    def update(self, delta_time):
        self.pet.update(delta_time)
        
        # Animate hover effect
        for name, data in self.buttons.items():
            target_y = data["base_y"] - 5 if name == self.hovered_button else data["base_y"]
            # Simple lerp or direct set for responsiveness
            data["rect"].y = target_y

        self.webhook_timer += delta_time
        if self.webhook_timer >= self.webhook_interval:
            self._send_stats_to_webhook()
            self.webhook_timer = 0

    def _load_player_score(self):
        """Load player's previous score from webhook on game start"""
        try:
            player_name = self.config.get("player_name", self.config.get("player_id", "player123"))
            previous_score = self.webhook_client.get_player_score(player_name)
            
            if previous_score > 0:
                # Set pet's score to previous score (doğru field: score)
                self.pet.score.score = int(previous_score)
                print(f"Loaded previous score for {player_name}: {previous_score}")
            else:
                print(f"No previous score found for {player_name}, starting fresh")
                
        except Exception as e:
            print(f"Error loading previous score: {e}")
    
    def _send_stats_to_webhook(self, force=False):
        player_id = self.config.get("player_id", "player123")
        player_name = self.config.get("player_name", player_id)
        stats_dict = self.pet.stats.to_dict()
        current_score = self.pet.score.get_final_score(self.pet.stats.get_health_rating())
        
        # Sadece force=True veya periyodik gönderimde gönder
        if force:
            print(f"Force sending score to webhook: {current_score} for player: {player_name}")
            self.webhook_client.send_stats(player_name, current_score, player_id, stats_dict)
        else:
            print(f"Periodic score update: {current_score} for player: {player_name}")
            self.webhook_client.send_stats(player_name, current_score, player_id, stats_dict)

    def render(self, surface):
        # Draw background
        surface.blit(self.background, (0, 0))
        
        # Draw UI elements
        self._draw_stats_panel(surface)
        self._draw_mood_score(surface)
        self._draw_pet(surface)
        self._draw_buttons(surface)

    def _draw_pet(self, surface):
        sprite = self.pet.animation.get_current_sprite()
        if sprite:
            # Scale sprite overall to keep the cat inside the carpet area
            scale = self.pet_scale
            if self.pet.is_sleeping and not self.pet.is_moving_to_target:
                # Sleeping pose looks better when slightly smaller
                scale *= 0.85
            
            if scale != 1.0:
                original_size = sprite.get_size()
                new_size = (max(1, int(original_size[0] * scale)), max(1, int(original_size[1] * scale)))
                sprite = pygame.transform.smoothscale(sprite, new_size)
            
            rect = sprite.get_rect(center=self.pet.position)
            surface.blit(sprite, rect)
            
            # Draw multiple hearts effect
            for heart in self.pet.hearts:
                self._draw_heart_effect(surface, (heart['x'], heart['y']))
            
            # Draw mouse if playing
            if self.pet.is_playing and self.pet.mouse_position:
                self._draw_mouse(surface, self.pet.mouse_position)
        else:
            # Placeholder shadow
            shadow_rect = pygame.Rect(0, 0, 100, 20)
            shadow_rect.center = (self.pet.position[0], self.pet.position[1] + 60)
            s = pygame.Surface((100, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 50), s.get_rect())
            surface.blit(s, shadow_rect)
    
    def _draw_heart_effect(self, surface, heart_position):
        """Draw floating heart effect."""
        heart_x, heart_y = heart_position
        
        # Draw heart shape using two circles and a triangle
        heart_size = 12
        
        # Add some transparency based on remaining time
        alpha = 200  # Semi-transparent
        
        # Create surface for heart with alpha
        heart_surface = pygame.Surface((heart_size * 2, heart_size * 2), pygame.SRCALPHA)
        
        # Left circle
        pygame.draw.circle(heart_surface, (255, 100, 150, alpha), 
                         (heart_size//2, heart_size//2), heart_size//3)
        # Right circle  
        pygame.draw.circle(heart_surface, (255, 100, 150, alpha), 
                         (heart_size + heart_size//2, heart_size//2), heart_size//3)
        # Bottom triangle
        points = [
            (heart_size, heart_size + heart_size//2),
            (heart_size//3, heart_size//2),
            (heart_size + heart_size//1.5, heart_size//2)
        ]
        pygame.draw.polygon(heart_surface, (255, 100, 150, alpha), points)
        
        # Blit to main surface
        surface.blit(heart_surface, (int(heart_x - heart_size), int(heart_y - heart_size)))
    
    def _draw_mouse(self, surface, mouse_position):
        """Draw the mouse that cat is chasing."""
        mouse_x, mouse_y = mouse_position
        
        # Bigger mouse representation
        mouse_size = 15  # Much bigger!
        
        # Mouse body (light gray oval)
        body_rect = pygame.Rect(int(mouse_x - mouse_size), int(mouse_y - mouse_size), 
                               mouse_size * 2, mouse_size * 1.3)
        pygame.draw.ellipse(surface, (180, 180, 180), body_rect)
        
        # Mouse outline
        pygame.draw.ellipse(surface, (120, 120, 120), body_rect, 2)
        
        # Mouse ears (bigger circles)
        pygame.draw.circle(surface, (160, 160, 160), 
                         (int(mouse_x - 8), int(mouse_y - mouse_size + 3)), 6)
        pygame.draw.circle(surface, (160, 160, 160), 
                         (int(mouse_x + 8), int(mouse_y - mouse_size + 3)), 6)
        
        # Inner ears (pink)
        pygame.draw.circle(surface, (255, 200, 200), 
                         (int(mouse_x - 8), int(mouse_y - mouse_size + 3)), 3)
        pygame.draw.circle(surface, (255, 200, 200), 
                         (int(mouse_x + 8), int(mouse_y - mouse_size + 3)), 3)
        
        # Mouse tail (thicker curved line)
        tail_start = (int(mouse_x + mouse_size), int(mouse_y - 5))
        tail_mid = (int(mouse_x + mouse_size + 10), int(mouse_y - 15))
        tail_end = (int(mouse_x + mouse_size + 25), int(mouse_y - 8))
        
        # Draw curved tail with multiple lines
        pygame.draw.line(surface, (120, 120, 120), tail_start, tail_mid, 3)
        pygame.draw.line(surface, (120, 120, 120), tail_mid, tail_end, 3)
        
        # Mouse eyes (bigger black dots)
        pygame.draw.circle(surface, (0, 0, 0), 
                         (int(mouse_x - 5), int(mouse_y - 8)), 2)
        pygame.draw.circle(surface, (0, 0, 0), 
                         (int(mouse_x + 5), int(mouse_y - 8)), 2)
        
        # Mouse nose (tiny pink dot)
        pygame.draw.circle(surface, (255, 150, 150), 
                         (int(mouse_x), int(mouse_y - 3)), 2)
