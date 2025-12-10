# 🐾 Virtual Pet Game

A Python-based interactive virtual pet simulation game with real-time leaderboards and autonomous pet behavior. Choose between a cat or dog, care for your virtual companion, and compete with other players!

![Main Menu](assets/ui/mainmenu.png)

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/pygame-v2.5.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

- 🐱 **Pet Selection**: Choose between cat or dog companions
- 📊 **Real-time Stats**: Monitor hunger, happiness, energy, and cleanliness
- 🎮 **Interactive Gameplay**: Feed, pet, play, and care for your virtual animal
- 🤖 **Autonomous Behavior**: Pets move and act independently
- 🏆 **Live Leaderboard**: Compete with other players in real-time
- 🎨 **Rich Animations**: Multiple sprite animations for different pet states
- ⚙️ **Customizable Settings**: Adjust volume, music, and game preferences
- 🔗 **n8n Integration**: Serverless backend using n8n webhooks

## 🎮 Gameplay

### Pet Care System
- **Feed** your pet to increase hunger and happiness (+5 points)
- **Pet** your companion to boost happiness (+3 points)
- **Play** minigames to increase happiness while using energy (+3 points)
- **Sleep** mode to regenerate energy over time

### Scoring System
- Action points: Feed (5), Max happiness (10), Minigames (3)
- Survival bonus: +25 points every 24 hours
- Final score: `(action_points × 0.7) + (health_rating × 0.3)`

### Pet Moods
- 😊 **Happy**: High hunger and happiness (>70)
- 😐 **Normal**: Moderate stats (40-70)
- 😋 **Hungry**: Low hunger (<20)
- 😴 **Sleepy**: Low energy (<20)
- 🤒 **Sick/Fainted**: Critical health or hunger at 0

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/virtual-pet-game.git
   cd virtual-pet-game
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment (optional)**
   ```bash
   cp .env.example .env
   # Edit .env with your n8n webhook URLs
   ```

4. **Run the game**
   ```bash
   python main.py
   ```

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# n8n webhook URLs for leaderboard functionality
N8N_WEBHOOK_POST_URL=https://your-n8n-instance.com/webhook/stats
N8N_WEBHOOK_GET_URL=https://your-n8n-instance.com/webhook/leaderboard

# Your player identifier
PLAYER_ID=YourPlayerName
```

### Game Settings (config.json)
The game automatically creates a `config.json` file with default settings:
```json
{
  "player_id": "player123",
  "window_width": 1440,
  "window_height": 900,
  "fps": 60,
  "music_enabled": true,
  "music_volume": 0.5,
  "fullscreen": true
}
```

## 🏗️ Architecture

### Project Structure
```
virtual-pet-game/
├── main.py                 # Entry point and game manager
├── config.json             # Game configuration
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
│
├── screens/               # Game screens
│   ├── main_menu.py      # Main menu and pet selection
│   ├── game_screen.py    # Main gameplay screen
│   ├── leaderboard.py    # Leaderboard display
│   └── settings.py       # Settings configuration
│
├── systems/              # Core game systems
│   ├── pet.py           # Pet behavior and interactions
│   ├── stat_manager.py  # Health and stat management
│   ├── animation.py     # Sprite animation controller
│   ├── auto_movement.py # Autonomous pet movement
│   └── score.py         # Scoring and points system
│
├── utils/               # Utility modules
│   ├── config.py       # Configuration management
│   └── webhook.py      # n8n webhook integration
│
└── assets/             # Game assets
    ├── cat/           # Cat sprite animations
    ├── dog/           # Dog sprite animations
    └── ui/            # User interface images
```

### Core Systems

#### Pet System
- Manages pet state, behavior, and player interactions
- Handles feeding, petting, playing, and sleeping
- Calculates mood based on current stats

#### Stat Management
- Tracks hunger, happiness, energy, and cleanliness (0-100)
- Automatic decay over time (hunger: -2/min, cleanliness: -1/min)
- Health rating calculation for scoring

#### Animation Controller
- Manages sprite animations for different pet states
- Handles timed animations (eating, sleeping)
- Fallback system for missing assets

#### Auto Movement System
- Autonomous pet movement every 5-10 seconds
- Random direction selection (50% left/right)
- Movement validation based on hunger and energy levels

## 🔗 n8n Integration

The game uses n8n webhooks as a serverless backend solution:

### Webhook Endpoints

1. **POST /webhook/stats** - Send player statistics
   ```json
   {
     "player_id": "player123",
     "score": 385,
     "health": 72,
     "hunger": 40,
     "happiness": 80,
     "energy": 65
   }
   ```

2. **GET /webhook/leaderboard** - Fetch current rankings
   ```json
   {
     "leaderboard": [
       {"player_id": "player1", "score": 540, "rank": 1},
       {"player_id": "player2", "score": 500, "rank": 2}
     ],
     "updated_at": "2025-01-20T13:40:00"
   }
   ```

### Setting up n8n (Optional)

1. Install n8n: `npm install n8n -g`
2. Create workflows for stat processing and leaderboard management
3. Set up SQLite database for player data storage
4. Configure Telegram bot for notifications (optional)

## 🎨 Assets

The game includes complete sprite sets for both pets:

### Animation States
- `idle.png` - Default resting position
- `walk_left.png` / `walk_right.png` - Movement animations
- `hungry.png` - Low hunger state
- `eating.png` - Feeding animation
- `sleep.png` - Sleeping/resting state
- `fainted.png` - Critical health state

### UI Elements
- Main menu background
- Settings screen layout
- Leaderboard interface

## 🧪 Testing

### Running Tests
```bash
# Unit tests for core systems
python -m pytest tests/

# Manual testing checklist
python test_gameplay.py
```

### Test Coverage
- Stat calculations and decay rates
- Score calculation formulas
- Animation timing and transitions
- Webhook integration with mock responses
- Screen transitions and state management

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add unit tests for new features
- Update documentation for API changes
- Test on multiple platforms when possible

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Pygame Community** - For the excellent game development framework
- **n8n Team** - For the innovative automation platform
- **Python Community** - For the robust ecosystem and libraries

## 📞 Support

- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/yourusername/virtual-pet-game/issues)
- 💡 **Feature Requests**: [GitHub Discussions](https://github.com/yourusername/virtual-pet-game/discussions)
- 📧 **Contact**: your.email@example.com

## 🔮 Roadmap

- [ ] Mobile version using Kivy
- [ ] Multiplayer pet visits
- [ ] Pet customization (skins, accessories)
- [ ] Achievement system
- [ ] Cloud save functionality
- [ ] Advanced AI behavior patterns

---

**Made with ❤️ and Python**

*Experience the joy of virtual pet ownership with competitive multiplayer features!*
