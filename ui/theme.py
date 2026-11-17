"""Theme configuration, colors, typography, and procedural drawing helpers
for the AI Tic-Tac-Toe premium interface.
"""

import math
from typing import Dict, Optional, Tuple
import pygame

# --- Color Palette (Defined in Prompt Specification) ---
COLOR_MAIN_BG: Tuple[int, int, int] = (11, 17, 32)        # #0B1120
COLOR_SECONDARY_BG: Tuple[int, int, int] = (17, 28, 48)   # #111C30
COLOR_PANEL_BG: Tuple[int, int, int] = (23, 36, 58)       # #17243A
COLOR_PANEL_HOVER: Tuple[int, int, int] = (29, 46, 73)    # Subtle highlight
COLOR_CELL_BG: Tuple[int, int, int] = (19, 30, 49)        # Unhovered cell
COLOR_CELL_HOVER: Tuple[int, int, int] = (27, 43, 69)     # Hovered cell

COLOR_ACCENT_CYAN: Tuple[int, int, int] = (34, 211, 238)  # #22D3EE Primary accent
COLOR_ACCENT_VIOLET: Tuple[int, int, int] = (167, 139, 250) # #A78BFA Secondary accent
COLOR_PLAYER_X: Tuple[int, int, int] = (34, 211, 238)     # #22D3EE Player X (Cyan)
COLOR_PLAYER_O: Tuple[int, int, int] = (251, 113, 133)    # #FB7185 Player O (Coral)
COLOR_SUCCESS: Tuple[int, int, int] = (52, 211, 153)      # #34D399 Success state

COLOR_TEXT_PRIMARY: Tuple[int, int, int] = (241, 245, 249) # #F1F5F9
COLOR_TEXT_SECONDARY: Tuple[int, int, int] = (148, 163, 184) # #94A3B8
COLOR_TEXT_MUTED: Tuple[int, int, int] = (90, 107, 130)   # Subtle / disabled
COLOR_BORDER: Tuple[int, int, int] = (38, 54, 79)         # #26364F Subtle borders
COLOR_BORDER_FOCUS: Tuple[int, int, int] = (56, 189, 248) # Subtle cyan focus border


class FontManager:
    """Manages high-DPI font loading with system font fallback."""
    _fonts: Dict[Tuple[int, bool], pygame.font.Font] = {}
    _preferred_names = ["segoeui", "inter", "roboto", "sfprotext", "arial", "helvetica"]

    @classmethod
    def get(cls, size: int, bold: bool = False) -> pygame.font.Font:
        key = (size, bold)
        if key in cls._fonts:
            return cls._fonts[key]

        font = None
        for name in cls._preferred_names:
            try:
                font = pygame.font.SysFont(name, size, bold=bold)
                if font:
                    break
            except Exception:
                continue

        if not font:
            font = pygame.font.Font(None, size)

        cls._fonts[key] = font
        return font


def draw_rounded_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fill_color: Optional[Tuple[int, int, int]],
    border_color: Optional[Tuple[int, int, int]] = None,
    border_width: int = 1,
    radius: int = 8,
) -> None:
    """Draws a rounded rectangle with optional fill and border."""
    if rect.width <= 0 or rect.height <= 0:
        return
    r = min(radius, rect.width // 2, rect.height // 2)
    if fill_color is not None:
        pygame.draw.rect(surface, fill_color, rect, border_radius=r)
    if border_color is not None and border_width > 0:
        pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=r)


