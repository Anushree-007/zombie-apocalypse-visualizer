
import pygame

from config import (
    BACKGROUND,
    PANEL_BACKGROUND,
    TEXT_COLOR,
    MUTED_TEXT_COLOR,
    DEFAULT_ANIMATION_SPEED,
    MIN_ANIMATION_SPEED,
    MAX_ANIMATION_SPEED,
)

BUTTON_WIDTH = 105
BUTTON_HEIGHT = 36
BUTTON_GAP = 12

BUTTONS = {
    "previous": pygame.Rect(30, 745, 105, 32),
    "play": pygame.Rect(147, 745, 105, 32),
    "next": pygame.Rect(264, 745, 105, 32),
    "reset": pygame.Rect(381, 745, 105, 32),
    "slower": pygame.Rect(498, 745, 80, 32),
    "faster": pygame.Rect(590, 745, 80, 32),
}


def get_control_rects(screen_size):
    width, height = screen_size

    labels = {
        "previous": 90,
        "play": 90,
        "next": 90,
        "reset": 90,
        "slower": 75,
        "faster": 75,
    }

    total_width = sum(labels.values()) + BUTTON_GAP * (len(labels) - 1)
    start_x = max(20, (width - total_width) // 2)
    y = height - 75

    rects = {}
    x = start_x

    for name, button_width in labels.items():
        rects[name] = pygame.Rect(x, y, button_width, BUTTON_HEIGHT)
        x += button_width + BUTTON_GAP

    return rects


def draw_controls(screen, animation):
    rects = get_control_rects(screen.get_size())

    labels = {
        "previous": "Previous",
        "play": "Pause" if animation.playing else "Play",
        "next": "Next",
        "reset": "Reset",
        "slower": "Slower",
        "faster": "Faster",
    }

    font = pygame.font.SysFont("arial", 15, bold=True)

    for name, rect in rects.items():
        color = (42, 89, 139) if name == "play" else PANEL_BACKGROUND

        pygame.draw.rect(screen, color, rect, border_radius=7)
        pygame.draw.rect(screen, (75, 85, 105), rect, 1, border_radius=7)

        text = font.render(labels[name], True, TEXT_COLOR)
        screen.blit(text, text.get_rect(center=rect.center))

    speed_text = font.render(
        f"Animation speed: {animation.speed} steps/sec",
        True,
        MUTED_TEXT_COLOR,
    )

    speed_rect = speed_text.get_rect(
        center=(screen.get_width() // 2, screen.get_height() - 25)
    )
    screen.blit(speed_text, speed_rect)


def handle_control_event(event, animation, screen_size=None):
    if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
        return False

    if screen_size is None:
        screen_size = pygame.display.get_surface().get_size()

    rects = get_control_rects(screen_size)
    mouse_pos = event.pos

    if rects["previous"].collidepoint(mouse_pos):
        animation.previous_step()
        return True

    if rects["play"].collidepoint(mouse_pos):
        animation.toggle_playback()
        return True

    if rects["next"].collidepoint(mouse_pos):
        animation.next_step()
        return True

    if rects["reset"].collidepoint(mouse_pos):
        animation.reset()
        return True

    if rects["slower"].collidepoint(mouse_pos):
        animation.set_speed(
            max(MIN_ANIMATION_SPEED, animation.speed - 1)
        )
        return True

    if rects["faster"].collidepoint(mouse_pos):
        animation.set_speed(
            min(MAX_ANIMATION_SPEED, animation.speed + 1)
        )
        return True

    return False
