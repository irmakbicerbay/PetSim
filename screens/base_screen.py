"""
Base screen class for the Virtual Pet Game.
Provides abstract interface for all game screens.
"""

from abc import ABC, abstractmethod


class Screen(ABC):
    """
    Abstract base class for all game screens.
    
    All screens must implement handle_event(), update(), and render() methods.
    """
    
    @abstractmethod
    def handle_event(self, event):
        """
        Handle pygame events for this screen.
        
        Args:
            event: pygame.event.Event object
        """
        pass
    
    @abstractmethod
    def update(self, delta_time):
        """
        Update screen state.
        
        Args:
            delta_time: Time elapsed since last update in seconds
        """
        pass
    
    @abstractmethod
    def render(self, surface):
        """
        Render the screen to the given surface.
        
        Args:
            surface: pygame.Surface to render to
        """
        pass
