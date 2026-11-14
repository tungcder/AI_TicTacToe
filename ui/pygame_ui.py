from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Dict, Optional, Tuple

import pygame

from game import EMPTY, PLAYER_O, PLAYER_X, Game


CELL_SIZE = 60
STATUS_HEIGHT = 70
MENU_WIDTH = 600
MENU_HEIGHT = 430

BACKGROUND = (245, 222, 179)
GRID_COLOR = (50, 50, 50)
X_COLOR = (200, 50, 50)
O_COLOR = (50, 50, 200)
BUTTON_COLOR = (90, 110, 75)
BUTTON_HOVER_COLOR = (115, 140, 90)

Move = Tuple[int, int]
Agent = Callable[[Game], Optional[Move]]


def _choose_game_mode(
    screen, title_font, button_font, ai_available: bool
) -> Optional[str]:
    modes = [
        ("Human vs Human", "human_vs_human"),
    ]
    if ai_available:
        modes.extend(
            [
                ("Human vs Bot", "human_vs_ai"),
                ("Bot vs Bot", "ai_vs_ai"),
            ]
        )
    button_height = 58
    button_gap = 16
    first_y = {1: 260, 2: 220, 3: 190}[len(modes)]
    buttons = [
        (
            pygame.Rect(80, first_y + i * (button_height + button_gap), 440, button_height),
            label,
            mode,
        )
        for i, (label, mode) in enumerate(modes)
    ]
    clock = pygame.time.Clock()
    note_font = pygame.font.Font(None, 24)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, _, mode in buttons:
                    if rect.collidepoint(event.pos):
                        return mode

        screen.fill(BACKGROUND)
        title = title_font.render("Tic-Tac-Toe", True, GRID_COLOR)
        screen.blit(title, title.get_rect(center=(MENU_WIDTH // 2, 72)))
        subtitle = button_font.render("Choose a game mode", True, GRID_COLOR)
        screen.blit(subtitle, subtitle.get_rect(center=(MENU_WIDTH // 2, 126)))
        if ai_available:
            note = note_font.render("Bot uses the current heuristic policy", True, GRID_COLOR)
            screen.blit(note, note.get_rect(center=(MENU_WIDTH // 2, 157)))

        mouse_position = pygame.mouse.get_pos()
        for rect, label, _ in buttons:
            color = BUTTON_HOVER_COLOR if rect.collidepoint(mouse_position) else BUTTON_COLOR
            pygame.draw.rect(screen, color, rect, border_radius=8)
            text = button_font.render(label, True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=rect.center))

        pygame.display.flip()
        clock.tick(60)


def run_game(game: Game, ai_agent: Optional[Agent] = None) -> None:
    pygame.init()

    menu_screen = pygame.display.set_mode((MENU_WIDTH, MENU_HEIGHT))
    pygame.display.set_caption("Tic-Tac-Toe")
    title_font = pygame.font.Font(None, 52)
    button_font = pygame.font.Font(None, 34)
    mode = _choose_game_mode(menu_screen, title_font, button_font, ai_agent is not None)
    if mode is None:
        pygame.quit()
        return

    ai_players: Dict[int, Agent] = {}
    if mode != "human_vs_human" and ai_agent is None:
        raise RuntimeError("An AI mode was selected without an available AI agent.")
    if mode == "human_vs_ai":
        ai_players[PLAYER_O] = ai_agent
    elif mode == "ai_vs_ai":
        ai_players = {PLAYER_X: ai_agent, PLAYER_O: ai_agent}

    board_pixels = game.size * CELL_SIZE
    screen = pygame.display.set_mode((board_pixels, board_pixels + STATUS_HEIGHT))
    pygame.display.set_caption("Tic-Tac-Toe - 5 in a row")
    font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()

    running = True
    game_over_start = None
    ai_future: Optional[Future] = None
    ai_player: Optional[int] = None
    executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="tic-tac-toe-ai")

    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and not game.is_game_over()
                    and game.current_player not in ai_players
                    and ai_future is None
                ):
                    x, y = event.pos
                    if y < board_pixels:
                        row = y // CELL_SIZE
                        col = x // CELL_SIZE
                        game.make_move(row, col, game.current_player)

            if running and not game.is_game_over():
                if ai_future is not None and ai_future.done():
                    move = ai_future.result()
                    if (
                        not isinstance(move, tuple)
                        or len(move) != 2
                        or not all(isinstance(value, int) for value in move)
                    ):
                        raise ValueError("An AI agent must return a (row, col) integer tuple.")
                    if not game.make_move(move[0], move[1], ai_player):
                        raise ValueError(
                            f"AI agent returned an invalid move: {move} for player {ai_player}."
                        )
                    ai_future = None
                    ai_player = None
                elif ai_future is None and game.current_player in ai_players:
                    ai_player = game.current_player
                    ai_future = executor.submit(ai_players[ai_player], game.clone())

            screen.fill(BACKGROUND)

            for i in range(game.size + 1):
                position = i * CELL_SIZE
                pygame.draw.line(screen, GRID_COLOR, (position, 0), (position, board_pixels))
                pygame.draw.line(screen, GRID_COLOR, (0, position), (board_pixels, position))

            for row in range(game.size):
                for col in range(game.size):
                    cell_value = game.board[row][col]
                    if cell_value == EMPTY:
                        continue

                    center_x = col * CELL_SIZE + CELL_SIZE // 2
                    center_y = row * CELL_SIZE + CELL_SIZE // 2
                    if cell_value == PLAYER_X:
                        pygame.draw.line(
                            screen,
                            X_COLOR,
                            (center_x - 20, center_y - 20),
                            (center_x + 20, center_y + 20),
                            3,
                        )
                        pygame.draw.line(
                            screen,
                            X_COLOR,
                            (center_x - 20, center_y + 20),
                            (center_x + 20, center_y - 20),
                            3,
                        )
                    else:
                        pygame.draw.circle(screen, O_COLOR, (center_x, center_y), 20, 3)

            winner = game.check_winner()
            if winner == PLAYER_X:
                message = "X wins!"
            elif winner == PLAYER_O:
                message = "O wins!"
            elif game.is_game_over():
                message = "Draw!"
            elif ai_future is not None:
                player = "X" if ai_player == PLAYER_X else "O"
                message = f"AI ({player}) thinking..."
            else:
                player = "X" if game.current_player == PLAYER_X else "O"
                controller = "AI" if game.current_player in ai_players else "Human"
                message = f"{player}'s turn ({controller})"

            if game.is_game_over() and game_over_start is None:
                game_over_start = pygame.time.get_ticks()

            text = font.render(message, True, GRID_COLOR)
            text_rect = text.get_rect(
                center=(board_pixels // 2, board_pixels + STATUS_HEIGHT // 2)
            )
            screen.blit(text, text_rect)

            pygame.display.flip()
            if (
                game_over_start is not None
                and pygame.time.get_ticks() - game_over_start >= 5000
            ):
                running = False
            clock.tick(60)
    finally:
        executor.shutdown(wait=False, cancel_futures=True)
        pygame.quit()
