#!/usr/bin/env python3
"""
Virtual Pet Game Setup Script
Simple setup utility for easy installation and configuration.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True


def install_dependencies():
    """Install required Python packages."""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def setup_config():
    """Set up configuration files."""
    print("\n⚙️ Setting up configuration...")
    
    # Copy .env.example to .env if it doesn't exist
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("✅ Created .env file from template")
        else:
            print("⚠️ .env.example not found, skipping .env creation")
    else:
        print("✅ .env file already exists")
    
    # Create config.json with defaults if it doesn't exist
    if not os.path.exists("config.json"):
        default_config = {
            "player_id": "player123",
            "window_width": 1440,
            "window_height": 900,
            "fps": 60,
            "music_enabled": True,
            "music_volume": 0.5,
            "fullscreen": True
        }
        
        import json
        with open("config.json", "w") as f:
            json.dump(default_config, f, indent=2)
        print("✅ Created default config.json")
    else:
        print("✅ config.json already exists")


def check_assets():
    """Check if required assets are present."""
    print("\n🎨 Checking game assets...")
    
    required_dirs = ["assets/cat", "assets/dog", "assets/ui"]
    missing_dirs = []
    
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"⚠️ Missing asset directories: {', '.join(missing_dirs)}")
        print("   Make sure to download the complete repository with assets")
        return False
    
    # Check for essential sprite files
    essential_sprites = [
        "assets/cat/idle.png",
        "assets/dog/idle.png",
        "assets/ui/mainmenu.png"
    ]
    
    missing_files = []
    for file_path in essential_sprites:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"⚠️ Missing essential files: {', '.join(missing_files)}")
        return False
    
    print("✅ All essential assets found!")
    return True


def run_game():
    """Ask user if they want to run the game."""
    print("\n🎮 Setup complete!")
    
    while True:
        choice = input("\nWould you like to start the game now? (y/n): ").lower().strip()
        if choice in ['y', 'yes']:
            print("\n🚀 Starting Virtual Pet Game...")
            try:
                subprocess.run([sys.executable, "main.py"])
            except KeyboardInterrupt:
                print("\n👋 Game closed by user")
            except Exception as e:
                print(f"❌ Error starting game: {e}")
            break
        elif choice in ['n', 'no']:
            print("\n👋 You can start the game later with: python main.py")
            break
        else:
            print("Please enter 'y' or 'n'")


def main():
    """Main setup function."""
    print("🐾 Virtual Pet Game Setup")
    print("=" * 30)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Setup configuration
    setup_config()
    
    # Check assets
    assets_ok = check_assets()
    if not assets_ok:
        print("\n⚠️ Some assets are missing, but the game might still work with placeholders")
    
    # Offer to run the game
    run_game()
    
    print("\n✨ Setup complete! Enjoy your virtual pet! 🐾")


if __name__ == "__main__":
    main()
