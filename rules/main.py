"""Main entry point with Pygame UI, clickable buttons, and sound effects."""

import os
import sys

# Ensure imports work regardless of which directory you run python from
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import pygame

from config import (
    ACCENT_COLOR,
    BG_COLOR,
    BOARD_BG,
    BOARD_HEIGHT,
    BOARD_WIDTH,
    BUTTON_ACTIVE_COLOR,
    BUTTON_BORDER_COLOR,
    BUTTON_COLOR,
    BUTTON_HOVER_COLOR,
    BUTTON_TEXT_COLOR,
    CELL_SIZE,
    DANGER_COLOR,
    DOWN,
    FOOD_COLOR,
    FOOD_GLOW_COLOR,
    FPS,
    GRID_COLS,
    GRID_LINE_COLOR,
    GRID_ROWS,
    LEFT,
    MUTED_TEXT_COLOR,
    PANEL_BG,
    PANEL_BORDER,
    PANEL_WIDTH,
    RIGHT,
    SNAKE_BODY_COLOR,
    SNAKE_HEAD_COLOR,
    SNAKE_OUTLINE_COLOR,
    SUCCESS_COLOR,
    TEXT_COLOR,
    UP,
    WARNING_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from game import SnakeGame
from sound_fx import SoundManager


class Button:
    """Clickable on-screen UI button with hover and active states."""

    def __init__(self, x, y, width, height, label, action_id):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.action_id = action_id

    def is_clicked(self, mouse_pos):
        """Return True if mouse_pos lies inside this button."""
        return self.rect.collidepoint(mouse_pos)

    def draw(self, surface, font, mouse_pos, active=False):
        """Render the button with rounded corners and hover/active highlight."""
        hovered = self.rect.collidepoint(mouse_pos)
        if active:
            fill = BUTTON_ACTIVE_COLOR
        elif hovered:
            fill = BUTTON_HOVER_COLOR
        else:
            fill = BUTTON_COLOR

        pygame.draw.rect(surface, fill, self.rect, border_radius=8)
        pygame.draw.rect(
            surface, BUTTON_BORDER_COLOR, self.rect, width=2, border_radius=8
        )

        text_surf = font.render(self.label, True, BUTTON_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


def build_buttons():
    """Create all clickable control buttons inside the right-hand panel."""
    px = BOARD_WIDTH + 20
    full_w = PANEL_WIDTH - 40
    half_w = (full_w - 10) // 2
    mode_w = 140
    sound_w = full_w - mode_w - 10

    buttons = {
        "play_pause": Button(px, 208, half_w, 34, "Start", "play_pause"),
        "restart": Button(px + half_w + 10, 208, half_w, 34, "Restart", "restart"),
        "mode": Button(px, 248, mode_w, 34, "Mode: AI", "mode"),
        "sound": Button(px + mode_w + 10, 248, sound_w, 34, "Sound: ON", "sound"),
        "slower": Button(px, 288, half_w, 34, "Slower (-)", "slower"),
        "faster": Button(px + half_w + 10, 288, half_w, 34, "Faster (+)", "faster"),
    }

    # Clickable On-Screen D-Pad buttons for Manual Snake Movement
    dpad_w = 72
    dpad_h = 36
    center_x = BOARD_WIDTH + PANEL_WIDTH // 2
    dpad_top = 354

    buttons["up"] = Button(
        center_x - dpad_w // 2, dpad_top, dpad_w, dpad_h, "UP", "up"
    )
    buttons["left"] = Button(
        center_x - dpad_w - dpad_w // 2 - 8,
        dpad_top + dpad_h + 6,
        dpad_w,
        dpad_h,
        "LEFT",
        "left",
    )
    buttons["right"] = Button(
        center_x + dpad_w // 2 + 8,
        dpad_top + dpad_h + 6,
        dpad_w,
        dpad_h,
        "RIGHT",
        "right",
    )
    buttons["down"] = Button(
        center_x - dpad_w // 2,
        dpad_top + (dpad_h + 6) * 2,
        dpad_w,
        dpad_h,
        "DOWN",
        "down",
    )

    return buttons


def draw_board(surface, game, fonts):
    """Draw the 2D grid, food, snake body, eyes, and status overlays."""
    board_rect = pygame.Rect(0, 0, BOARD_WIDTH, BOARD_HEIGHT)
    pygame.draw.rect(surface, BOARD_BG, board_rect)

    for col in range(GRID_COLS + 1):
        x = col * CELL_SIZE
        pygame.draw.line(surface, GRID_LINE_COLOR, (x, 0), (x, BOARD_HEIGHT))
    for row in range(GRID_ROWS + 1):
        y = row * CELL_SIZE
        pygame.draw.line(surface, GRID_LINE_COLOR, (0, y), (BOARD_WIDTH, y))

    # Draw food as a fish
    if game.food is not None:
        fx, fy = game.food
        cx = fx * CELL_SIZE + CELL_SIZE // 2
        cy = fy * CELL_SIZE + CELL_SIZE // 2
        # Tail & top fin
        pygame.draw.polygon(
            surface, (255, 115, 70), [(cx - 4, cy), (cx - 12, cy - 6), (cx - 12, cy + 6)]
        )
        pygame.draw.polygon(
            surface, (255, 130, 75), [(cx - 2, cy - 5), (cx + 2, cy - 10), (cx + 4, cy - 5)]
        )
        # Body & eye
        pygame.draw.ellipse(surface, (255, 180, 60), pygame.Rect(cx - 6, cy - 6, 17, 12))
        pygame.draw.circle(surface, (255, 255, 255), (cx + 6, cy - 1), 3)
        pygame.draw.circle(surface, (20, 24, 32), (cx + 7, cy - 1), 1)
       
    # Draw snake segments from tail to head
    for index in range(len(game.snake) - 1, -1, -1):
        sx, sy = game.snake[index]
        rect = pygame.Rect(
            sx * CELL_SIZE + 2,
            sy * CELL_SIZE + 2,
            CELL_SIZE - 4,
            CELL_SIZE - 4,
        )
        color = SNAKE_HEAD_COLOR if index == 0 else SNAKE_BODY_COLOR
        pygame.draw.rect(surface, color, rect, border_radius=6)
        pygame.draw.rect(surface, SNAKE_OUTLINE_COLOR, rect, width=1, border_radius=6)

        if index == 0:
            draw_snake_eyes(surface, rect, game.direction)

    # Draw board overlay when ready, paused, or finished
    if game.status in ("READY", "PAUSED", "GAME_OVER", "WON"):
        overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 16, 24, 155))
        surface.blit(overlay, (0, 0))

        if game.status == "READY":
            title, sub = "READY TO PLAY", "Click 'Start' or any Direction button"
            title_color = ACCENT_COLOR
        elif game.status == "PAUSED":
            title, sub = "GAME PAUSED", "Click 'Resume' or press Space"
            title_color = WARNING_COLOR
        elif game.status == "WON":
            title, sub = "YOU WIN!", "Board cleared! Click 'Play Again' or 'Restart'"
            title_color = SUCCESS_COLOR
        else:
            title, sub = "GAME OVER", f"Final Score: {game.score} | Click 'Restart' or press R"
            title_color = DANGER_COLOR

        title_surf = fonts["large"].render(title, True, title_color)
        sub_surf = fonts["small"].render(sub, True, TEXT_COLOR)
        surface.blit(
            title_surf, title_surf.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2 - 18))
        )
        surface.blit(
            sub_surf, sub_surf.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2 + 22))
        )


