import pygame

from game import EMPTY, PLAYER_O, PLAYER_X


CELL_SIZE = 60
STATUS_HEIGHT = 70

BACKGROUND = (245, 222, 179)
GRID_COLOR = (50, 50, 50)
X_COLOR = (200, 50, 50)
O_COLOR = (50, 50, 200)


def run_game(game):
    pygame.init()

    board_pixels = game.size * CELL_SIZE
    screen = pygame.display.set_mode((board_pixels, board_pixels + STATUS_HEIGHT))
    pygame.display.set_caption("Tic Tac Toe AI")
    font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()

    running = True
    game_over_start = None
    while running:
        # Đọc sự kiện từ người dùng
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game.is_game_over():
                x, y = event.pos
                if y < board_pixels:
                    row = y // CELL_SIZE
                    col = x // CELL_SIZE
                    game.make_move(row, col, game.current_player)

        screen.fill(BACKGROUND)

        # Vẽ lưới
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
                    pygame.draw.line(screen, X_COLOR, (center_x - 20, center_y - 20), (center_x + 20, center_y + 20), 3)
                    pygame.draw.line(screen, X_COLOR, (center_x - 20, center_y + 20), (center_x + 20, center_y - 20), 3)
                else:
                    pygame.draw.circle(screen, O_COLOR, (center_x, center_y), 20, 3)


        # Hiển thị trạng thái trò chơi
        winner = game.check_winner()
        if winner == PLAYER_X:
            message = "X wins!"
        elif winner == PLAYER_O:
            message = "O wins!"
        elif game.is_game_over():
            message = "Draw!"
        else:
            player = "X" if game.current_player == PLAYER_X else "O"
            message = f"{player}'s turn"

        if game.is_game_over() and game_over_start is None:
            game_over_start = pygame.time.get_ticks()

        text = font.render(message, True, GRID_COLOR)
        text_rect = text.get_rect(center=(board_pixels // 2, board_pixels + STATUS_HEIGHT // 2))
        screen.blit(text, text_rect)

        pygame.display.flip()
        if (
            game_over_start is not None
            and pygame.time.get_ticks() - game_over_start >= 5000
        ):
            running = False
        clock.tick(60)

    pygame.quit()
