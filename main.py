"""
Virtual Pet Game - Main Entry Point
Game manager and main loop implementation.
"""

import pygame
import sys
from utils.config import ConfigManager
from utils.webhook import WebhookClient
from screens.main_menu import MainMenuScreen
from screens.game_screen import GameScreen
from screens.leaderboard import LeaderboardScreen
from screens.settings import SettingsScreen


class GameManager:
    """
    Main game manager that handles the game loop and screen management.
    
    Responsibilities:
    - Initialize pygame and game window
    - Manage screen transitions
    - Run main game loop with event handling, update, and render
    - Handle quit events gracefully
    """
    
    def __init__(self):
        """Initialize the game manager and all game systems."""
        # Initialize pygame
        pygame.init()
        
        # Initialize mixer for music
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Load configuration
        self.config = ConfigManager()
        
        # Create game window
        self.fullscreen = self.config.get("fullscreen", False)
        self.window_width = self.config.get("window_width", 1440)
        self.window_height = self.config.get("window_height", 900)
        
        if self.fullscreen:
            self.screen = pygame.display.set_mode(
                (self.window_width, self.window_height),
                pygame.FULLSCREEN
            )
        else:
            self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        
        pygame.display.set_caption("Virtual Pet Game")
        
        # Initialize clock for FPS control
        self.clock = pygame.time.Clock()
        self.fps = self.config.get("fps", 60)
        
        # Initialize webhook client
        self.webhook_client = WebhookClient(self.config)
        
        # Initialize screens
        self.screens = {}
        self._create_screens()
        
        # Set initial screen
        self.current_screen_name = "main_menu"
        self.current_screen = self.screens[self.current_screen_name]
        
        # Game loop control
        self.running = True
        
        # Initialize background music
        self._init_background_music()
    
    def _init_background_music(self):
        """Initialize and start background music."""
        try:
            # Load background music
            pygame.mixer.music.load("main_background.mp3")
            
            # Get music volume from config (0.0 to 1.0)
            music_volume = self.config.get("music_volume", 0.5)
            pygame.mixer.music.set_volume(music_volume)
            
            # Start playing music on loop (-1 means infinite loop)
            pygame.mixer.music.play(-1)
            
            print("Background music started successfully")
        except pygame.error as e:
            print(f"Could not load background music: {e}")
        except FileNotFoundError:
            print("Background music file 'main_background.mp3' not found")
    
    def _create_screens(self):
        """Create all game screen instances."""
        self.screens = {
            "main_menu": MainMenuScreen(
                self.window_width,
                self.window_height,
                self.switch_screen
            ),
            "game": None,  # Created dynamically with pet_type
            "leaderboard": LeaderboardScreen(
                self.window_width,
                self.window_height,
                self.webhook_client,
                self.switch_screen
            ),
            "settings": SettingsScreen(
                self.window_width,
                self.window_height,
                self.config,
                self.switch_screen
            )
        }
    
    def switch_screen(self, screen_name: str, **kwargs):
        """
        Switch to a different screen.
        
        Args:
            screen_name: Name of the screen to switch to
            **kwargs: Additional arguments for screen initialization
        """
        # Handle special case for game screen with pet_type
        if screen_name == "game":
            pet_type = kwargs.get("pet_type", "cat")
            # Create new game screen instance
            self.screens["game"] = GameScreen(
                self.window_width,
                self.window_height,
                self.switch_screen,
                self.config,
                pet_type
            )
            self.current_screen_name = "game"
            self.current_screen = self.screens["game"]
        
        # Handle navigation back to menu from leaderboard
        elif screen_name == "menu":
            self.current_screen_name = "main_menu"
            self.current_screen = self.screens["main_menu"]
        
        # Handle other screens
        elif screen_name in self.screens:
            # Recreate leaderboard to fetch fresh data
            if screen_name == "leaderboard":
                self.screens["leaderboard"] = LeaderboardScreen(
                    self.window_width,
                    self.window_height,
                    self.webhook_client,
                    self.switch_screen
                )
            
            self.current_screen_name = screen_name
            self.current_screen = self.screens[screen_name]
        else:
            print(f"Warning: Unknown screen '{screen_name}'")
    
    def handle_events(self):
        """Process pygame events and pass them to the current screen."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            else:
                # Pass event to current screen
                if self.current_screen:
                    self.current_screen.handle_event(event)
    
    def update(self, delta_time: float):
        """
        Update the current screen state.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        if self.current_screen:
            self.current_screen.update(delta_time)
        
        # Update music settings if changed
        self.update_music_settings()
    
    def render(self):
        """Render the current screen to the display."""
        if self.current_screen:
            self.current_screen.render(self.screen)
        
        # Update the display
        pygame.display.flip()
    
    def run(self):
        """
        Main game loop.
        
        Handles event processing, updates, and rendering at the configured FPS.
        """
        print("Starting Virtual Pet Game...")
        print(f"Window size: {self.window_width}x{self.window_height}")
        print(f"Target FPS: {self.fps}")
        
        while self.running:
            # Calculate delta time in seconds
            delta_time = self.clock.tick(self.fps) / 1000.0
            
            # Process events
            self.handle_events()
            
            # Update game state
            self.update(delta_time)
            
            # Render
            self.render()
        
        # Cleanup
        self.quit()
    
    def update_music_settings(self):
        """Update music settings from config."""
        if pygame.mixer.get_init():
            music_enabled = self.config.get("music_enabled", True)
            music_volume = self.config.get("music_volume", 0.5)
            
            if music_enabled:
                pygame.mixer.music.set_volume(music_volume)
                if not pygame.mixer.music.get_busy():
                    # Restart music if it was stopped
                    try:
                        pygame.mixer.music.play(-1)
                    except pygame.error:
                        pass
            else:
                pygame.mixer.music.set_volume(0.0)
    
    def quit(self):
        """Clean up resources and quit the game gracefully."""
        print("Shutting down Virtual Pet Game...")
        pygame.mixer.quit()
        pygame.quit()
        sys.exit()


def main():
    """Entry point for the Virtual Pet Game."""
    try:
        game = GameManager()
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