def draw_snake_eyes(surface, head_rect, direction):
    """Draw two small eyes on the snake head facing its current direction."""
    cx, cy = head_rect.center
    dx, dy = direction

    if dx == 1:
        e1, e2 = (cx + 5, cy - 5), (cx + 5, cy + 5)
    elif dx == -1:
        e1, e2 = (cx - 5, cy - 5), (cx - 5, cy + 5)
    elif dy == -1:
        e1, e2 = (cx - 5, cy - 5), (cx + 5, cy - 5)
    else:
        e1, e2 = (cx - 5, cy + 5), (cx + 5, cy + 5)

    pygame.draw.circle(surface, BG_COLOR, e1, 3)
    pygame.draw.circle(surface, BG_COLOR, e2, 3)


def draw_panel(surface, game, sound_fx, buttons, fonts, mouse_pos):
    """Draw the right-hand info dashboard and clickable on-screen buttons."""
    panel_rect = pygame.Rect(BOARD_WIDTH, 0, PANEL_WIDTH, WINDOW_HEIGHT)
    pygame.draw.rect(surface, PANEL_BG, panel_rect)
    pygame.draw.line(
        surface, PANEL_BORDER, (BOARD_WIDTH, 0), (BOARD_WIDTH, WINDOW_HEIGHT), 2
    )

    px = BOARD_WIDTH + 20

    # Title
    header = fonts["title"].render("AI SNAKE AGENT", True, ACCENT_COLOR)
    surface.blit(header, (px, 14))

    # Score & High Score boxes
    box_w = (PANEL_WIDTH - 50) // 2
    score_box = pygame.Rect(px, 46, box_w, 52)
    best_box = pygame.Rect(px + box_w + 10, 46, box_w, 52)

    for box, label, value, color in (
        (score_box, "SCORE", str(game.score), SUCCESS_COLOR),
        (best_box, "HIGH SCORE", str(game.high_score), WARNING_COLOR),
    ):
        pygame.draw.rect(surface, BOARD_BG, box, border_radius=8)
        pygame.draw.rect(surface, PANEL_BORDER, box, width=1, border_radius=8)
        lbl_surf = fonts["tiny"].render(label, True, MUTED_TEXT_COLOR)
        val_surf = fonts["large"].render(value, True, color)
        surface.blit(lbl_surf, (box.x + 10, box.y + 6))
        surface.blit(val_surf, (box.x + 10, box.y + 22))

    # Game Info lines
    mode_text = "AI (A* + BFS)" if game.ai_mode else "MANUAL (User)"
    mode_color = SUCCESS_COLOR if game.ai_mode else WARNING_COLOR

    status_colors = {
        "READY": ACCENT_COLOR,
        "RUNNING": SUCCESS_COLOR,
        "PAUSED": WARNING_COLOR,
        "GAME_OVER": DANGER_COLOR,
        "WON": SUCCESS_COLOR,
    }
    st_color = status_colors.get(game.status, TEXT_COLOR)

    info_rows = [
        ("Status:", game.status, st_color),
        ("Mode:", mode_text, mode_color),
        ("Length:", str(len(game.snake)), TEXT_COLOR),
        ("Speed:", f"{game.get_move_delay()} ms/step", ACCENT_COLOR),
    ]

    y = 106
    for label, val, val_color in info_rows:
        lbl_s = fonts["small"].render(label, True, MUTED_TEXT_COLOR)
        val_s = fonts["small"].render(val, True, val_color)
        surface.blit(lbl_s, (px, y))
        surface.blit(val_s, (px + 75, y))
        y += 19

    # AI Decision Reason
    reason_lbl = fonts["tiny"].render(
        f"Brain: {game.ai_agent.last_reason}", True, ACCENT_COLOR
    )
    surface.blit(reason_lbl, (px, 184))

    # Update dynamic button labels
    if game.status == "READY":
        buttons["play_pause"].label = "Start"
    elif game.status == "RUNNING":
        buttons["play_pause"].label = "Pause"
    elif game.status == "PAUSED":
        buttons["play_pause"].label = "Resume"
    else:
        buttons["play_pause"].label = "Play Again"

    buttons["mode"].label = "Mode: AI" if game.ai_mode else "Mode: Manual"
    buttons["sound"].label = "Sound: ON" if sound_fx.enabled else "Sound: OFF"

    # Draw control, speed, and sound buttons
    buttons["play_pause"].draw(
        surface, fonts["small"], mouse_pos, active=(game.status == "RUNNING")
    )
    buttons["restart"].draw(surface, fonts["small"], mouse_pos, active=False)
    buttons["mode"].draw(surface, fonts["small"], mouse_pos, active=game.ai_mode)
    buttons["sound"].draw(surface, fonts["small"], mouse_pos, active=sound_fx.enabled)
    buttons["slower"].draw(surface, fonts["small"], mouse_pos, active=False)
    buttons["faster"].draw(surface, fonts["small"], mouse_pos, active=False)

    # Section label for Clickable Directional Buttons
    dpad_lbl = fonts["tiny"].render(
        "CLICKABLE DIRECTION CONTROLS:", True, MUTED_TEXT_COLOR
    )
    surface.blit(dpad_lbl, (px, 334))

    # Draw directional buttons and highlight current direction
    buttons["up"].draw(
        surface, fonts["small"], mouse_pos, active=(game.direction == UP)
    )
    buttons["left"].draw(
        surface, fonts["small"], mouse_pos, active=(game.direction == LEFT)
    )
    buttons["right"].draw(
        surface, fonts["small"], mouse_pos, active=(game.direction == RIGHT)
    )
    buttons["down"].draw(
        surface, fonts["small"], mouse_pos, active=(game.direction == DOWN)
    )

    # Footer shortcut tips
    hint1 = fonts["tiny"].render("Keys: Arrows / WASD to Move", True, MUTED_TEXT_COLOR)
    hint2 = fonts["tiny"].render("Space: Pause | M: Mode | R: Restart", True, MUTED_TEXT_COLOR)
    hint3 = fonts["tiny"].render("- / + : Speed | V: Sound On/Off", True, MUTED_TEXT_COLOR)
    surface.blit(hint1, (px, WINDOW_HEIGHT - 60))
    surface.blit(hint2, (px, WINDOW_HEIGHT - 42))
    surface.blit(hint3, (px, WINDOW_HEIGHT - 24))


