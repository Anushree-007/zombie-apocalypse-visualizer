
import pygame

from config import (
    TEXT_COLOR,
    PANEL_BACKGROUND,
    GRID_X,
    GRID_Y
)


BUTTON_Y = 745
BUTTON_WIDTH = 105
BUTTON_HEIGHT = 32
BUTTON_GAP = 12

BUTTONS = {
    "previous": pygame.Rect(30, BUTTON_Y, BUTTON_WIDTH, BUTTON_HEIGHT),
    "play": pygame.Rect(147, BUTTON_Y, BUTTON_WIDTH, BUTTON_HEIGHT),
    "next": pygame.Rect(264, BUTTON_Y, BUTTON_WIDTH, BUTTON_HEIGHT),
    "reset": pygame.Rect(381, BUTTON_Y, BUTTON_WIDTH, BUTTON_HEIGHT),
    "slower": pygame.Rect(498, BUTTON_Y, 80, BUTTON_HEIGHT),
    "faster": pygame.Rect(590, BUTTON_Y, 80, BUTTON_HEIGHT)
}


def draw_button(screen, rect, label, font, enabled=True):
    color = PANEL_BACKGROUND if enabled else (45, 48, 55)

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=6
    )

    pygame.draw.rect(
        screen,
        (95, 110, 130),
        rect,
        width=1,
        border_radius=6
    )

    text = font.render(
        label,
        True,
        TEXT_COLOR if enabled else (120, 120, 120)
    )

    text_rect = text.get_rect(center=rect.center)
    screen.blit(text, text_rect)


def draw_controls(screen, animation):
    font = pygame.font.SysFont("arial", 14, bold=True)

    draw_button(
        screen,
        BUTTONS["previous"],
        "Previous",
        font
    )

    play_label = "Pause" if animation.playing else "Play"

    draw_button(
        screen,
        BUTTONS["play"],
        play_label,
        font
    )

    draw_button(
        screen,
        BUTTONS["next"],
        "Next",
        font
    )

    draw_button(
        screen,
        BUTTONS["reset"],
        "Reset",
        font
    )

    draw_button(
        screen,
        BUTTONS["slower"],
        "Slower",
        font
    )

    draw_button(
        screen,
        BUTTONS["faster"],
        "Faster",
        font
    )

    speed_font = pygame.font.SysFont("arial", 13)

    speed_text = speed_font.render(
        f"Speed: {animation.speed} steps/sec",
        True,
        TEXT_COLOR
    )

    screen.blit(speed_text, (30, 780))


def handle_control_event(event, animation):
    """
    Handle mouse clicks on playback controls.
    Returns True if a playback control was clicked.
    """
    if event.type != pygame.MOUSEBUTTONDOWN:
        return False

    if event.button != 1:
        return False

    position = event.pos

    if BUTTONS["previous"].collidepoint(position):
        animation.pause()
        animation.previous_step()
        return True

    if BUTTONS["play"].collidepoint(position):
        animation.toggle_playback()
        return True

    if BUTTONS["next"].collidepoint(position):
        animation.pause()
        animation.next_step()
        return True

    if BUTTONS["reset"].collidepoint(position):
        animation.reset()
        return True

    if BUTTONS["slower"].collidepoint(position):
        animation.set_speed(animation.speed - 1)
        return True

    if BUTTONS["faster"].collidepoint(position):
        animation.set_speed(animation.speed + 1)
        return True

    return False
