"""Core Snake game state, rules, collisions, speed, and input handling."""

import random

from ai_agent import SnakeAIAgent
from config import (
    AI_MOVE_DELAY_MS,
    GRID_COLS,
    GRID_ROWS,
    MANUAL_MOVE_DELAY_MS,
    MAX_MOVE_DELAY_MS,
    MIN_MOVE_DELAY_MS,
    OPPOSITE_DIR,
    RIGHT,
    SPEED_STEP_MS,
)


class SnakeGame:
    """Manages Snake gameplay, speed controls, mode switching, and AI integration."""

    def __init__(self):
        self.ai_agent = SnakeAIAgent(GRID_COLS, GRID_ROWS)
        self.high_score = 0
        self.ai_mode = True
        self.ai_delay_ms = AI_MOVE_DELAY_MS
        self.manual_delay_ms = MANUAL_MOVE_DELAY_MS
        self.pending_sound = None
        self.reset()

    def reset(self):
        """Reset the board for a new game while keeping high score, mode, and speed."""
        cx = GRID_COLS // 2
        cy = GRID_ROWS // 2
        self.snake = [
            (cx, cy),
            (cx - 1, cy),
            (cx - 2, cy),
        ]
        self.direction = RIGHT
        self.pending_directions = []
        self.score = 0
        self.status = "READY"  # READY, RUNNING, PAUSED, GAME_OVER, WON
        self.ai_agent.last_reason = "Ready to start"
        self.pending_sound = None
        self.food = self._spawn_food()

    def pop_sound_event(self):
        """Return and clear the latest gameplay sound event ('eat', 'game_over', 'win')."""
        event = self.pending_sound
        self.pending_sound = None
        return event

    def get_move_delay(self):
        """Return the current step delay in milliseconds for the active mode."""
        return self.ai_delay_ms if self.ai_mode else self.manual_delay_ms

    def slower(self):
        """Decrease snake speed (increase delay) for the active mode."""
        if self.ai_mode:
            self.ai_delay_ms = min(MAX_MOVE_DELAY_MS, self.ai_delay_ms + SPEED_STEP_MS)
        else:
            self.manual_delay_ms = min(
                MAX_MOVE_DELAY_MS, self.manual_delay_ms + SPEED_STEP_MS
            )

    def faster(self):
        """Increase snake speed (decrease delay) for the active mode."""
        if self.ai_mode:
            self.ai_delay_ms = max(MIN_MOVE_DELAY_MS, self.ai_delay_ms - SPEED_STEP_MS)
        else:
            self.manual_delay_ms = max(
                MIN_MOVE_DELAY_MS, self.manual_delay_ms - SPEED_STEP_MS
            )

    def _spawn_food(self):
        """Spawn food on a random empty cell not occupied by the snake."""
        occupied = set(self.snake)
        empty_cells = [
            (x, y)
            for x in range(GRID_COLS)
            for y in range(GRID_ROWS)
            if (x, y) not in occupied
        ]
        if not empty_cells:
            return None
        return random.choice(empty_cells)

    def toggle_mode(self):
        """Switch between AI-controlled mode and Manual user-controlled mode."""
        self.ai_mode = not self.ai_mode
        self.pending_directions.clear()
        if not self.ai_mode:
            self.ai_agent.last_reason = "Manual user control"
        else:
            self.ai_agent.last_reason = "AI control enabled"

    def toggle_pause(self):
        """Start, pause, resume, or restart the game when Play/Pause is clicked."""
        if self.status in ("READY", "PAUSED"):
            self.status = "RUNNING"
        elif self.status == "RUNNING":
            self.status = "PAUSED"
        elif self.status in ("GAME_OVER", "WON"):
            self.reset()
            self.status = "RUNNING"

    def queue_direction(self, new_dir):
        """
        Handle a directional command from a clickable button or keyboard key.

        If the game is in AI mode, clicking a direction button switches to
        Manual Mode so the user immediately controls the snake's movement.
        """
        if self.status in ("GAME_OVER", "WON"):
            return

        if self.ai_mode:
            self.ai_mode = False
            self.ai_agent.last_reason = "Manual user control"

        if self.status in ("READY", "PAUSED"):
            self.status = "RUNNING"

        last_dir = (
            self.pending_directions[-1]
            if self.pending_directions
            else self.direction
        )

        if new_dir == last_dir:
            return
        if len(self.snake) > 1 and new_dir == OPPOSITE_DIR.get(last_dir):
            return

        if len(self.pending_directions) < 2:
            self.pending_directions.append(new_dir)

    def step(self):
        """Advance the game by one grid step."""
        if self.status != "RUNNING":
            return

        if self.ai_mode:
            self.direction = self.ai_agent.get_next_move(
                self.snake, self.food, self.direction
            )
        elif self.pending_directions:
            self.direction = self.pending_directions.pop(0)

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # 1. Check wall collision
        if not (0 <= new_head[0] < GRID_COLS and 0 <= new_head[1] < GRID_ROWS):
            self.status = "GAME_OVER"
            self.pending_sound = "game_over"
            return

        will_eat = (new_head == self.food)

        # 2. Check self-collision (tail tip vacates unless snake is growing)
        body_to_check = self.snake if will_eat else self.snake[:-1]
        if new_head in body_to_check:
            self.status = "GAME_OVER"
            self.pending_sound = "game_over"
            return

        # 3. Move the snake body
        self.snake.insert(0, new_head)

        if will_eat:
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score

            self.food = self._spawn_food()
            if self.food is None:
                self.status = "WON"
                self.pending_sound = "win"
            else:
                self.pending_sound = "eat"
        else:
            self.snake.pop()
            self.pending_sound = "move"