def main():
    """Initialize Pygame, sound effects, and run the main game loop."""
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=1, buffer=512)
    pygame.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AI Snake Game Agent (A* + Tail Safety)")
    clock = pygame.time.Clock()

    fonts = {
        "title": pygame.font.SysFont("segoeui", 22, bold=True),
        "large": pygame.font.SysFont("segoeui", 25, bold=True),
        "small": pygame.font.SysFont("segoeui", 14, bold=True),
        "tiny": pygame.font.SysFont("segoeui", 12),
    }

    game = SnakeGame()
    sound_fx = SoundManager()
    buttons = build_buttons()

    button_direction_map = {
        "up": UP,
        "down": DOWN,
        "left": LEFT,
        "right": RIGHT,
    }
    key_direction_map = {
        pygame.K_UP: UP,
        pygame.K_w: UP,
        pygame.K_DOWN: DOWN,
        pygame.K_s: DOWN,
        pygame.K_LEFT: LEFT,
        pygame.K_a: LEFT,
        pygame.K_RIGHT: RIGHT,
        pygame.K_d: RIGHT,
    }

    last_step_time = pygame.time.get_ticks()
    running = True

    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for name, btn in buttons.items():
                    if btn.is_clicked(event.pos):
                        if name == "play_pause":
                            game.toggle_pause()
                        elif name == "restart":
                            game.reset()
                            game.status = "RUNNING"
                        elif name == "mode":
                            game.toggle_mode()
                        elif name == "sound":
                            sound_fx.toggle()
                        elif name == "slower":
                            game.slower()
                        elif name == "faster":
                            game.faster()
                        elif name in button_direction_map:
                            game.queue_direction(button_direction_map[name])

                        if name in button_direction_map:
                            sound_fx.play("dir_click")
                        else:
                            sound_fx.play("click")
                        break

            elif event.type == pygame.KEYDOWN:
                if event.key in key_direction_map:
                    game.queue_direction(key_direction_map[event.key])
                elif event.key == pygame.K_SPACE:
                    game.toggle_pause()
                elif event.key == pygame.K_m:
                    game.toggle_mode()
                elif event.key == pygame.K_r:
                    game.reset()
                    game.status = "RUNNING"
                elif event.key == pygame.K_v:
                    sound_fx.toggle()
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    game.slower()
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    game.faster()

        # Step snake movement and play any resulting sound effect
        now = pygame.time.get_ticks()
        delay = game.get_move_delay()
        if now - last_step_time >= delay:
            game.step()
            sound_event = game.pop_sound_event()
            if sound_event:
                sound_fx.play(sound_event)
            last_step_time = now

        # Render frame
        screen.fill(BG_COLOR)
        draw_board(screen, game, fonts)
        draw_panel(screen, game, sound_fx, buttons, fonts, mouse_pos)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()