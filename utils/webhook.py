"""
n8n Webhook Client for Virtual Pet Game
Handles communication with n8n webhooks for stats and leaderboard
"""

import requests
import time
import logging
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebhookClient:
    """Client for interacting with n8n webhooks"""
    
    def __init__(self, config=None):
        """
        Initialize webhook client with configuration
        
        Args:
            config: ConfigManager instance or dict (optional, uses .env if not provided)
        """
        # Önce .env dosyasından al, sonra config'den fallback
        self.post_url = os.getenv("N8N_WEBHOOK_POST_URL")
        self.get_url = os.getenv("N8N_WEBHOOK_GET_URL")
        
        # Eğer .env'de yoksa config'den al (backward compatibility)
        if not self.post_url and config:
            self.post_url = config.get("webhook_post_url") if hasattr(config, 'get') else config.get("webhook_post_url")
        if not self.get_url and config:
            self.get_url = config.get("webhook_get_url") if hasattr(config, 'get') else config.get("webhook_get_url")
            
        self.retry_count = 3
        self.timeout = 5
    
    def send_stats(self, player_name, score, player_id=None, stats_dict=None):
        """
        Send player stats to n8n webhook via POST request
        Format matches CURL example: player_name, score, date
        
        Args:
            player_name: Player display name
            score: Player score
            player_id: Unique player identifier (optional)
            stats_dict: Dictionary containing additional stats (optional)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.post_url:
            logger.warning("No webhook POST URL configured")
            return False
        
        # CURL örneğindeki format: player_name, score, date
        payload = {
            "player_name": player_name,
            "player": player_name,  # n8n için ek field
            "score": score,
            "date": datetime.now().isoformat() + "Z",
            "upsert_key": player_name  # n8n'de upsert için key
        }
        
        # Opsiyonel ek veriler
        if player_id:
            payload["player_id"] = player_id
            
        if stats_dict:
            payload.update({
                "health": stats_dict.get("health", 0),
                "hunger": stats_dict.get("hunger", 0),
                "happiness": stats_dict.get("happiness", 0),
                "energy": stats_dict.get("energy", 0)
            })
            
        # Timestamp ekle
        payload["timestamp"] = int(time.time())
        
        # Debug: payload'ı logla
        logger.info(f"Sending payload for upsert: {payload}")
        
        return self._retry_request("POST", self.post_url, json=payload)
    
    def fetch_leaderboard(self):
        """
        Fetch leaderboard data from n8n webhook via GET request
        
        Returns:
            list: List of leaderboard entries or None on failure
        """
        if not self.get_url:
            logger.warning("No webhook GET URL configured")
            return None
        
        response = self._retry_request("GET", self.get_url)
        
        if response:
            try:
                return response.json()
            except ValueError as e:
                logger.error(f"Failed to parse leaderboard JSON: {e}")
                return None
        
        return None
    
    def get_player_score(self, player_name):
        """
        Get specific player's highest score from leaderboard
        
        Args:
            player_name: Player name to search for
            
        Returns:
            int: Player's highest score or 0 if not found
        """
        leaderboard = self.fetch_leaderboard()
        
        if not leaderboard:
            logger.warning("No leaderboard data available")
            return 0
            
        # Handle both single dict and list responses
        entries = leaderboard if isinstance(leaderboard, list) else [leaderboard]
        
        # Find player's highest score (multiple entries due to n8n upsert issue)
        player_scores = []
        for entry in entries:
            if entry.get("player_name") == player_name:
                score = entry.get("score", 0)
                player_scores.append(score)
                logger.info(f"Found score for {player_name}: {score}")
        
        highest_score = max(player_scores) if player_scores else 0
        logger.info(f"Returning highest score for {player_name}: {highest_score}")
        
        return highest_score
    
    def _retry_request(self, method, url, **kwargs):
        """
        Helper method to perform HTTP requests with retry logic
        
        Args:
            method: HTTP method ("GET" or "POST")
            url: Target URL
            **kwargs: Additional arguments for requests
            
        Returns:
            Response object if successful, False/None otherwise
        """
        for attempt in range(self.retry_count):
            try:
                if method == "POST":
                    response = requests.post(url, timeout=self.timeout, **kwargs)
                elif method == "GET":
                    response = requests.get(url, timeout=self.timeout, **kwargs)
                else:
                    logger.error(f"Unsupported HTTP method: {method}")
                    return False if method == "POST" else None
                
                # Check if request was successful
                if response.status_code == 200:
                    logger.info(f"{method} request successful to {url}")
                    return response if method == "GET" else True
                else:
                    logger.warning(f"{method} request failed with status {response.status_code}")
                    
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout (attempt {attempt + 1}/{self.retry_count})")
                if attempt < self.retry_count - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Connection error (attempt {attempt + 1}/{self.retry_count}): {e}")
                if attempt < self.retry_count - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    
            except Exception as e:
                logger.error(f"Unexpected error during {method} request: {e}")
                break
        
        # All retries failed - fail silently
        logger.error(f"All {self.retry_count} retry attempts failed for {method} {url}")
        return False if method == "POST" else None
