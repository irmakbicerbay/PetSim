"""
Leaderboard Screen for the Virtual Pet Game.
Displays player rankings fetched from n8n webhook.
"""

import pygame
from datetime import datetime
from screens.base_screen import Screen


class LeaderboardScreen(Screen):
    """
    Leaderboard screen that displays top players and their scores.
    
    Fetches data from n8n webhook and displays:
    - Top 10 players with rank, player_id, and score
    - Last update timestamp
    - Error message if connection fails
    """
    
    def __init__(self, screen_width: int, screen_height: int, webhook_client, switch_screen_callback):
        """
        Initialize the leaderboard screen.
        
        Args:
            screen_width: Width of the game window
            screen_height: Height of the game window
            webhook_client: WebhookClient instance for fetching data
            switch_screen_callback: Callback function to switch screens
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.webhook_client = webhook_client
        self.switch_screen = switch_screen_callback
        
        # Load background and keep scale information for aligning hotspots
        self.background, self.background_rect, self.bg_scale = self._load_background()
        self.paper_rect = self._background_rect(200, 200, 1006, 439)
        
        # Leaderboard data
        self.leaderboard_data = None
        self.last_update = None
        self.fetch_error = False
        
        # UI elements
        self.close_button = self._create_close_button()
        self.hovered_button = False
        
        # Fetch leaderboard data on screen open
        self._fetch_data()
    
    def _load_background(self):
        """Load and scale background with preserved aspect ratio."""
        fallback_surface = pygame.Surface((self.screen_width, self.screen_height))
        fallback_surface.fill((40, 40, 60))  # Fallback color
        try:
            background = pygame.image.load("assets/ui/leaderboard.png")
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
            print(f"Warning: Could not load assets/ui/leaderboard.png: {e}")
            rect = fallback_surface.get_rect()
            return fallback_surface, rect, 1.0
    
    def _background_rect(self, x: int, y: int, width: int, height: int) -> pygame.Rect:
        """Scale a rectangle from the background artwork coordinates to the screen."""
        if not hasattr(self, "background_rect") or self.background_rect is None:
            return pygame.Rect(x, y, width, height)
        
        return pygame.Rect(
            int(self.background_rect.left + x * self.bg_scale),
            int(self.background_rect.top + y * self.bg_scale),
            int(width * self.bg_scale),
            int(height * self.bg_scale)
        )

    def _create_close_button(self) -> dict:
        """
        Create the close button definition.
        
        Returns:
            Dictionary with button rect and properties
        """
        return {
            "rect": self._background_rect(500, 605, 420, 110),
            "text": "CLOSE",
            "color": (0, 0, 0, 0), # Transparent
            "hover_color": (255, 255, 255, 50) # Slight white highlight
        }
    
    def _fetch_data(self):
        """
        Fetch leaderboard data from webhook client.
        Updates leaderboard_data and last_update timestamp.
        """
        try:
            data = self.webhook_client.fetch_leaderboard()
            
            if data is not None:
                self.leaderboard_data = data
                self.last_update = datetime.now()
                self.fetch_error = False
            else:
                self.fetch_error = True
                
        except Exception as e:
            print(f"Error fetching leaderboard: {e}")
            self.fetch_error = True
    
    def handle_event(self, event):
        """
        Handle pygame events for the leaderboard screen.
        
        Args:
            event: pygame.event.Event object
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Left mouse button clicked
            mouse_pos = pygame.mouse.get_pos()
            if self.close_button["rect"].collidepoint(mouse_pos):
                self.switch_screen("main_menu")
        
        elif event.type == pygame.MOUSEMOTION:
            # Update hover state
            mouse_pos = pygame.mouse.get_pos()
            self.hovered_button = self.close_button["rect"].collidepoint(mouse_pos)
    
    def update(self, delta_time):
        """
        Update leaderboard screen state.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        # Leaderboard is static once loaded, no updates needed
        pass
    
    def render(self, surface):
        """
        Render the leaderboard screen to the given surface.
        
        Args:
            surface: pygame.Surface to render to
        """
        # Draw background
        surface.blit(self.background, (0, 0))
        
        # Title is part of the background image, so we don't draw it here
        
        # Draw leaderboard content or error message
        if self.fetch_error:
            self._draw_error_message(surface)
        else:
            self._draw_leaderboard(surface)
            self._draw_update_time(surface)
        
        # Draw close button
        self._draw_close_button(surface)
    
    def _draw_title(self, surface):
        """
        Draw the leaderboard title.
        DEPRECATED: Title is now part of the background image.
        """
        pass
    
    def _draw_leaderboard(self, surface):
        """
        Draw the leaderboard table with player rankings.
        
        Args:
            surface: pygame.Surface to render to
        """
        if not self.leaderboard_data:
            return
        
        try:
            # Colors for the paper background
            text_color = (80, 60, 50) # Dark brown
            header_color = (120, 90, 70) # Lighter brown
            line_color = (160, 140, 120)
            
            # Use panel inside the artwork so everything fits inside the parchment
            panel = self.paper_rect or pygame.Rect(0, 0, self.screen_width, self.screen_height)
            header_y = panel.top + 50
            font_header = pygame.font.Font(None, 40)
            font_data = pygame.font.Font(None, 36)
            
            # Draw header
            header_text = "Rank    Player Name            Score"
            header_surface = font_header.render(header_text, True, header_color)
            header_rect = header_surface.get_rect(center=(panel.centerx, header_y))
            surface.blit(header_surface, header_rect)
            
            # Draw leaderboard entries (top 10)
            header_spacing = 60
            start_y = header_y + header_spacing
            row_height = 32
            available_height = panel.bottom - start_y - 70
            max_rows = max(1, available_height // row_height)
            
            # Ensure we have a list to iterate
            entries = self.leaderboard_data if isinstance(self.leaderboard_data, list) else [self.leaderboard_data] if self.leaderboard_data else []
            
            # Sort by score (descending) and add rank
            sorted_entries = sorted(entries, key=lambda x: x.get("score", 0), reverse=True)
            
            for i, entry in enumerate(sorted_entries[:max_rows]):  # Limit rows to fit panel
                y_pos = start_y + (i * row_height)
                
                # Extract data from entry
                rank = i + 1
                player_name = entry.get("player_name", entry.get("player_id", "Unknown"))
                # Cast score to int to remove decimals
                score = int(entry.get("score", 0))
                
                # Format the row
                row_text = f"{rank:>3}     {player_name:<20}   {score:>6}"
                
                # Highlight top 3 with specific colors, others are dark brown
                if rank == 1:
                    row_color = (218, 165, 32) # Goldenrod
                elif rank == 2:
                    row_color = (169, 169, 169) # Dark Gray (Silver)
                elif rank == 3:
                    row_color = (205, 127, 50) # Bronze
                else:
                    row_color = text_color
                
                row_surface = font_data.render(row_text, True, row_color)
                row_rect = row_surface.get_rect(center=(panel.centerx, y_pos))
                surface.blit(row_surface, row_rect)
                
        except Exception as e:
            print(f"Error rendering leaderboard: {e}")
    
    def _draw_update_time(self, surface):
        """
        Draw the last update timestamp.
        
        Args:
            surface: pygame.Surface to render to
        """
        if not self.last_update:
            return
        
        try:
            font = pygame.font.Font(None, 24)
            time_str = self.last_update.strftime("%Y-%m-%d %H:%M:%S")
            update_text = f"Last Updated: {time_str}"
            text_surface = font.render(update_text, True, (150, 130, 120)) # Light brown
            panel = getattr(self, "paper_rect", None) or pygame.Rect(0, 0, self.screen_width, self.screen_height)
            y_pos = panel.bottom - 55
            text_rect = text_surface.get_rect(center=(panel.centerx, y_pos))
            surface.blit(text_surface, text_rect)
        except Exception as e:
            print(f"Error rendering update time: {e}")
    
    def _draw_error_message(self, surface):
        """
        Draw error message when leaderboard fetch fails.
        
        Args:
            surface: pygame.Surface to render to
        """
        try:
            font = pygame.font.Font(None, 48)
            error_text = "Unable to connect"
            text_surface = font.render(error_text, True, (200, 80, 80))
            text_rect = text_surface.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 20))
            surface.blit(text_surface, text_rect)
            
            # Draw additional help text
            font_small = pygame.font.Font(None, 32)
            help_text = "Please check your connection and try again"
            help_surface = font_small.render(help_text, True, (150, 130, 120))
            help_rect = help_surface.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 30))
            surface.blit(help_surface, help_rect)
        except Exception as e:
            print(f"Error rendering error message: {e}")
    
    def _draw_close_button(self, surface):
        """
        Draw the close button.
        
        Args:
            surface: pygame.Surface to render to
        """
        # Button is invisible, acting as a hotspot over the background image
        pass
