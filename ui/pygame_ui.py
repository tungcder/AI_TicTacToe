"""AI Tic-Tac-Toe Modern Minimalist + Premium Gaming UI.

A polished, high-contrast, responsive strategy game interface with smooth
animations, procedural audio, undo support, scoreboard, and adaptive layout.
"""

from concurrent.futures import Future, ThreadPoolExecutor
import math
import time
from typing import Callable, Dict, List, Optional, Tuple

import pygame

from ai.mcts import choose_mcts_move
from ai.minimax import choose_minimax_move
from game import EMPTY, PLAYER_O, PLAYER_X, Game
from ui.sound import SoundManager
from ui.theme import (
    COLOR_ACCENT_CYAN,
    COLOR_ACCENT_VIOLET,
    COLOR_BORDER,
    COLOR_BORDER_FOCUS,
    COLOR_CELL_BG,
    COLOR_CELL_HOVER,
    COLOR_MAIN_BG,
    COLOR_PANEL_BG,
    COLOR_PLAYER_O,
    COLOR_PLAYER_X,
    COLOR_SECONDARY_BG,
    COLOR_SUCCESS,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    FontManager,
    draw_glow,
    draw_o_piece,
    draw_rounded_rect,
    draw_sound_icon,
    draw_winning_line,
    draw_x_piece,
)
from ui.widgets import Button, Header, ScoreCard, SegmentedControl, StatusCard

Move = Tuple[int, int]
Agent = Callable[[Game], Optional[Move]]


class CellAnimation:
    """Tracks state and animation transitions for a single board tile."""

    def __init__(self) -> None:
        self.hover_progress: float = 0.0
        self.click_progress: float = 0.0
        self.placed_time: float = 0.0
        self.has_piece: bool = False

    def trigger_place(self) -> None:
        self.placed_time = time.time()
        self.has_piece = True

    def trigger_click(self) -> None:
        self.click_progress = 1.0

    def update(self, is_hovered: bool, dt: float) -> None:
        target_hover = 1.0 if is_hovered else 0.0
        self.hover_progress += (target_hover - self.hover_progress) * min(1.0, 14.0 * dt)
        if self.click_progress > 0:
            self.click_progress = max(0.0, self.click_progress - 8.0 * dt)


