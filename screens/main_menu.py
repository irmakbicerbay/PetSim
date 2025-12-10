"""
Main Menu Screen for the Virtual Pet Game.
Handles pet selection and navigation to other screens.
"""

import pygame
import os
from screens.base_screen import Screen


class MainMenuScreen(Screen):
    """
    Main menu screen with pet selection and navigation options.
    
    Provides buttons for:
    - Cat selection
    - Dog selection
    - Leaderboard access
    - Settings access
    """
    
    def __init__(self, screen_width: int, screen_height: int, switch_screen_callback):
        """
        Initialize the main menu screen.
        
        Args:
            screen_width: Width of the game window
            screen_height: Height of the game window
            switch_screen_callback: Callback function to switch screens
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.switch_screen = switch_screen_callback
        
        # Load background image and calculate scale
        self.background, self.scale_x, self.scale_y = self._load_background()
        
        # Define clickable button areas
        self.buttons = self._create_buttons()
        
        # Coming soon message
        self.show_coming_soon = False
        self.coming_soon_timer = 0
    
    def _load_background(self):
        """
        Load the main menu background image.
        
        Returns:
            Tuple of (pygame.Surface, scale_x, scale_y)
        """
        try:
            background = pygame.image.load("assets/ui/mainmenu.png")
            original_width = background.get_width()
            original_height = background.get_height()
            
            # Calculate scale factors
            scale_x = self.screen_width / original_width
            scale_y = self.screen_height / original_height
            
            # Scale to fit screen
            scaled_bg = pygame.transform.scale(background, (self.screen_width, self.screen_height))
            
            return scaled_bg, scale_x, scale_y
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load assets/ui/mainmenu.png: {e}")
            surface = pygame.Surface((self.screen_width, self.screen_height))
            surface.fill((135, 206, 235))
            return surface, 1.0, 1.0
    
    def _create_buttons(self) -> dict:
        """
        Create button definitions for the main menu.
        These rectangles define clickable areas that match the buttons in mainmenu.png.
        Coordinates are scaled based on screen resolution.
        
        Returns:
            Dictionary of button definitions with rect and action
        """
        # Original coordinates in 2816x1536 image
        # Adjusted to match visual button boundaries (narrower width to create gaps)
        # Format: (x, y, width, height)
        original_coords = {
            "settings": (249, 1237, 520, 240),
            "cat": (853, 1237, 520, 240),
            "dog": (1457, 1237, 520, 240),
            "leaderboard": (2061, 1237, 520, 240)
        }
        
        # Create button rectangles
        buttons = {}
        for name, (x, y, w, h) in original_coords.items():
            # Scale from original image size
            scaled_rect = pygame.Rect(
                int(x * self.scale_x),
                int(y * self.scale_y),
                int(w * self.scale_x),
                int(h * self.scale_y)
            )
            
            if name == "settings":
                action = lambda: self.switch_screen("settings")
            elif name == "cat":
                action = lambda: self.switch_screen("game", pet_type="cat")
            elif name == "dog":
                action = self._show_coming_soon_message
            else:  # leaderboard
                action = lambda: self.switch_screen("leaderboard")
            
            buttons[name] = {
                "rect": scaled_rect,
                "action": action
            }
        
        return buttons
    
    def handle_event(self, event):
        """
        Handle pygame events for the main menu.
        
        Args:
            event: pygame.event.Event object
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Left mouse button clicked
            mouse_pos = pygame.mouse.get_pos()
            self._handle_click(mouse_pos)
    
    def _handle_click(self, mouse_pos: tuple):
        """
        Handle mouse click on buttons.
        
        Args:
            mouse_pos: Tuple of (x, y) mouse position
        """
        for button_name, button_data in self.buttons.items():
            if button_data["rect"].collidepoint(mouse_pos):
                button_data["action"]()
                break
    
    def _show_coming_soon_message(self):
        """Show coming soon message for dog pet."""
        self.show_coming_soon = True
        self.coming_soon_timer = 2.0  # Show for 2 seconds
    
    def update(self, delta_time):
        """
        Update main menu state.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        # Update coming soon timer
        if self.show_coming_soon:
            self.coming_soon_timer -= delta_time
            if self.coming_soon_timer <= 0:
                self.show_coming_soon = False
    
    def render(self, surface):
        """
        Render the main menu to the given surface.
        
        Args:
            surface: pygame.Surface to render to
        """
        # Draw background (contains all visual elements)
        surface.blit(self.background, (0, 0))
        
        # Draw coming soon message if active
        if self.show_coming_soon:
            font = pygame.font.Font(None, 48)
            text = font.render("COMING SOON!", True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            
            # Draw semi-transparent background
            overlay = pygame.Surface((text_rect.width + 40, text_rect.height + 20))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(200)
            overlay_rect = overlay.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            surface.blit(overlay, overlay_rect)
            
            # Draw text
            surface.blit(text, text_rect)
