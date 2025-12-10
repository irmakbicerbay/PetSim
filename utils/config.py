import json
import os
from typing import Any, Optional


class ConfigManager:
    """Manages game configuration with JSON file persistence."""
    
    DEFAULT_CONFIG = {
        "player_id": "player123",
        "webhook_post_url": "https://n8n.example.com/webhook/stats",
        "webhook_get_url": "https://n8n.example.com/webhook/leaderboard",
        "volume": 0.7,
        "music_volume": 0.5,
        "music_enabled": True,
        "window_width": 1440,
        "window_height": 900,
        "fps": 60,
        "fullscreen": True
    }
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize ConfigManager with specified config file path.
        
        Args:
            config_path: Path to the configuration JSON file
        """
        self.config_path = config_path
        self.config = self.load()
    
    def load(self) -> dict:
        """Load configuration from JSON file with default fallback.
        
        Returns:
            Dictionary containing configuration values
        """
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    config = self.DEFAULT_CONFIG.copy()
                    config.update(loaded_config)
                    return config
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config file: {e}. Using defaults.")
                return self.DEFAULT_CONFIG.copy()
        else:
            # Create default config file if it doesn't exist
            default_config = self.DEFAULT_CONFIG.copy()
            self._write_config(default_config)
            return default_config
    
    def save(self) -> bool:
        """Save current configuration to JSON file.
        
        Returns:
            True if save was successful, False otherwise
        """
        return self._write_config(self.config)
    
    def _write_config(self, config: dict) -> bool:
        """Internal method to write config dictionary to file.
        
        Args:
            config: Configuration dictionary to write
            
        Returns:
            True if write was successful, False otherwise
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error saving config file: {e}")
            return False
    
    def get(self, key: str, default: Optional[Any] = None) -> Any:
        """Get configuration value by key.
        
        Args:
            key: Configuration key to retrieve
            default: Default value if key doesn't exist
            
        Returns:
            Configuration value or default
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value by key.
        
        Args:
            key: Configuration key to set
            value: Value to set for the key
        """
        self.config[key] = value