class TicTacToeApp:
    def __init__(self, initial_game: Optional[Game] = None, ai_agent: Optional[Agent] = None) -> None:
        # Window & Display
        self.width: int = 1040
        self.height: int = 700
        self.screen: pygame.Surface = pygame.display.set_mode(
            (self.width, self.height), pygame.RESIZABLE
        )
        pygame.display.set_caption("TIC TAC TOE AI - Challenge your intelligence")

        # Sound & Agent
        self.sound = SoundManager()
        # Nếu truyền agent riêng (ví dụ MCTS), giao diện sẽ gọi agent đó.
        # Khi không truyền agent, dùng thuật toán được chọn trong giao diện.
        self.base_ai_agent: Optional[Agent] = ai_agent

        # Game Settings
        self.mode: str = "human_vs_ai"  # "human_vs_ai", "human_vs_human", "ai_vs_ai"
        self.ai_algo: str = "mcts"  # "mcts", "minimax" for Human vs AI
        self.ai1_algo: str = "mcts"  # "mcts", "minimax" for AI 1 in AI vs AI
        self.ai2_algo: str = "minimax"  # "mcts", "minimax" for AI 2 in AI vs AI
        self.first_player: int = PLAYER_X

        # Game State
        target_size = 10
        win_len = 5
        if initial_game is not None:
            target_size = initial_game.size
            win_len = initial_game.win_length

        self.board_size_setting: int = target_size
        self.win_length: int = win_len
        self.game: Game = Game(size=self.board_size_setting, win_length=self.win_length)

        # Move History: list of (row, col, player)
        self.move_history: List[Tuple[int, int, int]] = []

        # Scoreboard
        self.score_x: int = 0
        self.score_o: int = 0
        self.score_draws: int = 0

        # Animation states
        self.cell_anims: Dict[Tuple[int, int], CellAnimation] = {}
        self._init_cell_anims()
        self.winning_cells: List[Tuple[int, int]] = []
        self.winning_line_progress: float = 0.0
        self.game_over_sound_played: bool = False

        # Concurrency for AI
        self.executor: ThreadPoolExecutor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="ttt-ai-worker"
        )
        self.ai_future: Optional[Future] = None
        self.ai_player: Optional[int] = None
        self.ai_start_time: float = 0.0

        # UI Components & Rects
        self.header: Header = Header(pygame.Rect(0, 0, self.width, 60))
        self.status_card: StatusCard = StatusCard(pygame.Rect(0, 0, 100, 100))
        self.score_card: ScoreCard = ScoreCard(pygame.Rect(0, 0, 100, 100))

        # Interactive Controls
        self.seg_mode: Optional[SegmentedControl] = None
        self.seg_ai_algo: Optional[SegmentedControl] = None
        self.seg_ai1_algo: Optional[SegmentedControl] = None
        self.seg_ai2_algo: Optional[SegmentedControl] = None
        self.seg_first: Optional[SegmentedControl] = None
        self.seg_grid: Optional[SegmentedControl] = None
        self.btn_new_game: Optional[Button] = None
        self.btn_restart: Optional[Button] = None
        self.btn_undo: Optional[Button] = None
        self.btn_sound: Optional[Button] = None
        self.sidebar_labels: List[Tuple[str, Tuple[int, int]]] = []

        # Board placement cache
        self.board_rect: pygame.Rect = pygame.Rect(0, 0, 100, 100)
        self.cell_rects: Dict[Tuple[int, int], pygame.Rect] = {}

        self.rebuild_layout()

        # Check if AI should make first move
        self._check_and_trigger_ai()

    def _init_cell_anims(self) -> None:
        self.cell_anims.clear()
        for r in range(self.game.size):
            for c in range(self.game.size):
                self.cell_anims[(r, c)] = CellAnimation()

    def _get_active_ai_players(self) -> Dict[int, Agent]:
        if self.mode == "human_vs_ai":
            # Human is Player X, AI is Player O
            return {PLAYER_O: self._make_algorithm_agent(self.ai_algo)}
        elif self.mode == "ai_vs_ai":
            return {
                PLAYER_X: self._make_algorithm_agent(self.ai1_algo),
                PLAYER_O: self._make_algorithm_agent(self.ai2_algo),
            }
        return {}

    def _make_algorithm_agent(self, algo: str) -> Agent:
        def _agent(game_snapshot: Game) -> Optional[Move]:
            # Simulate a realistic human-like thinking delay (200ms) for high-end polish
            time.sleep(0.2)

            if self.base_ai_agent is not None:
                return self.base_ai_agent(game_snapshot)

            if algo == "mcts":
                return choose_mcts_move(game_snapshot)
            return choose_minimax_move(game_snapshot)

        return _agent

    def rebuild_layout(self) -> None:
        """Computes responsive layouts for desktop, tablet, and mobile window sizes."""
        header_h = 60
        self.header.rect = pygame.Rect(0, 0, self.width, header_h)

        # Header sound button
        sound_btn_w = 42
        self.btn_sound = Button(
            pygame.Rect(self.width - sound_btn_w - 20, 12, sound_btn_w, 36),
            label="",
            variant="ghost",
            on_click=self._toggle_sound,
            tooltip="Toggle Sound",
        )

        content_y = header_h + 16
        avail_h = self.height - content_y - 16

        # Desktop layout (Wide): 3 columns
        if self.width >= 860:
            sidebar_w = 260
            pad_x = 24

            # Left column: Status Card, Scoreboard, Info
            left_x = pad_x
            self.status_card.rect = pygame.Rect(left_x, content_y, sidebar_w, 96)
            self.score_card.rect = pygame.Rect(left_x, content_y + 110, sidebar_w, 92)

            # Center column: Perfectly centered square board
            center_x = left_x + sidebar_w + 24
            center_w = self.width - (sidebar_w * 2) - (pad_x * 2) - 48
            board_side = min(center_w, avail_h)
            board_side = max(240, board_side)

            board_x = center_x + (center_w - board_side) // 2
            board_y = content_y + (avail_h - board_side) // 2
            self.board_rect = pygame.Rect(board_x, board_y, board_side, board_side)

            # Right column: Controls & Actions
            self.sidebar_labels.clear()
            right_x = self.width - sidebar_w - pad_x
            curr_y = content_y + 4
            label_h = 16
            ctrl_h = 32
            gap = 12

            # 1. Mode Segment
            self.sidebar_labels.append(("GAME MODE", (right_x, curr_y)))
            curr_y += label_h + 4
            self.seg_mode = SegmentedControl(
                pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                options=["vs AI", "vs Human", "AI vs AI"],
                selected_index={"human_vs_ai": 0, "human_vs_human": 1, "ai_vs_ai": 2}.get(self.mode, 0),
                on_change=self._on_mode_change,
            )
            curr_y += ctrl_h + gap

            # 2. Algorithm Segment(s) depending on mode
            if self.mode == "human_vs_ai":
                self.sidebar_labels.append(("AI ALGORITHM", (right_x, curr_y)))
                curr_y += label_h + 4
                self.seg_ai_algo = SegmentedControl(
                    pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai_algo == "mcts" else 1,
                    on_change=self._on_ai_algo_change,
                    accent_color=COLOR_ACCENT_VIOLET,
                )
                curr_y += ctrl_h + gap
                self.seg_ai1_algo = None
                self.seg_ai2_algo = None

            elif self.mode == "ai_vs_ai":
                self.sidebar_labels.append(("AI 1 (X) ALGORITHM", (right_x, curr_y)))
                curr_y += label_h + 4
                self.seg_ai1_algo = SegmentedControl(
                    pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai1_algo == "mcts" else 1,
                    on_change=self._on_ai1_algo_change,
                    accent_color=COLOR_ACCENT_CYAN,
                )
                curr_y += ctrl_h + gap

                self.sidebar_labels.append(("AI 2 (O) ALGORITHM", (right_x, curr_y)))
                curr_y += label_h + 4
                self.seg_ai2_algo = SegmentedControl(
                    pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai2_algo == "mcts" else 1,
                    on_change=self._on_ai2_algo_change,
                    accent_color=COLOR_PLAYER_O,
                )
                curr_y += ctrl_h + gap
                self.seg_ai_algo = None

            else:  # human_vs_human
                self.seg_ai_algo = None
                self.seg_ai1_algo = None
                self.seg_ai2_algo = None

            # 3. Grid Size Segment (3x3 Classic vs 10x10 Caro)
            self.sidebar_labels.append(("GRID SIZE", (right_x, curr_y)))
            curr_y += label_h + 4
            self.seg_grid = SegmentedControl(
                pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                options=["3x3 Classic", "10x10 Caro"],
                selected_index=0 if self.board_size_setting == 3 else 1,
                on_change=self._on_grid_change,
            )
            curr_y += ctrl_h + gap

            # 4. First Player Segment
            self.sidebar_labels.append(("STARTING PLAYER", (right_x, curr_y)))
            curr_y += label_h + 4
            if self.mode == "human_vs_ai":
                first_opts = ["X (You)", "O (AI)"]
            elif self.mode == "ai_vs_ai":
                first_opts = ["AI 1 (X)", "AI 2 (O)"]
            else:
                first_opts = ["Player X", "Player O"]

            self.seg_first = SegmentedControl(
                pygame.Rect(right_x, curr_y, sidebar_w, ctrl_h),
                options=first_opts,
                selected_index=0 if self.first_player == PLAYER_X else 1,
                on_change=self._on_first_player_change,
            )
            curr_y += ctrl_h + gap + 4

            # 5. Action Buttons
            btn_h = 36
            btn_gap = 10

            self.btn_new_game = Button(
                pygame.Rect(right_x, curr_y, sidebar_w, btn_h),
                label="New Game",
                variant="primary",
                on_click=self.action_new_game,
            )
            curr_y += btn_h + btn_gap

            self.btn_restart = Button(
                pygame.Rect(right_x, curr_y, sidebar_w, btn_h),
                label="Restart Round",
                variant="secondary",
                on_click=self.action_restart,
            )
            curr_y += btn_h + btn_gap

            self.btn_undo = Button(
                pygame.Rect(right_x, curr_y, sidebar_w, btn_h),
                label="Undo Move",
                variant="secondary",
                on_click=self.action_undo,
                disabled=len(self.move_history) == 0 or self.ai_future is not None or self.mode == "ai_vs_ai",
            )

        else:
            # Tablet / Mobile Responsive Layout (Vertical Stack)
            self.sidebar_labels.clear()
            pad_x = 16
            strip_w = self.width - pad_x * 2
            strip_h = 80
            self.status_card.rect = pygame.Rect(pad_x, content_y, int(strip_w * 0.58), strip_h)
            self.score_card.rect = pygame.Rect(
                pad_x + int(strip_w * 0.58) + 8,
                content_y,
                strip_w - int(strip_w * 0.58) - 8,
                strip_h,
            )

            extra_h = 36 if self.mode in ("human_vs_ai", "ai_vs_ai") else 0
            bottom_controls_h = 96 + extra_h
            avail_board_h = self.height - content_y - strip_h - bottom_controls_h - 24
            board_side = min(self.width - pad_x * 2, avail_board_h)
            board_side = max(180, board_side)

            board_x = (self.width - board_side) // 2
            board_y = content_y + strip_h + 10
            self.board_rect = pygame.Rect(board_x, board_y, board_side, board_side)

            ctrl_y = board_y + board_side + 10
            half_w = (self.width - pad_x * 2 - 8) // 2
            full_w = self.width - pad_x * 2

            if self.mode == "human_vs_human":
                self.seg_mode = SegmentedControl(
                    pygame.Rect(pad_x, ctrl_y, full_w, 32),
                    options=["vs AI", "vs Human", "AI vs AI"],
                    selected_index=1,
                    on_change=self._on_mode_change,
                )
                self.seg_ai_algo = None
                self.seg_ai1_algo = None
                self.seg_ai2_algo = None
                ctrl_y += 38

            elif self.mode == "human_vs_ai":
                self.seg_mode = SegmentedControl(
                    pygame.Rect(pad_x, ctrl_y, half_w, 32),
                    options=["vs AI", "vs Human", "AI vs AI"],
                    selected_index=0,
                    on_change=self._on_mode_change,
                )
                self.seg_ai_algo = SegmentedControl(
                    pygame.Rect(pad_x + half_w + 8, ctrl_y, half_w, 32),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai_algo == "mcts" else 1,
                    on_change=self._on_ai_algo_change,
                    accent_color=COLOR_ACCENT_VIOLET,
                )
                self.seg_ai1_algo = None
                self.seg_ai2_algo = None
                ctrl_y += 38

            else:  # ai_vs_ai
                self.seg_mode = SegmentedControl(
                    pygame.Rect(pad_x, ctrl_y, full_w, 32),
                    options=["vs AI", "vs Human", "AI vs AI"],
                    selected_index=2,
                    on_change=self._on_mode_change,
                )
                ctrl_y += 36
                self.seg_ai1_algo = SegmentedControl(
                    pygame.Rect(pad_x, ctrl_y, half_w, 30),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai1_algo == "mcts" else 1,
                    on_change=self._on_ai1_algo_change,
                    accent_color=COLOR_ACCENT_CYAN,
                )
                self.seg_ai2_algo = SegmentedControl(
                    pygame.Rect(pad_x + half_w + 8, ctrl_y, half_w, 30),
                    options=["MCTS", "Minimax"],
                    selected_index=0 if self.ai2_algo == "mcts" else 1,
                    on_change=self._on_ai2_algo_change,
                    accent_color=COLOR_PLAYER_O,
                )
                self.seg_ai_algo = None
                ctrl_y += 36

            third_w = (self.width - pad_x * 2 - 16) // 3
            self.btn_new_game = Button(
                pygame.Rect(pad_x, ctrl_y, third_w, 34),
                label="New Game",
                variant="primary",
                on_click=self.action_new_game,
            )
            self.btn_restart = Button(
                pygame.Rect(pad_x + third_w + 8, ctrl_y, third_w, 34),
                label="Restart",
                variant="secondary",
                on_click=self.action_restart,
            )
            self.btn_undo = Button(
                pygame.Rect(pad_x + (third_w + 8) * 2, ctrl_y, third_w, 34),
                label="Undo",
                variant="secondary",
                on_click=self.action_undo,
                disabled=len(self.move_history) == 0 or self.ai_future is not None or self.mode == "ai_vs_ai",
            )
            self.seg_grid = None
            self.seg_first = None

        # Calculate cell rects
        self._compute_cell_rects()

    def _compute_cell_rects(self) -> None:
        self.cell_rects.clear()
        n = self.game.size
        gap = 8 if n <= 4 else 3
        pad = 12 if n <= 4 else 8

        inner_w = self.board_rect.width - pad * 2
        cell_size = (inner_w - (n - 1) * gap) / float(n)

        for r in range(n):
            for c in range(n):
                cx = self.board_rect.x + pad + c * (cell_size + gap)
                cy = self.board_rect.y + pad + r * (cell_size + gap)
                self.cell_rects[(r, c)] = pygame.Rect(int(cx), int(cy), int(cell_size), int(cell_size))

    def _toggle_sound(self) -> None:
        self.sound.toggle()

    def _on_mode_change(self, idx: int) -> None:
        modes = ["human_vs_ai", "human_vs_human", "ai_vs_ai"]
        if 0 <= idx < len(modes):
            self.mode = modes[idx]
            self.sound.play_click()
            self._cancel_ai_task()
            self.rebuild_layout()
            self.action_restart()

    def _on_ai_algo_change(self, idx: int) -> None:
        algos = ["mcts", "minimax"]
        if 0 <= idx < len(algos) and algos[idx] != self.ai_algo:
            self.ai_algo = algos[idx]
            self.sound.play_click()
            if self.mode == "human_vs_ai":
                self._cancel_ai_task()
                self._check_and_trigger_ai()

    def _on_ai1_algo_change(self, idx: int) -> None:
        algos = ["mcts", "minimax"]
        if 0 <= idx < len(algos) and algos[idx] != self.ai1_algo:
            self.ai1_algo = algos[idx]
            self.sound.play_click()
            if self.mode == "ai_vs_ai" and self.game.current_player == PLAYER_X:
                self._cancel_ai_task()
                self._check_and_trigger_ai()

    def _on_ai2_algo_change(self, idx: int) -> None:
        algos = ["mcts", "minimax"]
        if 0 <= idx < len(algos) and algos[idx] != self.ai2_algo:
            self.ai2_algo = algos[idx]
            self.sound.play_click()
            if self.mode == "ai_vs_ai" and self.game.current_player == PLAYER_O:
                self._cancel_ai_task()
                self._check_and_trigger_ai()

    def _on_grid_change(self, idx: int) -> None:
        new_size = 3 if idx == 0 else 10
        new_win = 3 if idx == 0 else 5
        if new_size != self.board_size_setting:
            self.board_size_setting = new_size
            self.win_length = new_win
            self.sound.play_click()
            self.action_new_game()

    def _on_first_player_change(self, idx: int) -> None:
        self.first_player = PLAYER_X if idx == 0 else PLAYER_O
        self.sound.play_click()
        self.action_restart()

    def action_new_game(self) -> None:
        """Starts a clean new match."""
        self._cancel_ai_task()
        self.game = Game(size=self.board_size_setting, win_length=self.win_length)
        if self.first_player == PLAYER_O:
            self.game.current_player = PLAYER_O
        self.move_history.clear()
        self.winning_cells.clear()
        self.winning_line_progress = 0.0
        self.game_over_sound_played = False
        self._init_cell_anims()
        self.sound.play_click()
        self.rebuild_layout()
        self._check_and_trigger_ai()

    def action_restart(self) -> None:
        """Restarts the current round with the same board setup."""
        self._cancel_ai_task()
        self.game = Game(size=self.board_size_setting, win_length=self.win_length)
        if self.first_player == PLAYER_O:
            self.game.current_player = PLAYER_O
        self.move_history.clear()
        self.winning_cells.clear()
        self.winning_line_progress = 0.0
        self.game_over_sound_played = False
        self._init_cell_anims()
        self.sound.play_click()
        self._check_and_trigger_ai()

    def action_undo(self) -> None:
        """Undoes move(s) safely."""
        if self.mode == "ai_vs_ai" or self.ai_future is not None or len(self.move_history) == 0:
            return

        self._cancel_ai_task()

        # How many moves to undo:
        # If in human vs AI mode, undo 2 moves (AI move + human move)
        # If in human vs human mode, undo 1 move
        moves_to_revert = 2 if self.mode == "human_vs_ai" else 1
        if len(self.move_history) < moves_to_revert:
            moves_to_revert = len(self.move_history)

        new_history = self.move_history[:-moves_to_revert]

        # Rebuild game state cleanly
        self.game = Game(size=self.board_size_setting, win_length=self.win_length)
        if self.first_player == PLAYER_O:
            self.game.current_player = PLAYER_O
        self.move_history.clear()
        self.winning_cells.clear()
        self.winning_line_progress = 0.0
        self.game_over_sound_played = False
        self._init_cell_anims()

        for r, c, p in new_history:
            self.game.make_move(r, c, p)
            self.move_history.append((r, c, p))
            if (r, c) in self.cell_anims:
                self.cell_anims[(r, c)].has_piece = True
                self.cell_anims[(r, c)].placed_time = 0.0

        self.sound.play_click()
        self._check_and_trigger_ai()

    def _cancel_ai_task(self) -> None:
        if self.ai_future is not None:
            self.ai_future.cancel()
            self.ai_future = None
            self.ai_player = None

    def _check_and_trigger_ai(self) -> None:
        if self.game.is_game_over() or self.ai_future is not None:
            return

        ai_players = self._get_active_ai_players()
        if self.game.current_player in ai_players:
            self.ai_player = self.game.current_player
            self.ai_start_time = time.time()
            agent = ai_players[self.ai_player]
            self.ai_future = self.executor.submit(agent, self.game.clone())

    def _apply_move(self, row: int, col: int, player: int) -> bool:
        if not self.game.is_valid_move(row, col):
            return False

        if self.game.make_move(row, col, player):
            self.move_history.append((row, col, player))
            if (row, col) in self.cell_anims:
                self.cell_anims[(row, col)].trigger_place()

            if player == PLAYER_X:
                self.sound.play_move_x()
            else:
                self.sound.play_move_o()

            # Check if game just ended
            if self.game.is_game_over():
                winner = self.game.check_winner()
                if winner == PLAYER_X:
                    self.score_x += 1
                    self.sound.play_win()
                    self._find_winning_cells()
                elif winner == PLAYER_O:
                    self.score_o += 1
                    self.sound.play_win()
                    self._find_winning_cells()
                else:
                    self.score_draws += 1
                    self.sound.play_draw()
                self.game_over_sound_played = True

            return True
        return False

    def _find_winning_cells(self) -> None:
        """Finds the coordinates of the winning line to display the laser line."""
        n = self.game.size
        k = self.game.win_length
        winner = self.game.check_winner()
        if winner == EMPTY:
            self.winning_cells = []
            return

        # Check Horizontal
        for r in range(n):
            for c in range(n - k + 1):
                if all(self.game.board[r][c + i] == winner for i in range(k)):
                    self.winning_cells = [(r, c + i) for i in range(k)]
                    return

        # Check Vertical
        for r in range(n - k + 1):
            for c in range(n):
                if all(self.game.board[r + i][c] == winner for i in range(k)):
                    self.winning_cells = [(r + i, c) for i in range(k)]
                    return

        # Check Main Diagonal (\)
        for r in range(n - k + 1):
            for c in range(n - k + 1):
                if all(self.game.board[r + i][c + i] == winner for i in range(k)):
                    self.winning_cells = [(r + i, c + i) for i in range(k)]
                    return

        # Check Anti Diagonal (/)
        for r in range(n - k + 1):
            for c in range(k - 1, n):
                if all(self.game.board[r + i][c - i] == winner for i in range(k)):
                    self.winning_cells = [(r + i, c - i) for i in range(k)]
                    return

    def update(self, dt: float) -> None:
        mouse_pos = pygame.mouse.get_pos()

        # Update buttons
        for btn in [self.btn_new_game, self.btn_restart, self.btn_undo, self.btn_sound]:
            if btn:
                if btn == self.btn_undo:
                    btn.disabled = len(self.move_history) == 0 or self.ai_future is not None or self.game.is_game_over()
                btn.update(mouse_pos, dt)

        # Update segmented controls
        for seg in [
            self.seg_mode,
            self.seg_ai_algo,
            self.seg_ai1_algo,
            self.seg_ai2_algo,
            self.seg_grid,
            self.seg_first,
        ]:
            if seg:
                seg.update(mouse_pos, dt)

        # Update status card
        self.status_card.update(dt)

        # Update cell animations
        can_human_click = (
            not self.game.is_game_over()
            and self.ai_future is None
            and self.game.current_player not in self._get_active_ai_players()
        )
        for coord, rect in self.cell_rects.items():
            is_hovered = rect.collidepoint(mouse_pos) and can_human_click and self.game.board[coord[0]][coord[1]] == EMPTY
            if coord in self.cell_anims:
                self.cell_anims[coord].update(is_hovered, dt)

        # Winning line animation progress
        if len(self.winning_cells) > 0 and self.winning_line_progress < 1.0:
            self.winning_line_progress = min(1.0, self.winning_line_progress + 3.5 * dt)

        # Handle async AI completion
        if self.ai_future is not None and self.ai_future.done():
            try:
                move = self.ai_future.result()
                if isinstance(move, tuple) and len(move) == 2:
                    self._apply_move(move[0], move[1], self.ai_player)
            except Exception:
                pass
            self.ai_future = None
            self.ai_player = None

            # Trigger next AI move if in AI vs AI mode
            self._check_and_trigger_ai()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.VIDEORESIZE:
            self.width = max(560, event.w)
            self.height = max(560, event.h)
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
            self.rebuild_layout()
            return True

        # Keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.action_restart()
                return True
            elif event.key == pygame.K_n:
                self.action_new_game()
                return True
            elif event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                self.action_undo()
                return True
            elif event.key == pygame.K_m:
                self._toggle_sound()
                return True
            elif event.key == pygame.K_ESCAPE:
                return False

        # Widget events
        if self.btn_sound and self.btn_sound.handle_event(event):
            return True
        for seg in [
            self.seg_mode,
            self.seg_ai_algo,
            self.seg_ai1_algo,
            self.seg_ai2_algo,
            self.seg_grid,
            self.seg_first,
        ]:
            if seg and seg.handle_event(event):
                return True
        for btn in [self.btn_new_game, self.btn_restart, self.btn_undo]:
            if btn and btn.handle_event(event):
                return True

        # Board clicks
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.game.is_game_over() and self.ai_future is None:
                ai_players = self._get_active_ai_players()
                if self.game.current_player not in ai_players:
                    for coord, rect in self.cell_rects.items():
                        if rect.collidepoint(event.pos):
                            r, c = coord
                            if self.game.board[r][c] == EMPTY:
                                if coord in self.cell_anims:
                                    self.cell_anims[coord].trigger_click()
                                if self._apply_move(r, c, self.game.current_player):
                                    self._check_and_trigger_ai()
                                return True

        return True

    def draw(self) -> None:
        # 1. Background
        self.screen.fill(COLOR_MAIN_BG)

        # 2. Header
        board_label = "3x3 Classic" if self.board_size_setting == 3 else "10x10 Caro"
        self.header.draw(self.screen, is_muted=not self.sound.enabled, board_label=board_label)
        if self.btn_sound:
            self.btn_sound.draw(self.screen)
            draw_sound_icon(
                self.screen,
                self.btn_sound.rect.center,
                COLOR_TEXT_PRIMARY if self.sound.enabled else COLOR_PLAYER_O,
                not self.sound.enabled,
                size=16,
            )

        # 3. Status Card
        winner = self.game.check_winner()
        badge_text = ""
        if self.mode == "human_vs_ai":
            badge_text = self.ai_algo.upper()
        elif self.mode == "ai_vs_ai":
            badge_text = f"{self.ai1_algo.upper()} vs {self.ai2_algo.upper()}"
        else:
            badge_text = "PVP"

        self.status_card.draw(
            self.screen,
            current_player=self.game.current_player,
            winner=winner,
            is_game_over=self.game.is_game_over(),
            is_ai_thinking=self.ai_future is not None,
            badge_text=badge_text,
            mode=self.mode,
            ai_algo=self.ai_algo,
            ai1_algo=self.ai1_algo,
            ai2_algo=self.ai2_algo,
        )

        # 4. Scoreboard Card
        if self.mode == "human_vs_ai":
            label_x = "YOU (X)"
            label_o = f"AI [{self.ai_algo.upper()}]"
        elif self.mode == "ai_vs_ai":
            label_x = f"AI 1 [{self.ai1_algo.upper()}]"
            label_o = f"AI 2 [{self.ai2_algo.upper()}]"
        else:
            label_x = "PLAYER X"
            label_o = "PLAYER O"

        self.score_card.draw(
            self.screen,
            self.score_x,
            self.score_o,
            self.score_draws,
            label_x=label_x,
            label_o=label_o,
        )

        # 5. Right Sidebar Controls
        if self.width >= 860:
            font_sec = FontManager.get(11, bold=True)
            for text, pos in self.sidebar_labels:
                lbl = font_sec.render(text, True, COLOR_TEXT_MUTED)
                self.screen.blit(lbl, pos)

        for seg in [
            self.seg_mode,
            self.seg_ai_algo,
            self.seg_ai1_algo,
            self.seg_ai2_algo,
            self.seg_grid,
            self.seg_first,
        ]:
            if seg:
                seg.draw(self.screen)

        for btn in [self.btn_new_game, self.btn_restart, self.btn_undo]:
            if btn:
                btn.draw(self.screen)

        # 6. Main Game Board
        self._draw_board()

        pygame.display.flip()

    def _draw_board(self) -> None:
        """Draws the Tic Tac Toe board: outer frame, rounded cell tiles, pieces, hover ghost, winning line."""
        # Board Container Panel
        draw_rounded_rect(
            self.screen,
            self.board_rect,
            fill_color=COLOR_SECONDARY_BG,
            border_color=COLOR_BORDER,
            border_width=1,
            radius=12,
        )

        now = time.time()
        winner = self.game.check_winner()
        winning_set = set(self.winning_cells)

        for (r, c), rect in self.cell_rects.items():
            cell_val = self.game.board[r][c]
            anim = self.cell_anims.get((r, c))
            is_winning_cell = (r, c) in winning_set

            # Cell Background with smooth hover & winning glow
            hp = anim.hover_progress if anim else 0.0
            r_col = int(COLOR_CELL_BG[0] + (COLOR_CELL_HOVER[0] - COLOR_CELL_BG[0]) * hp)
            g_col = int(COLOR_CELL_BG[1] + (COLOR_CELL_HOVER[1] - COLOR_CELL_BG[1]) * hp)
            b_col = int(COLOR_CELL_BG[2] + (COLOR_CELL_HOVER[2] - COLOR_CELL_BG[2]) * hp)
            fill_c = (r_col, g_col, b_col)

            # Cell Border
            if is_winning_cell:
                pulse = 0.7 + 0.3 * math.sin(now * 6.0)
                border_c = (
                    int(COLOR_SUCCESS[0] * pulse),
                    int(COLOR_SUCCESS[1] * pulse),
                    int(COLOR_SUCCESS[2] * pulse),
                )
                border_w = 2
                draw_glow(self.screen, rect, COLOR_SUCCESS, radius=8, alpha=int(60 * pulse))
            elif hp > 0.05:
                # Active player tint on hover
                active_color = COLOR_PLAYER_X if self.game.current_player == PLAYER_X else COLOR_PLAYER_O
                br = int(COLOR_BORDER[0] + (active_color[0] - COLOR_BORDER[0]) * hp * 0.7)
                bg = int(COLOR_BORDER[1] + (active_color[1] - COLOR_BORDER[1]) * hp * 0.7)
                bb = int(COLOR_BORDER[2] + (active_color[2] - COLOR_BORDER[2]) * hp * 0.7)
                border_c = (br, bg, bb)
                border_w = 1
            else:
                border_c = COLOR_BORDER
                border_w = 1

            # Cell tile
            draw_rect = rect
            if anim and anim.click_progress > 0:
                shrink = int(anim.click_progress * 3)
                draw_rect = rect.inflate(-shrink, -shrink)

            draw_rounded_rect(
                self.screen,
                draw_rect,
                fill_color=fill_c,
                border_color=border_c,
                border_width=border_w,
                radius=6 if self.game.size > 4 else 8,
            )

            # Draw Piece (X or O)
            if cell_val != EMPTY:
                # Spawn animation (0.0 to 1.0 ease-out)
                prog = 1.0
                if anim and anim.placed_time > 0:
                    elapsed = now - anim.placed_time
                    prog = min(1.0, elapsed / 0.16)
                    # Gentle spring overshoot
                    prog = 1.0 + 0.12 * math.sin(prog * math.pi) * (1.0 - prog)

                piece_rect = draw_rect.inflate(-4, -4)
                if cell_val == PLAYER_X:
                    draw_x_piece(self.screen, piece_rect, COLOR_PLAYER_X, progress=prog)
                else:
                    draw_o_piece(self.screen, piece_rect, COLOR_PLAYER_O, progress=prog)

            # Ghost hover preview when empty
            elif hp > 0.05 and not self.game.is_game_over() and self.ai_future is None:
                ghost_alpha = int(45 * hp)
                piece_rect = draw_rect.inflate(-6, -6)
                if self.game.current_player == PLAYER_X:
                    draw_x_piece(self.screen, piece_rect, COLOR_PLAYER_X, progress=1.0, alpha=ghost_alpha)
                else:
                    draw_o_piece(self.screen, piece_rect, COLOR_PLAYER_O, progress=1.0, alpha=ghost_alpha)

        # Draw Glowing Winning Line through cell centers
        if len(self.winning_cells) >= 2:
            start_coord = self.winning_cells[0]
            end_coord = self.winning_cells[-1]
            if start_coord in self.cell_rects and end_coord in self.cell_rects:
                start_pt = self.cell_rects[start_coord].center
                end_pt = self.cell_rects[end_coord].center
                win_color = COLOR_PLAYER_X if winner == PLAYER_X else COLOR_PLAYER_O
                draw_winning_line(
                    self.screen,
                    start_pt,
                    end_pt,
                    color=win_color,
                    progress=self.winning_line_progress,
                    thickness=6 if self.game.size <= 4 else 4,
                )

    def cleanup(self) -> None:
        self._cancel_ai_task()
        self.executor.shutdown(wait=False, cancel_futures=True)


def run_game(game: Game, ai_agent: Optional[Agent] = None) -> None:
    """Main entry point to launch the modern premium AI Tic-Tac-Toe game."""
    pygame.init()
    app = TicTacToeApp(initial_game=game, ai_agent=ai_agent)
    clock = pygame.time.Clock()
    running = True

    try:
        while running:
            dt = clock.tick(60) / 1000.0
            dt = min(dt, 0.05)  # Cap large delta frames

            for event in pygame.event.get():
                if not app.handle_event(event):
                    running = False
                    break

            if running:
                app.update(dt)
                app.draw()
    finally:
        app.cleanup()
        pygame.quit()