def draw_glow(
    surface: pygame.Surface,
    rect: pygame.Rect,
    glow_color: Tuple[int, int, int],
    radius: int = 12,
    alpha: int = 40,
) -> None:
    """Draws a soft subtle glow around a rectangle."""
    if alpha <= 0 or rect.width <= 0 or rect.height <= 0:
        return
    glow_rect = rect.inflate(radius * 2, radius * 2)
    glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
    inner_alpha = min(255, alpha)
    draw_rounded_rect(
        glow_surf,
        pygame.Rect(radius // 2, radius // 2, glow_rect.width - radius, glow_rect.height - radius),
        fill_color=(glow_color[0], glow_color[1], glow_color[2], inner_alpha // 2),
        border_color=(glow_color[0], glow_color[1], glow_color[2], inner_alpha),
        border_width=2,
        radius=radius + 4,
    )
    surface.blit(glow_surf, glow_rect.topleft)


def draw_x_piece(
    surface: pygame.Surface,
    rect: pygame.Rect,
    color: Tuple[int, int, int] = COLOR_PLAYER_X,
    progress: float = 1.0,
    alpha: int = 255,
) -> None:
    """Vectorial drawing of Player X with smooth animated expansion."""
    w = rect.width
    if w <= 4:
        return

    padding = max(8, int(w * 0.24))
    stroke = max(3, int(w * 0.11))
    cx, cy = rect.centerx, rect.centery
    span = (w // 2 - padding) * min(1.0, max(0.0, progress))

    if span <= 1:
        return

    target_size = (w, rect.height)
    # Render at 2x supersampling for high-quality antialiasing
    scale = 2
    supersurf = pygame.Surface((target_size[0] * scale, target_size[1] * scale), pygame.SRCALPHA)
    scx = supersurf.get_width() // 2
    scy = supersurf.get_height() // 2
    s_span = span * scale
    s_stroke = stroke * scale
    draw_color = (color[0], color[1], color[2], alpha)

    # Line 1: Top-Left to Bottom-Right
    p1 = (scx - s_span, scy - s_span)
    p2 = (scx + s_span, scy + s_span)
    pygame.draw.line(supersurf, draw_color, p1, p2, int(s_stroke))
    # Round caps
    pygame.draw.circle(supersurf, draw_color, (int(p1[0]), int(p1[1])), int(s_stroke // 2))
    pygame.draw.circle(supersurf, draw_color, (int(p2[0]), int(p2[1])), int(s_stroke // 2))

    # Line 2: Bottom-Left to Top-Right
    p3 = (scx - s_span, scy + s_span)
    p4 = (scx + s_span, scy - s_span)
    pygame.draw.line(supersurf, draw_color, p3, p4, int(s_stroke))
    pygame.draw.circle(supersurf, draw_color, (int(p3[0]), int(p3[1])), int(s_stroke // 2))
    pygame.draw.circle(supersurf, draw_color, (int(p4[0]), int(p4[1])), int(s_stroke // 2))

    downscaled = pygame.transform.smoothscale(supersurf, target_size)
    surface.blit(downscaled, rect.topleft)


def draw_o_piece(
    surface: pygame.Surface,
    rect: pygame.Rect,
    color: Tuple[int, int, int] = COLOR_PLAYER_O,
    progress: float = 1.0,
    alpha: int = 255,
) -> None:
    """Vectorial drawing of Player O with smooth animated expansion."""
    w = rect.width
    if w <= 4:
        return

    padding = max(8, int(w * 0.23))
    stroke = max(3, int(w * 0.11))
    radius = (w // 2 - padding) * min(1.0, max(0.0, progress))

    if radius <= 2:
        return

    target_size = (w, rect.height)
    scale = 2
    supersurf = pygame.Surface((target_size[0] * scale, target_size[1] * scale), pygame.SRCALPHA)
    scx = supersurf.get_width() // 2
    scy = supersurf.get_height() // 2
    s_radius = radius * scale
    s_stroke = stroke * scale
    draw_color = (color[0], color[1], color[2], alpha)

    if s_radius > s_stroke:
        pygame.draw.circle(supersurf, draw_color, (scx, scy), int(s_radius), int(s_stroke))
    else:
        pygame.draw.circle(supersurf, draw_color, (scx, scy), int(s_radius))

    downscaled = pygame.transform.smoothscale(supersurf, target_size)
    surface.blit(downscaled, rect.topleft)


def draw_winning_line(
    surface: pygame.Surface,
    start_pos: Tuple[int, int],
    end_pos: Tuple[int, int],
    color: Tuple[int, int, int] = COLOR_SUCCESS,
    progress: float = 1.0,
    thickness: int = 6,
) -> None:
    """Draws a smooth glowing line connecting winning cells."""
    prog = min(1.0, max(0.0, progress))
    current_end = (
        int(start_pos[0] + (end_pos[0] - start_pos[0]) * prog),
        int(start_pos[1] + (end_pos[1] - start_pos[1]) * prog),
    )

    dx = current_end[0] - start_pos[0]
    dy = current_end[1] - start_pos[1]
    dist = math.hypot(dx, dy)
    if dist < 2:
        return

    # Outer soft glow layer
    glow_color = (color[0], color[1], color[2], 70)
    glow_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    pygame.draw.line(glow_surf, glow_color, start_pos, current_end, thickness + 8)
    pygame.draw.circle(glow_surf, glow_color, start_pos, (thickness + 8) // 2)
    pygame.draw.circle(glow_surf, glow_color, current_end, (thickness + 8) // 2)
    surface.blit(glow_surf, (0, 0))

    # Core crisp line
    pygame.draw.line(surface, color, start_pos, current_end, thickness)
    pygame.draw.circle(surface, color, start_pos, thickness // 2)
    pygame.draw.circle(surface, color, current_end, thickness // 2)


def draw_sound_icon(
    surface: pygame.Surface,
    center: Tuple[int, int],
    color: Tuple[int, int, int],
    is_muted: bool,
    size: int = 18,
) -> None:
    """Draws a clean modern speaker icon with mute slash or waves."""
    cx, cy = center
    half = size // 2
    # Speaker body
    points = [
        (cx - half + 2, cy - 3),
        (cx - 2, cy - 3),
        (cx + 2, cy - half + 2),
        (cx + 2, cy + half - 2),
        (cx - 2, cy + 3),
        (cx - half + 2, cy + 3),
    ]
    pygame.draw.polygon(surface, color, points)

    if is_muted:
        # Diagonal slash
        pygame.draw.line(surface, COLOR_PLAYER_O, (cx - half, cy - half), (cx + half + 2, cy + half + 2), 2)
    else:
        # Subtle sound wave arcs
        arc_rect1 = pygame.Rect(cx - 1, cy - 5, 8, 10)
        pygame.draw.arc(surface, color, arc_rect1, -math.pi / 2.5, math.pi / 2.5, 2)
        arc_rect2 = pygame.Rect(cx + 2, cy - 8, 12, 16)
        pygame.draw.arc(surface, color, arc_rect2, -math.pi / 2.5, math.pi / 2.5, 2)
