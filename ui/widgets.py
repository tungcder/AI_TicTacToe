"""UI components and interactive widgets for the AI Tic-Tac-Toe premium interface.
Includes Button, SegmentedControl, ScoreCard, StatusCard, and Header.
"""

import math
from typing import Callable, List, Optional, Tuple
import pygame

from ui.theme import (
    COLOR_ACCENT_CYAN,
    COLOR_ACCENT_VIOLET,
    COLOR_BORDER,
    COLOR_BORDER_FOCUS,
    COLOR_MAIN_BG,
    COLOR_PANEL_BG,
    COLOR_PANEL_HOVER,
    COLOR_PLAYER_O,
    COLOR_PLAYER_X,
    COLOR_SECONDARY_BG,
    COLOR_SUCCESS,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FontManager,
    draw_glow,
    draw_rounded_rect,
    draw_sound_icon,
)


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        variant: str = "secondary",  # "primary", "secondary", "accent", "ghost"
        on_click: Optional[Callable[[], None]] = None,
        disabled: bool = False,
        icon: Optional[str] = None,
        tooltip: str = "",
    ) -> None:
        self.rect = rect
        self.label = label
        self.variant = variant
        self.on_click = on_click
        self.disabled = disabled
        self.icon = icon
        self.tooltip = tooltip
        self.hover_progress: float = 0.0
        self.click_progress: float = 0.0
        self._is_hovered: bool = False

    def update(self, mouse_pos: Tuple[int, int], dt: float) -> None:
        self._is_hovered = self.rect.collidepoint(mouse_pos) and not self.disabled
        target = 1.0 if self._is_hovered else 0.0
        speed = 8.0 * dt
        self.hover_progress += (target - self.hover_progress) * min(1.0, speed)

        if self.click_progress > 0:
            self.click_progress = max(0.0, self.click_progress - 6.0 * dt)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.disabled:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.click_progress = 1.0
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.click_progress > 0:
                self.click_progress = 0.0
                if self.on_click:
                    self.on_click()
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        # Scale slightly on click feedback
        draw_rect = self.rect
        if self.click_progress > 0:
            shrink = int(self.click_progress * 2)
            draw_rect = self.rect.inflate(-shrink, -shrink)

        # Determine colors based on variant and hover progress
        hp = self.hover_progress
        if self.disabled:
            bg_color = (COLOR_PANEL_BG[0] // 2, COLOR_PANEL_BG[1] // 2, COLOR_PANEL_BG[2] // 2)
            border_color = (COLOR_BORDER[0] // 2, COLOR_BORDER[1] // 2, COLOR_BORDER[2] // 2)
            text_color = COLOR_TEXT_MUTED
        elif self.variant == "primary":
            # Cyan filled button
            r = int(COLOR_ACCENT_CYAN[0] * (0.85 + 0.15 * hp))
            g = int(COLOR_ACCENT_CYAN[1] * (0.85 + 0.15 * hp))
            b = int(COLOR_ACCENT_CYAN[2] * (0.85 + 0.15 * hp))
            bg_color = (r, g, b)
            border_color = None
            text_color = COLOR_MAIN_BG  # High contrast dark text on bright cyan
            if hp > 0.1:
                draw_glow(surface, draw_rect, COLOR_ACCENT_CYAN, radius=8, alpha=int(30 * hp))
        elif self.variant == "accent":
            # Violet button
            r = int(COLOR_ACCENT_VIOLET[0] * (0.85 + 0.15 * hp))
            g = int(COLOR_ACCENT_VIOLET[1] * (0.85 + 0.15 * hp))
            b = int(COLOR_ACCENT_VIOLET[2] * (0.85 + 0.15 * hp))
            bg_color = (r, g, b)
            border_color = None
            text_color = COLOR_TEXT_PRIMARY
            if hp > 0.1:
                draw_glow(surface, draw_rect, COLOR_ACCENT_VIOLET, radius=8, alpha=int(30 * hp))
        elif self.variant == "ghost":
            bg_color = (
                int(COLOR_PANEL_HOVER[0] * hp),
                int(COLOR_PANEL_HOVER[1] * hp),
                int(COLOR_PANEL_HOVER[2] * hp),
            ) if hp > 0.05 else None
            border_color = None
            text_color = COLOR_TEXT_PRIMARY if hp > 0.3 else COLOR_TEXT_SECONDARY
        else:
            # Secondary (Default) - dark card background with subtle border
            r = int(COLOR_PANEL_BG[0] + (COLOR_PANEL_HOVER[0] - COLOR_PANEL_BG[0]) * hp)
            g = int(COLOR_PANEL_BG[1] + (COLOR_PANEL_HOVER[1] - COLOR_PANEL_BG[1]) * hp)
            b = int(COLOR_PANEL_BG[2] + (COLOR_PANEL_HOVER[2] - COLOR_PANEL_BG[2]) * hp)
            bg_color = (r, g, b)

            br = int(COLOR_BORDER[0] + (COLOR_BORDER_FOCUS[0] - COLOR_BORDER[0]) * hp)
            bg = int(COLOR_BORDER[1] + (COLOR_BORDER_FOCUS[1] - COLOR_BORDER[1]) * hp)
            bb = int(COLOR_BORDER[2] + (COLOR_BORDER_FOCUS[2] - COLOR_BORDER[2]) * hp)
            border_color = (br, bg, bb)
            text_color = COLOR_TEXT_PRIMARY if hp > 0.3 else COLOR_TEXT_SECONDARY

        draw_rounded_rect(
            surface,
            draw_rect,
            fill_color=bg_color,
            border_color=border_color,
            border_width=1,
            radius=6,
        )

        font = FontManager.get(13, bold=(self.variant in ("primary", "accent")))
        rendered_text = font.render(self.label, True, text_color)
        surface.blit(rendered_text, rendered_text.get_rect(center=draw_rect.center))


class SegmentedControl:
    """A polished segmented switch / pill selector for choosing one option among many."""

    def __init__(
        self,
        rect: pygame.Rect,
        options: List[str],
        selected_index: int = 0,
        on_change: Optional[Callable[[int], None]] = None,
        accent_color: Tuple[int, int, int] = COLOR_ACCENT_CYAN,
    ) -> None:
        self.rect = rect
        self.options = options
        self.selected_index = selected_index
        self.on_change = on_change
        self.accent_color = accent_color
        self.hovered_index: int = -1
        self._thumb_x: float = 0.0

    def update(self, mouse_pos: Tuple[int, int], dt: float) -> None:
        self.hovered_index = -1
        if self.rect.collidepoint(mouse_pos) and len(self.options) > 0:
            seg_w = self.rect.width / len(self.options)
            idx = int((mouse_pos[0] - self.rect.x) // seg_w)
            if 0 <= idx < len(self.options):
                self.hovered_index = idx

        # Smooth glide of active thumb indicator
        if len(self.options) > 0:
            seg_w = self.rect.width / len(self.options)
            target_x = self.selected_index * seg_w
            self._thumb_x += (target_x - self._thumb_x) * min(1.0, 14.0 * dt)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and len(self.options) > 0:
                seg_w = self.rect.width / len(self.options)
                idx = int((event.pos[0] - self.rect.x) // seg_w)
                if 0 <= idx < len(self.options) and idx != self.selected_index:
                    self.selected_index = idx
                    if self.on_change:
                        self.on_change(idx)
                    return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        n = len(self.options)
        if n == 0:
            return

        # Container pill
        draw_rounded_rect(
            surface,
            self.rect,
            fill_color=COLOR_SECONDARY_BG,
            border_color=COLOR_BORDER,
            border_width=1,
            radius=6,
        )

        seg_w = self.rect.width / n
        pad = 2

        # Active thumb
        thumb_rect = pygame.Rect(
            int(self.rect.x + self._thumb_x + pad),
            self.rect.y + pad,
            int(seg_w - pad * 2),
            self.rect.height - pad * 2,
        )
        draw_rounded_rect(
            surface,
            thumb_rect,
            fill_color=COLOR_PANEL_BG,
            border_color=self.accent_color,
            border_width=1,
            radius=5,
        )

        # Draw segment texts
        font_regular = FontManager.get(12, bold=False)
        font_active = FontManager.get(12, bold=True)

        for i, opt in enumerate(self.options):
            opt_rect = pygame.Rect(
                int(self.rect.x + i * seg_w),
                self.rect.y,
                int(seg_w),
                self.rect.height,
            )
            is_active = (i == self.selected_index)
            is_hover = (i == self.hovered_index and not is_active)

            if is_hover:
                hover_rect = opt_rect.inflate(-pad * 2, -pad * 2)
                draw_rounded_rect(surface, hover_rect, fill_color=(25, 40, 64), radius=4)

            font = font_active if is_active else font_regular
            color = COLOR_TEXT_PRIMARY if is_active else (
                COLOR_TEXT_PRIMARY if is_hover else COLOR_TEXT_SECONDARY
            )
            text = font.render(opt, True, color)
            surface.blit(text, text.get_rect(center=opt_rect.center))


class ScoreCard:
    """Displays Scoreboard: Player Wins, AI Wins, Draws in a balanced 3-column stats panel."""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect

    def draw(
        self,
        surface: pygame.Surface,
        x_wins: int,
        o_wins: int,
        draws: int,
        label_x: str = "YOU (X)",
        label_o: str = "AI (O)",
    ) -> None:
        # Panel container
        draw_rounded_rect(
            surface,
            self.rect,
            fill_color=COLOR_PANEL_BG,
            border_color=COLOR_BORDER,
            border_width=1,
            radius=8,
        )

        # Title
        font_title = FontManager.get(11, bold=True)
        title_surf = font_title.render("SCOREBOARD", True, COLOR_TEXT_MUTED)
        surface.blit(title_surf, (self.rect.x + 14, self.rect.y + 10))

        # 3 Columns
        content_y = self.rect.y + 28
        col_w = self.rect.width / 3.0

        stats = [
            (label_x, x_wins, COLOR_PLAYER_X),
            ("DRAWS", draws, COLOR_TEXT_SECONDARY),
            (label_o, o_wins, COLOR_PLAYER_O),
        ]

        font_label = FontManager.get(11, bold=False)
        font_num = FontManager.get(22, bold=True)

        for i, (label, val, color) in enumerate(stats):
            col_cx = int(self.rect.x + i * col_w + col_w / 2)

            num_surf = font_num.render(str(val), True, color)
            surface.blit(num_surf, num_surf.get_rect(center=(col_cx, content_y + 16)))

            lbl_surf = font_label.render(label, True, COLOR_TEXT_SECONDARY)
            surface.blit(lbl_surf, lbl_surf.get_rect(center=(col_cx, content_y + 36)))

            if i < 2:
                # Subtle vertical divider
                div_x = int(self.rect.x + (i + 1) * col_w)
                pygame.draw.line(
                    surface,
                    COLOR_BORDER,
                    (div_x, content_y + 4),
                    (div_x, content_y + 42),
                    1,
                )


class StatusCard:
    """Displays current game status, active turn, AI thinking animation, and algorithm badge."""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect
        self.pulse_time: float = 0.0

    def update(self, dt: float) -> None:
        self.pulse_time += dt

    def draw(
        self,
        surface: pygame.Surface,
        current_player: int,
        winner: int,
        is_game_over: bool,
        is_ai_thinking: bool,
        badge_text: str = "",
        mode: str = "human_vs_ai",
        ai_algo: str = "mcts",
        ai1_algo: str = "mcts",
        ai2_algo: str = "minimax",
    ) -> None:
        draw_rounded_rect(
            surface,
            self.rect,
            fill_color=COLOR_PANEL_BG,
            border_color=COLOR_BORDER,
            border_width=1,
            radius=8,
        )

        font_header = FontManager.get(11, bold=True)
        title_surf = font_header.render("GAME STATUS", True, COLOR_TEXT_MUTED)
        surface.blit(title_surf, (self.rect.x + 14, self.rect.y + 10))

        # Algorithm / Mode Badge on top right of card (if badge_text provided)
        if badge_text:
            diff_font = FontManager.get(10, bold=True)
            diff_text = diff_font.render(badge_text.upper(), True, COLOR_ACCENT_VIOLET)
            badge_w = diff_text.get_width() + 12
            badge_rect = pygame.Rect(self.rect.right - badge_w - 12, self.rect.y + 8, badge_w, 18)
            draw_rounded_rect(
                surface,
                badge_rect,
                fill_color=COLOR_SECONDARY_BG,
                border_color=COLOR_BORDER,
                border_width=1,
                radius=4,
            )
            surface.blit(diff_text, diff_text.get_rect(center=badge_rect.center))

        # Main Status Row
        content_y = self.rect.y + 36

        if winner != 0:
            win_color = COLOR_PLAYER_X if winner == 1 else COLOR_PLAYER_O
            if mode == "human_vs_ai":
                win_name = "You" if winner == 1 else f"AI ({ai_algo.upper()})"
            elif mode == "ai_vs_ai":
                win_name = f"AI 1 ({ai1_algo.upper()})" if winner == 1 else f"AI 2 ({ai2_algo.upper()})"
            else:
                win_name = "Player X" if winner == 1 else "Player O"
            msg = f"{win_name} Won!"
            status_color = COLOR_SUCCESS

            # Glowing indicator dot
            dot_center = (self.rect.x + 22, content_y + 8)
            pulse = 0.7 + 0.3 * math.sin(self.pulse_time * 6.0)
            glow_surf = pygame.Surface((24, 24), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (win_color[0], win_color[1], win_color[2], int(120 * pulse)), (12, 12), 10)
            surface.blit(glow_surf, (dot_center[0] - 12, dot_center[1] - 12))
            pygame.draw.circle(surface, win_color, dot_center, 5)

            font_main = FontManager.get(15, bold=True)
            text_surf = font_main.render(msg, True, status_color)
            surface.blit(text_surf, (self.rect.x + 36, content_y))

            font_sub = FontManager.get(11, bold=False)
            sub_surf = font_sub.render("Match completed. Press Restart to replay.", True, COLOR_TEXT_SECONDARY)
            surface.blit(sub_surf, (self.rect.x + 36, content_y + 20))

        elif is_game_over:
            # Draw
            dot_center = (self.rect.x + 22, content_y + 8)
            pygame.draw.circle(surface, COLOR_TEXT_MUTED, dot_center, 5)

            font_main = FontManager.get(15, bold=True)
            text_surf = font_main.render("Match Draw", True, COLOR_TEXT_PRIMARY)
            surface.blit(text_surf, (self.rect.x + 36, content_y))

            font_sub = FontManager.get(11, bold=False)
            sub_surf = font_sub.render("Well fought! No winner this round.", True, COLOR_TEXT_SECONDARY)
            surface.blit(sub_surf, (self.rect.x + 36, content_y + 20))

        elif is_ai_thinking:
            if mode == "human_vs_ai":
                thinking_name = f"AI ({ai_algo.upper()})"
                thinking_sub = f"Computing optimal {ai_algo.upper()} move"
            elif mode == "ai_vs_ai":
                active_algo = ai1_algo.upper() if current_player == 1 else ai2_algo.upper()
                ai_num = "1" if current_player == 1 else "2"
                thinking_name = f"AI {ai_num} ({active_algo})"
                thinking_sub = f"Computing optimal {active_algo} move"
            else:
                thinking_name = "AI"
                thinking_sub = "Computing optimal move"

            font_main = FontManager.get(15, bold=True)
            text_surf = font_main.render(f"{thinking_name} is thinking...", True, COLOR_ACCENT_VIOLET)
            surface.blit(text_surf, (self.rect.x + 36, content_y))

            dot_center = (self.rect.x + 22, content_y + 8)
            pulse = 0.5 + 0.5 * math.sin(self.pulse_time * 8.0)
            glow_surf = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surf,
                (COLOR_ACCENT_VIOLET[0], COLOR_ACCENT_VIOLET[1], COLOR_ACCENT_VIOLET[2], int(120 * pulse)),
                (10, 10),
                8,
            )
            surface.blit(glow_surf, (dot_center[0] - 10, dot_center[1] - 10))
            pygame.draw.circle(surface, COLOR_ACCENT_VIOLET, dot_center, 4)

            # Subtitle
            font_sub = FontManager.get(11, bold=False)
            sub_surf = font_sub.render(thinking_sub, True, COLOR_TEXT_SECONDARY)
            surface.blit(sub_surf, (self.rect.x + 36, content_y + 20))

        else:
            # Active Turn
            turn_color = COLOR_PLAYER_X if current_player == 1 else COLOR_PLAYER_O
            if mode == "human_vs_ai":
                turn_label = "Your Turn (X)" if current_player == 1 else f"AI's Turn (O)"
            elif mode == "ai_vs_ai":
                algo_str = ai1_algo.upper() if current_player == 1 else ai2_algo.upper()
                turn_label = f"AI 1's Turn ({algo_str})" if current_player == 1 else f"AI 2's Turn ({algo_str})"
            else:
                turn_label = "Player X's Turn" if current_player == 1 else "Player O's Turn"

            dot_center = (self.rect.x + 22, content_y + 8)
            pulse = 0.6 + 0.4 * math.sin(self.pulse_time * 4.0)
            glow_surf = pygame.Surface((22, 22), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surf,
                (turn_color[0], turn_color[1], turn_color[2], int(80 * pulse)),
                (11, 11),
                8,
            )
            surface.blit(glow_surf, (dot_center[0] - 11, dot_center[1] - 11))
            pygame.draw.circle(surface, turn_color, dot_center, 5)

            font_main = FontManager.get(15, bold=True)
            text_surf = font_main.render(turn_label, True, COLOR_TEXT_PRIMARY)
            surface.blit(text_surf, (self.rect.x + 36, content_y))

            font_sub = FontManager.get(11, bold=False)
            sub_txt = "AI is waiting to move" if (mode == "ai_vs_ai" or (mode == "human_vs_ai" and current_player == -1)) else "Click an empty cell on the board to move"
            sub_surf = font_sub.render(sub_txt, True, COLOR_TEXT_SECONDARY)
            surface.blit(sub_surf, (self.rect.x + 36, content_y + 20))


class Header:
    """Header component: Game logo & title on left, subtle subtitle, sound & grid controls on right."""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect
        self.btn_sound: Optional[Button] = None
        self.btn_grid: Optional[Button] = None

    def draw(
        self,
        surface: pygame.Surface,
        is_muted: bool,
        board_label: str = "3x3",
    ) -> None:
        # Subtle header background and bottom border
        draw_rounded_rect(surface, self.rect, fill_color=COLOR_MAIN_BG)
        pygame.draw.line(
            surface,
            COLOR_BORDER,
            (self.rect.left, self.rect.bottom - 1),
            (self.rect.right, self.rect.bottom - 1),
            1,
        )

        # Left Logo: Stylized 3x3 tech badge
        logo_x = self.rect.x + 18
        logo_y = self.rect.y + (self.rect.height - 24) // 2
        logo_rect = pygame.Rect(logo_x, logo_y, 24, 24)
        draw_rounded_rect(
            surface,
            logo_rect,
            fill_color=COLOR_SECONDARY_BG,
            border_color=COLOR_BORDER,
            border_width=1,
            radius=5,
        )
        # Mini 3x3 dots
        for dr in range(3):
            for dc in range(3):
                px = logo_x + 5 + dc * 7
                py = logo_y + 5 + dr * 7
                c = COLOR_ACCENT_CYAN if (dr + dc) % 2 == 0 else COLOR_PLAYER_O
                pygame.draw.circle(surface, c, (px, py), 1)

        # Title and Subtitle
        text_x = logo_x + 34
        font_title = FontManager.get(16, bold=True)
        title_surf = font_title.render("TIC TAC TOE AI", True, COLOR_TEXT_PRIMARY)
        surface.blit(title_surf, (text_x, self.rect.y + 12))

        font_sub = FontManager.get(11, bold=False)
        sub_surf = font_sub.render("Challenge your intelligence", True, COLOR_TEXT_SECONDARY)
        surface.blit(sub_surf, (text_x, self.rect.y + 32))
