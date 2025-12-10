"""
Settings Screen for the Virtual Pet Game.
Allows players to configure game settings.
"""

import pygame
from screens.base_screen import Screen
from utils.config import ConfigManager


class SettingsScreen(Screen):
    """
    Settings screen for configuring game options.
    
    Provides controls for:
    - Player name input
    - Volume adjustment
    - Music toggle
    - Webhook URL configuration
    - Save/Reset/Back actions
    """
    
    def __init__(self, screen_width: int, screen_height: int, config_manager: ConfigManager, switch_screen_callback):
        """
        Initialize the settings screen.
        
        Args:
            screen_width: Width of the game window
            screen_height: Height of the game window
            config_manager: ConfigManager instance for reading/writing settings
            switch_screen_callback: Callback function to switch screens
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.config_manager = config_manager
        self.switch_screen = switch_screen_callback
"""
Settings Screen for the Virtual Pet Game.
Allows players to configure game settings.
"""

import pygame
from screens.base_screen import Screen
from utils.config import ConfigManager


class SettingsScreen(Screen):
    """
    Settings screen for configuring game options.
    
    Provides controls for:
    - Player name input
    - Volume adjustment
    - Music toggle
    - Save/Reset/Back actions
    """
    
    def __init__(self, screen_width: int, screen_height: int, config_manager: ConfigManager, switch_screen_callback):
        """
        Initialize the settings screen.
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.config_manager = config_manager
        self.switch_screen = switch_screen_callback
        
        # Input fields state
        self.active_input = None
        self.player_name = str(self.config_manager.get("player_name", self.config_manager.get("player_id", "player123")))
        self.music_volume = float(self.config_manager.get("music_volume", 0.5))
        self.music_enabled = bool(self.config_manager.get("music_enabled", True))
        
        # Pixel Art Theme Colors (Retro/Earthy)
        self.colors = {
            'text': (60, 40, 30),            # Dark Brown
            'label': (100, 80, 60),          # Medium Brown
            'input_bg': (255, 245, 230),     # Cream Paper
            'input_border': (100, 80, 60),   # Brown Border
            'input_focus': (230, 150, 50),   # Orange/Gold Focus
            'slider_track': (200, 180, 160), # Beige
            'slider_fill': (100, 200, 100),  # Retro Green
            'btn_save': (80, 180, 80),       # Green
            'btn_reset': (200, 80, 80),      # Red
            'btn_music_on': (100, 200, 100),
            'btn_music_off': (200, 100, 100),
            'shadow': (40, 30, 20),          # Dark Shadow
            'success': (100, 200, 100),
            'error': (200, 80, 80)
        }

        # Try to load a pixel-like font (Monospace)
        try:
            self.font_name = pygame.font.match_font('pressstart2p', 'consolas', 'couriernew', 'monospace')
        except:
            self.font_name = None

        # Load background and keep scale info to align interactive hotspots with artwork
        self.background, self.background_rect, self.bg_scale = self._load_background()
        self.panel_rect = self._background_rect(210, 150, 980, 440)
        
        # UI elements
        self.buttons = self._create_buttons()
        self.input_fields = self._create_input_fields()
        self.slider = self._create_volume_slider()
        
        # Visual feedback
        self.hovered_button = None
        self.dragging_slider = False
        self.save_feedback = None
        self.save_feedback_timer = 0

    def _load_background(self):
        """Load and letterbox the pastel background while keeping its aspect ratio."""
        fallback_surface = pygame.Surface((self.screen_width, self.screen_height))
        fallback_surface.fill((240, 230, 200))  # Paper color fallback
        try:
            background = pygame.image.load("assets/ui/settings.png")
            original_width, original_height = background.get_size()
            
            scale = min(
                self.screen_width / original_width,
                self.screen_height / original_height
            )
            scaled_size = (int(original_width * scale), int(original_height * scale))
            scaled_bg = pygame.transform.smoothscale(background, scaled_size)
            
            surface = fallback_surface.copy()
            rect = scaled_bg.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            surface.blit(scaled_bg, rect)
            return surface, rect, scale
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load assets/ui/settings.png: {e}")
            return fallback_surface, fallback_surface.get_rect(), 1.0
    
    def _background_rect(self, x: int, y: int, width: int, height: int) -> pygame.Rect:
        """Scale a rectangle defined in the original artwork coordinates to the screen."""
        if not hasattr(self, "background_rect") or self.background_rect is None:
            return pygame.Rect(x, y, width, height)
        
        return pygame.Rect(
            int(self.background_rect.left + x * self.bg_scale),
            int(self.background_rect.top + y * self.bg_scale),
            int(width * self.bg_scale),
            int(height * self.bg_scale)
        )

    def _create_input_fields(self) -> dict:
        panel = self.panel_rect
        field_width = int(panel.width * 0.55)
        field_height = 50
        center_x = panel.centerx
        start_y = panel.top + 120
        
        return {
            "player_name": {
                "rect": pygame.Rect(center_x - field_width // 2, start_y, field_width, field_height),
                "label": "PLAYER NAME",
                "value_key": "player_name",
                "max_length": 20
            }
        }
    
    def _create_volume_slider(self) -> dict:
        panel = self.panel_rect
        slider_width = int(panel.width * 0.5)
        slider_height = 24
        center_x = panel.centerx
        slider_y = panel.top + 220
        
        return {
            "rect": pygame.Rect(center_x - slider_width // 2, slider_y, slider_width, slider_height),
            "label": "MUSIC VOLUME",
            "handle_size": 24
        }
    
    def _create_buttons(self) -> dict:
        panel = self.panel_rect
        center_x = panel.centerx
        
        # Music toggle
        toggle_width = 90
        toggle_height = 45
        toggle_y = panel.top + 290
        
        # Action buttons
        action_width = 150
        action_height = 50
        action_y = panel.bottom - 90
        
        close_rect = self._background_rect(450, 590, 500, 110)
        
        return {
            "music_on": {
                "rect": pygame.Rect(center_x - toggle_width - 10, toggle_y, toggle_width, toggle_height),
                "text": "ON",
                "action": lambda: self._set_music(True),
                "color": self.colors['btn_music_on'],
                "hover_color": (130, 230, 130)
            },
            "music_off": {
                "rect": pygame.Rect(center_x + 10, toggle_y, toggle_width, toggle_height),
                "text": "OFF",
                "action": lambda: self._set_music(False),
                "color": self.colors['btn_music_off'],
                "hover_color": (230, 130, 130)
            },
            "save": {
                "rect": pygame.Rect(center_x - action_width - 20, action_y, action_width, action_height),
                "text": "SAVE",
                "action": self._save_settings,
                "color": self.colors['btn_save'],
                "hover_color": (110, 210, 110),
                "base_y": action_y
            },
            "reset": {
                "rect": pygame.Rect(center_x + 20, action_y, action_width, action_height),
                "text": "RESET",
                "action": self._reset_settings,
                "color": self.colors['btn_reset'],
                "hover_color": (230, 110, 110),
                "base_y": action_y
            },
            "close": {
                "rect": close_rect,
                "text": "",
                "action": lambda: self.switch_screen("main_menu"),
                "color": (0, 0, 0, 0),
                "hover_color": (255, 255, 255, 30),
                "base_y": close_rect.y
            }
        }

    def _set_music(self, enabled: bool):
        self.music_enabled = enabled
        
        # Apply music enable/disable immediately
        if pygame.mixer.get_init():
            if enabled:
                pygame.mixer.music.set_volume(self.music_volume)
            else:
                pygame.mixer.music.set_volume(0.0)
    
    def _save_settings(self):
        self.config_manager.set("player_name", self.player_name)  # player_name olarak kaydet
        self.config_manager.set("player_id", self.player_name)    # backward compatibility için
        self.config_manager.set("music_volume", self.music_volume)
        self.config_manager.set("music_enabled", self.music_enabled)
        
        # Apply music volume change immediately
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.music_volume if self.music_enabled else 0.0)
        
        if self.config_manager.save():
            self.save_feedback = "SETTINGS SAVED!"
            self.save_feedback_timer = 2.0
        else:
            self.save_feedback = "ERROR SAVING!"
            self.save_feedback_timer = 2.0
    
    def _reset_settings(self):
        defaults = ConfigManager.DEFAULT_CONFIG
        self.player_name = str(defaults["player_id"])
        self.music_volume = float(defaults.get("music_volume", 0.5))
        self.music_enabled = bool(defaults.get("music_enabled", True))
        
        self.save_feedback = "RESET TO DEFAULTS!"
        self.save_feedback_timer = 2.0
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            self._handle_click(mouse_pos)
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging_slider = False
        
        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = pygame.mouse.get_pos()
            self._update_hover(mouse_pos)
            if self.dragging_slider:
                self._update_slider_value(mouse_pos)
        
        elif event.type == pygame.KEYDOWN:
            self._handle_keypress(event)
    
    def _handle_click(self, mouse_pos: tuple):
        for button_name, button_data in self.buttons.items():
            if button_data["rect"].collidepoint(mouse_pos):
                button_data["action"]()
                return
        
        clicked_field = None
        for field_name, field_data in self.input_fields.items():
            if field_data["rect"].collidepoint(mouse_pos):
                clicked_field = field_name
                break
        self.active_input = clicked_field
        
        slider_rect = self.slider["rect"]
        hit_rect = slider_rect.inflate(20, 30)
        if hit_rect.collidepoint(mouse_pos):
            self.dragging_slider = True
            self._update_slider_value(mouse_pos)
    
    def _update_slider_value(self, mouse_pos: tuple):
        slider_rect = self.slider["rect"]
        relative_x = mouse_pos[0] - slider_rect.x
        relative_x = max(0, min(relative_x, slider_rect.width))
        self.music_volume = relative_x / slider_rect.width
        self.music_volume = round(self.music_volume, 2)
        
        # Apply volume change immediately while dragging
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.music_volume if self.music_enabled else 0.0)
    
    def _handle_keypress(self, event):
        if self.active_input is None:
            return
        
        field_data = self.input_fields[self.active_input]
        current_value = getattr(self, field_data["value_key"])
        
        if event.key == pygame.K_BACKSPACE:
            setattr(self, field_data["value_key"], current_value[:-1])
        elif event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
            self.active_input = None
        elif event.key == pygame.K_v and (event.mod & pygame.KMOD_CTRL):
            try:
                text = pygame.scrap.get(pygame.SCRAP_TEXT)
                if text:
                    text = text.decode("utf-8").strip()
                    if len(current_value) + len(text) <= field_data["max_length"]:
                        setattr(self, field_data["value_key"], current_value + text)
            except:
                pass
        elif len(current_value) < field_data["max_length"]:
            if event.unicode and event.unicode.isprintable():
                setattr(self, field_data["value_key"], current_value + event.unicode)
    
    def _update_hover(self, mouse_pos: tuple):
        self.hovered_button = None
        for button_name, button_data in self.buttons.items():
            if button_data["rect"].collidepoint(mouse_pos):
                self.hovered_button = button_name
                break
    
    def update(self, delta_time):
        if self.save_feedback_timer > 0:
            self.save_feedback_timer -= delta_time
            if self.save_feedback_timer <= 0:
                self.save_feedback = None

    def render(self, surface):
        # Draw background
        surface.blit(self.background, (0, 0))
        
        # Draw UI Elements
        self._draw_input_fields(surface)
        self._draw_volume_slider(surface)
        self._draw_music_toggle(surface)
        self._draw_buttons(surface)
        
        if self.save_feedback:
            self._draw_feedback(surface)

    def _draw_pixel_rect(self, surface, rect, color, border_color=None, border_width=3, shadow=True):
        """Helper to draw a pixel-art style rectangle with optional shadow."""
        if shadow:
            shadow_rect = rect.copy()
            shadow_rect.x += 4
            shadow_rect.y += 4
            pygame.draw.rect(surface, self.colors['shadow'], shadow_rect)
        
        pygame.draw.rect(surface, color, rect)
        if border_color:
            pygame.draw.rect(surface, border_color, rect, border_width)

    def _draw_input_fields(self, surface):
        label_font = pygame.font.Font(self.font_name, 32) if self.font_name else pygame.font.Font(None, 36)
        value_font = pygame.font.Font(self.font_name, 36) if self.font_name else pygame.font.Font(None, 40)
        
        for field_name, field_data in self.input_fields.items():
            # Label
            label_text = label_font.render(field_data["label"], True, self.colors['label'])
            label_rect = label_text.get_rect(
                centerx=field_data["rect"].centerx,
                bottom=field_data["rect"].top - 10
            )
            surface.blit(label_text, label_rect)
            
            # Field Background
            is_active = (self.active_input == field_name)
            border_color = self.colors['input_focus'] if is_active else self.colors['input_border']
            
            # Draw rect (no shadow for input fields to look "inset" or flat)
            self._draw_pixel_rect(surface, field_data["rect"], self.colors['input_bg'], border_color, 3, shadow=False)
            
            # Value
            current_value = getattr(self, field_data["value_key"])
            value_text = value_font.render(current_value, True, self.colors['text'])
            value_rect = value_text.get_rect(
                midleft=(field_data["rect"].x + 15, field_data["rect"].centery)
            )
            
            # Clip text
            clip_rect = field_data["rect"].inflate(-10, -10)
            surface.set_clip(clip_rect)
            surface.blit(value_text, value_rect)
            surface.set_clip(None)
            
            # Cursor (Blinking block)
            if is_active and int(pygame.time.get_ticks() / 500) % 2 == 0:
                cursor_x = value_rect.right + 2
                cursor_rect = pygame.Rect(cursor_x, field_data["rect"].y + 10, 10, field_data["rect"].height - 20)
                pygame.draw.rect(surface, self.colors['input_focus'], cursor_rect)

    def _draw_volume_slider(self, surface):
        label_font = pygame.font.Font(self.font_name, 32) if self.font_name else pygame.font.Font(None, 36)
        value_font = pygame.font.Font(self.font_name, 28) if self.font_name else pygame.font.Font(None, 32)
        
        slider_rect = self.slider["rect"]
        
        # Label
        label_text = label_font.render(self.slider["label"], True, self.colors['label'])
        label_rect = label_text.get_rect(
            centerx=slider_rect.centerx,
            bottom=slider_rect.top - 15
        )
        surface.blit(label_text, label_rect)
        
        # Track
        self._draw_pixel_rect(surface, slider_rect, self.colors['slider_track'], self.colors['input_border'], 3, shadow=False)
        
        # Fill
        filled_width = int(self.music_volume * slider_rect.width)
        if filled_width > 0:
            fill_rect = pygame.Rect(slider_rect.x, slider_rect.y, filled_width, slider_rect.height)
            pygame.draw.rect(surface, self.colors['slider_fill'], fill_rect)
            pygame.draw.rect(surface, self.colors['input_border'], fill_rect, 3)
        
        # Handle
        handle_size = self.slider["handle_size"]
        handle_x = slider_rect.x + int(self.music_volume * slider_rect.width) - handle_size // 2
        handle_y = slider_rect.centery - handle_size // 2
        handle_rect = pygame.Rect(handle_x, handle_y, handle_size, handle_size)
        
        # Highlight handle if dragging
        handle_color = (255, 255, 255)
        if self.dragging_slider:
            handle_color = (230, 230, 230)
            
        self._draw_pixel_rect(surface, handle_rect, handle_color, self.colors['text'], 3, shadow=True)
        
        # Percentage
        percentage_text = value_font.render(f"{int(self.music_volume * 100)}%", True, self.colors['label'])
        percentage_rect = percentage_text.get_rect(
            midleft=(slider_rect.right + 20, slider_rect.centery)
        )
        surface.blit(percentage_text, percentage_rect)

    def _draw_music_toggle(self, surface):
        label_font = pygame.font.Font(self.font_name, 32) if self.font_name else pygame.font.Font(None, 36)
        button_font = pygame.font.Font(self.font_name, 24) if self.font_name else pygame.font.Font(None, 30)
        
        # Label
        label_text = label_font.render("MUSIC", True, self.colors['label'])
        group_center_x = self.screen_width // 2
        group_top_y = self.buttons["music_on"]["rect"].top
        
        label_rect = label_text.get_rect(
            centerx=group_center_x,
            bottom=group_top_y - 10
        )
        surface.blit(label_text, label_rect)
        
        for btn_name in ["music_on", "music_off"]:
            btn = self.buttons[btn_name]
            is_on = btn_name == "music_on"
            is_active = self.music_enabled == is_on
            
            # Determine color
            if is_active:
                color = btn["color"]
                text_color = (255, 255, 255)
                y_offset = 2 # Pressed
                shadow = False
            else:
                color = (200, 190, 180) # Inactive Beige
                text_color = (100, 90, 80)
                y_offset = 0
                shadow = True
            
            if self.hovered_button == btn_name and not is_active:
                color = (220, 210, 200) # Hover highlight
            
            # Draw button
            rect = btn["rect"].copy()
            rect.y += y_offset
            self._draw_pixel_rect(surface, rect, color, self.colors['input_border'], 3, shadow=shadow)
            
            # Text
            text_surf = button_font.render(btn["text"], True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            surface.blit(text_surf, text_rect)

    def _draw_buttons(self, surface):
        font = pygame.font.Font(self.font_name, 36) if self.font_name else pygame.font.Font(None, 40)
        
        for button_name in ["save", "reset"]:
            btn = self.buttons[button_name]
            
            # Hover effect
            if self.hovered_button == button_name:
                color = btn["hover_color"]
                y_offset = 2
                shadow = False # Pressed down, so no shadow or smaller shadow
            else:
                color = btn["color"]
                y_offset = 0
                shadow = True
            
            rect = btn["rect"].copy()
            rect.y += y_offset
            btn["rect"].y = btn["base_y"] + y_offset
            
            self._draw_pixel_rect(surface, rect, color, self.colors['input_border'], 3, shadow=shadow)
            
            # Text
            text_surf = font.render(btn["text"], True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=rect.center)
            
            # Text Shadow
            if shadow:
                text_shadow = font.render(btn["text"], True, (0, 0, 0, 50))
                shadow_rect = text_rect.copy()
                shadow_rect.x += 2
                shadow_rect.y += 2
                surface.blit(text_shadow, shadow_rect)
                
            surface.blit(text_surf, text_rect)
            
        close_btn = self.buttons["close"]
        if self.hovered_button == "close":
            hover_surface = pygame.Surface(close_btn["rect"].size, pygame.SRCALPHA)
            hover_surface.fill((255, 255, 255, 40))
            surface.blit(hover_surface, close_btn["rect"])

    def _draw_feedback(self, surface):
        font = pygame.font.Font(self.font_name, 36) if self.font_name else pygame.font.Font(None, 40)
        
        color = self.colors['success'] if "saved" in self.save_feedback.lower() else self.colors['error']
        
        text_surf = font.render(self.save_feedback, True, (255, 255, 255))
        padding = 20
        box_width = text_surf.get_width() + padding * 2
        box_height = text_surf.get_height() + padding * 2
        
        box_rect = pygame.Rect(
            (self.screen_width - box_width) // 2,
            self.screen_height - 280,
            box_width,
            box_height
        )
        
        self._draw_pixel_rect(surface, box_rect, color, self.colors['input_border'], 3, shadow=True)
        
        text_rect = text_surf.get_rect(center=box_rect.center)
        surface.blit(text_surf, text_rect)
