# Project Report: AI Snake Game Agent (A* Pathfinding + BFS Tail Safety)

## 1. Introduction
The classic Snake game is a deterministic, grid-based environment widely used as a benchmark for autonomous decision-making and pathfinding agents. This project implements an interactive 2D Snake game in Python (`pygame`) featuring both an autonomous AI controller and a user-friendly manual interface with clickable on-screen directional buttons, live speed controls, and synthesized sound effects.

## 2. Problem Statement
In Snake, an agent must navigate a finite 2D grid to collect randomly spawning food items while avoiding collisions with the grid boundaries and its own dynamically growing body. Naive greedy movement toward food frequently leads to self-trapping in dead ends as the snake lengthens.

## 3. Objectives
- Build a clean, modular, and responsive 2D Snake game interface in Python.
- Implement an AI agent using A* pathfinding combined with BFS tail-reachability verification.
- Provide real-time switching between AI control and manual control via both clickable on-screen buttons (`UP`, `DOWN`, `LEFT`, `RIGHT`) and keyboard shortcuts.
- Support live speed adjustment (`Slower (-)` / `Faster (+)`), synthesized sound feedback (`sound_fx.py`), and a stylized food sprite (rat/fish) on the game board.
- Display real-time telemetry (Score, High Score, Snake Length, Speed, Mode, Status, and AI decision state).

## 4. Tools & Technologies
- **Language:** Python 3.x
- **Graphics, Input & Audio Library:** Pygame (`pygame>=2.5.0`)
- **Core Standard Libraries:**
  - `heapq` (priority queue for A* search)
  - `collections.deque` (queue for BFS tail-safety and flood-fill)
  - `random` (food placement and noise synthesis)
  - `math` & `array` (synthesizing 16-bit PCM sound waves for `pygame.mixer` without external `.wav` files)
  - `os` & `sys` (path resolution)
- **IDE & Version Control:** Visual Studio Code, Git, and GitHub

## 5. Methodology
The system follows a modular separation of concerns inside the `rules/` package:
- `config.py` centralizes grid dimensions, speed limits, direction vectors, and color themes.
- `game.py` manages game state transitions, collision physics, speed settings, sound triggers, and input buffering.
- `ai_agent.py` encapsulates the A* search, virtual tail-reachability simulation, and flood-fill fallback logic.
- `sound_fx.py` synthesizes real-time 16-bit PCM audio effects (movement rubbing, button clicks, food catch, victory, and game over).
- `main.py` handles 60 FPS rendering, mouse hit-testing for clickable on-screen buttons, keyboard input, and timed snake movement ticks.

## 6. Algorithm
1. **Primary Search (A\*):** Evaluates grid cells using $f(n) = g(n) + h(n)$, where $g(n)$ is the step distance from the snake's head and $h(n) = |x_1 - x_2| + |y_1 - y_2|$ is the Manhattan distance heuristic to the food.
2. **Safety Verification (Virtual Simulation + BFS):** Before committing to the A* path, the agent simulates moving a virtual copy of the snake along that path to the food and runs Breadth-First Search (BFS) from the virtual head to its tail tip. If the tail remains reachable, the move is safe.
3. **Fallback Strategy (Tail-Safety & Flood-Fill):** If no safe path to the food exists, the agent evaluates all valid neighboring cells, prioritizes moves that preserve a path to the tail, and uses BFS flood-fill to select the move with the largest reachable open space.

## 7. Implementation
The application consists of 5 Python modules inside `rules/`:
- `config.py`: Stores the $20 \times 20$ grid settings, color palette, and speed bounds (`MIN_MOVE_DELAY_MS` to `MAX_MOVE_DELAY_MS`).
- `ai_agent.py`: Implements `SnakeAIAgent` with `_astar_search()`, `_is_path_safe()`, `_can_reach_tail()`, `_flood_fill_count()`, and `_find_safe_fallback_move()`.
- `game.py`: Implements `SnakeGame` with `queue_direction()` (including a 2-step input buffer to prevent accidental 180-degree neck collisions), `slower()` / `faster()` speed control, `toggle_mode()`, and `step()`.
- `sound_fx.py`: Implements `SoundManager` using sine-wave and filtered-noise synthesis for click, movement rubbing, eat, win, and game-over audio cues.
- `main.py`: Implements the `Button` class for clickable UI interaction (`Start/Pause`, `Restart`, `Mode`, `Sound`, `Slower`, `Faster`, and the `UP/DOWN/LEFT/RIGHT` D-Pad) alongside keyboard shortcuts (`Arrows`/`WASD`, `Space`, `M`, `R`, `-`/`+`, `V`).

## 8. Results
- The AI agent consistently navigates around walls and its own body on the $20 \times 20$ grid, dynamically switching between `A* Path to Food (Safe)`, `Tail-Safety Fallback`, and `Survival Flood-Fill` in tight spaces.
- Manual play responds accurately to both clickable on-screen D-Pad buttons and keyboard inputs, with live speed adjustment (`50 ms` to `650 ms` per step) making button-controlled play comfortable and easy to score high.
- Mid-game switching between AI and Manual modes works seamlessly without restarting the game.

*(Add screenshots of AI Mode, Manual Mode with clickable buttons, and Game Over screen here.)*

## 9. Limitations
- Because A* is paired with a local tail-safety check rather than a global Hamiltonian cycle, the agent can still encounter rare late-game traps when the snake occupies most of the board.
- In fallback mode, lookahead evaluates one step ahead with flood-fill rather than planning full multi-step space-filling loops.
- Grid dimensions are statically configured in `config.py` before launch.

## 10. Conclusion
Combining A* pathfinding with virtual BFS tail-reachability checks produces an effective, explainable, and lightweight AI agent for Snake. Adding clickable on-screen directional controls, live speed adjustment, and synthesized sound effects makes the project intuitive to play, easy to demonstrate in a viva, and simple to extend with future algorithms such as Hamiltonian cycles or Reinforcement Learning.
