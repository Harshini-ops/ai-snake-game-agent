# ai-snake-game-agent
# AI Snake Game Agent (A* Pathfinding + BFS Tail Safety)

An interactive 2D Snake game built with Python and Pygame featuring an autonomous AI agent and clickable on-screen controls for manual play.

## Features
- **AI Agent Mode:** Uses A* pathfinding with Manhattan distance, virtual tail-reachability simulation (BFS), and flood-fill fallback to collect food safely.
- **Interactive Manual Mode:** Steer the snake using **clickable on-screen directional buttons** (`UP`, `DOWN`, `LEFT`, `RIGHT`) or keyboard (`Arrow Keys` / `WASD`).
- **Seamless Mode Switching:** Toggle between AI and Manual control mid-game via the on-screen Mode button or the `M` key.
- **Live Telemetry:** Displays Score, High Score, Snake Length, Game Status, and the AI's current decision strategy.

## Project Structure
```text
ai_snake_game/
└── rules/
    ├── ai_agent.py
    ├── config.py
    ├── game.py
    ├── main.py
    └── requirements.txt
```

## Setup & Run
1. Install dependencies:
   ```bash
   cd rules
   pip install pygame
   ```
2. Run the game:
   ```bash
   python main.py
   ```

## Controls
- **On-Screen Buttons:** `Start/Pause`, `Restart`, `Mode Switch`, and `UP / DOWN / LEFT / RIGHT` D-Pad
- **Keyboard:** `Arrow Keys` / `WASD` (Move), `Space` (Start/Pause), `M` (Toggle AI/Manual), `R` (Restart)

# (Objectives) — add one bullet:
Provide live speed adjustment (Slower/Faster), synthesized sound feedback (sound_fx.py), and a stylized rat/fish target on the game board.
# (Tools & Technologies) — add to Standard Libraries:
math, array, and pygame.mixer (synthesized 16-bit PCM audio effects without external .wav files).
# (Implementation) — change "the 4 Python modules" to "the 5 Python modules" and add:
sound_fx.py generates real-time audio feedback for movement, directional button clicks, food collection, victory, and game-over events. 
